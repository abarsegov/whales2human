"""FL276. Conditional bounds from the reference Gulf run-omission scores."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from hashlib import sha1
import io
from itertools import combinations, islice, product
from pathlib import Path
import subprocess
import sys
from types import ModuleType

import numpy as np

PACE = "a907e5a9b6b4f320c83f4c8c34d6e49c4b48a498"
RESULT = "85bc4747ec212f69950a600eda51c1557beb3b54"
GULF = "sw02_254"
TOL = 1e-8


def check(b, oid):
    assert sha1(b"blob %d\0" % len(b)+b).hexdigest() == oid
    return b.decode("utf8")


def reader():
    code = check(subprocess.check_output(["git", "cat-file", "blob", PACE]), PACE)
    m = sys.modules["pace"] = ModuleType("pace")
    m.__file__ = "paired-hunt-pace/score.py"
    exec(compile(code, m.__file__, "exec"), vars(m))
    return m


def table(source):
    text = check(Path(source).read_bytes(), RESULT)
    assert "end,rise [((0, 0), 123), ((0, 1), 15), ((1, 1), 32)]" in text
    out = {}
    for line in text.splitlines():
        if " percent " not in line:
            continue
        name, *x = line.split()
        out[name] = (tuple(map(int, x[:4])), np.array(x[4:8], float))
    return out


def irls(x, y, w, train):
    # Weighted pseudo-observations with a ridge pseudo-sample.
    # Recompute both moments independently using the training set.
    train_x = x[train]
    mass = w[train]
    q = mass / mass.sum()
    mu = q @ train_x
    sd = np.sqrt(q @ ((train_x-mu)**2))
    design = np.column_stack([np.ones(len(x)), (x-mu)/np.maximum(sd, 1e-9)])
    z, y = design[train], y[train]
    ridge = np.sqrt(.1)*np.eye(z.shape[1])[1:]
    beta = np.zeros(z.shape[1])
    for _ in range(80):
        eta = z @ beta
        prob = 1/(1+np.exp(-eta))
        h = prob*(1-prob)
        scale = np.sqrt(mass*h)
        obs = scale*(eta+(y-prob)/h)
        b = np.linalg.lstsq(np.vstack([scale[:, None]*z, ridge]),
                            np.r_[obs, np.zeros(len(ridge))], rcond=None)[0]
        if np.max(abs(beta-b)) < 1e-12:
            return 1/(1+np.exp(-(design[~train] @ b))), b[-1]
        beta = b
    raise AssertionError("IRLS")


def predict(m, train, held):
    rows = train + held
    keep = np.arange(len(rows)) < len(train)
    w = m.weights(rows)
    y = np.array([r.y for r in rows])
    own = np.array([r.own for r in rows])
    both = np.column_stack([own, [r.partner for r in rows]])
    now, old = (np.array([getattr(r, attr) for r in rows]) for attr in ("recent", "displaced"))
    silent = now.copy()
    silent[~keep] = 0.
    panels = [own, both, np.column_stack([both, now]), np.column_stack([both, old]),
              np.column_stack([own, now]), np.column_stack([own, old]),
              np.column_stack([own, silent])]
    values = []
    slopes = []
    for data in panels:
        v, b = m.fit(data, y, w, keep)
        alt, sign = irls(data, y, w, keep)
        np.testing.assert_allclose(v, alt, rtol=0, atol=1e-9)
        assert abs(b-sign) < 1e-9
        values.append(v)
        slopes.append(b)
    assert slopes[4] == slopes[6]
    return np.column_stack(values), slopes


def key(r):
    return r.issue+(r.tag_a,)


def cells(rows, pred, common=None):
    piles = defaultdict(list)
    end = {}
    for r, v in zip(rows, pred, strict=True):
        if common is None or key(r) in common:
            piles[r.issue].append(v)
            assert end.setdefault(r.issue, r.y) == r.y
    group = {k:np.stack(v) for k, v in piles.items()}
    return group, end


def direct(group, labels):
    return np.mean([np.mean((v-labels[k])**2, axis=0) for k, v in group.items()], axis=0)


def check_summary(group, labels, expected):
    count, loss = expected
    assert (sum(map(len, group.values())), len(group),
            sum(len(v)*labels[k] for k, v in group.items()),
            sum(labels[k] for k in group)) == count
    np.testing.assert_allclose(direct(group, labels)[:4], loss, rtol=0, atol=TOL)


def admissible(group, ends, reference):
    # Each run's four loss sums have intervals, with separate slack on
    # the printed full and omitted averages. No pressure labels are read.
    counts, printed = reference["rise"]
    assert counts == (239, 170, 66, 47) and len(group) == 170
    choices = {}
    for run in sorted({k[:2] for k in group}):
        keys = [k for k in group if k[:2] == run]
        outside, lost = reference["omit"+run[0][-1]+str(run[1])]
        nr, ni, pr, pi = (x-y for x, y in zip(counts, outside))
        copies = np.array([len(group[k]) for k in keys])
        assert (nr, ni) == (sum(copies), len(keys))
        zeros = np.array([np.mean(group[k][:, :4]**2, axis=0) for k in keys])
        delta = np.array([1-2*np.mean(group[k][:, :4], axis=0) for k in keys])
        lo = counts[1]*(printed-TOL)-outside[1]*(lost+TOL)
        hi = counts[1]*(printed+TOL)-outside[1]*(lost-TOL)
        fixed = np.array([int(ends[k]) for k in keys])
        free = np.flatnonzero(fixed == 0)
        num = int(pi-fixed.sum())
        assert 0 <= num <= len(free)
        options = []
        it = combinations(free, num)
        while batch := list(islice(it, 4096)):
            trial = np.tile(fixed, (len(batch), 1))
            if num:
                trial[np.arange(len(batch))[:, None], np.asarray(batch)] = 1
            trial = trial[trial @ copies == pr]
            s = zeros.sum(axis=0)+trial @ delta
            legal = np.all((lo-1e-11 <= s) & (s <= hi+1e-11), axis=1)
            for z in trial[legal]:
                labels = dict(zip(keys, map(int, z)))
                exact = sum(((group[k][:, :4]-labels[k])**2).mean(axis=0) for k in keys)
                assert np.all((lo-1e-11 <= exact) & (exact <= hi+1e-11))
                options.append(labels)
        assert options, "no feasible run"
        choices[run] = options
    assert len(choices) == 11
    print("run count, min/max sizes of compatible sets", len(choices),
          min(map(len, choices.values())), max(map(len, choices.values())))
    for opts in product(*choices.values()):
        labels = {k:l for sub in opts for k, l in sub.items()}
        if np.all(abs(direct(group, labels)[:4]-printed) <= TOL):
            ok = True
            for run in choices:
                sub = {k:v for k, v in group.items() if k[:2] != run}
                expected = reference["omit"+run[0][-1]+str(run[1])]
                if not np.all(abs(direct(sub, labels)[:4]-expected[1]) <= TOL):
                    ok = False
                    break
            if ok:
                check_summary(group, labels, reference["rise"])
                print("full score and 11 omitted-run summaries jointly feasible")
                return choices, labels
    raise AssertionError("no simultaneous fit")


def bounds(group, choices, combine=False):
    low, high = [], []
    for run, options in choices.items():
        selected = {k:v for k, v in group.items() if k[:2] == run}
        if not selected:
            continue
        totals = []
        for labels in options:
            losses = np.zeros(7)
            for k, v in selected.items():
                z = labels[k]
                p = v.mean(axis=0)
                raw = np.mean((v-z)**2, axis=0)
                np.testing.assert_allclose(raw, (p-z)**2+v.var(axis=0), atol=1e-12)
                exact = (p-z)**2 if combine else raw
                linear = (p**2 if combine else (v**2).mean(axis=0))+(1-2*p)*z
                np.testing.assert_allclose(exact, linear, atol=1e-12)
                losses += exact
            b, _, _, _, now, old, zero = losses
            totals.append([b, now, old, zero, b-now, old-now, zero-now, .97*b-now])
        low.append(np.min(totals, axis=0))
        high.append(np.max(totals, axis=0))
    return np.array([np.sum(low, axis=0), np.sum(high, axis=0)])/len(group)


def show(label, band):
    print(label, " ".join(f"{lo:.9f}" if abs(hi-lo) < 1e-12 else f"[{lo:.9f},{hi:.9f}]"
                         for lo, hi in band.T))


def main(listing, summary):
    assert __debug__
    m = reader()
    reference = table(summary)
    with redirect_stdout(io.StringIO()):
        tags = m.read(listing)
        pool = m.select(tags)
    assert len(pool) == 777 and len({r.issue for r in pool}) == 708
    train = [r for r in pool if r.block != GULF]
    test = [r for r in pool if r.block == GULF]
    assert (len(train), len(test), len({r.block for r in train})) == (538, 239, 6)
    pred, slopes = predict(m, train, test)
    orig = m.forecasts(pool)[0]
    simple = m.forecasts(pool, simple=True)[0]
    ix = [r.block == GULF for r in pool]
    np.testing.assert_allclose(orig[ix], pred[:, :4], atol=1e-10, rtol=0)
    np.testing.assert_allclose(simple[ix], pred[:, [0, 0, 4, 5]], atol=1e-10, rtol=0)
    assert round(slopes[2], 8) == .14741784
    group, ends = cells(test, pred)
    check_summary(group, ends, reference["ending"])
    print("239 pairs 170 issues, ending check", *(f"{v:.8f}" for v in direct(group, ends)[:4]))
    print("standardized slopes recent with and without A history, earlier without",
          *(f"{slopes[k]:.8f}" for k in (2, 4, 5)))
    choices, example = admissible(group, ends, reference)
    print("own recent earlier zero, own-recent earlier-recent zero-recent .97own-recent")
    main_band = bounds(group, choices)
    show("primary", main_band)
    show("probability-first", bounds(group, choices, True))
    omit = []
    for k in choices:
        sub = {i:v for i, v in group.items() if i[:2] != k}
        omit.append(bounds(sub, choices))
    show("run-deletion range", np.stack([np.min([b[0] for b in omit], axis=0),
                                         np.max([b[1] for b in omit], axis=0)]))
    panels = {0:(test, pred)}
    for s in (-1, 1):
        with redirect_stdout(io.StringIO()):
            moving = [r for r in m.select(tags, s) if r.block == GULF]
        pv, co = predict(m, train, moving)
        np.testing.assert_allclose(co, slopes, atol=1e-10)
        panels[s*60] = moving, pv
    common = set.intersection(*[{key(r) for r in records} for records, _ in panels.values()])
    assert len(common) == 166
    shifts = []
    for move, (records, pv) in sorted(panels.items()):
        part, _ = cells(records, pv, common)
        assert len(part) == 132 and part.keys() <= group.keys()
        labels = {k:example[k] for k in part}
        check_summary(part, labels, reference["common"+str(move)])
        interval = bounds(part, choices)
        show("common"+str(move), interval)
        shifts.append(interval)
    print("reference losses verified for common 166-pair panel")
    checks = [main_band[:, 7], main_band[:, 5], main_band[:, 6],
              np.array([min(o[i, 4] for o in omit) for i in (0, 1)]),
              np.array([min(z[i, 4] for z in (shifts[0], shifts[2])) for i in (0, 1)])]
    def verdict(x):
        return "positive" if x[0] > 1e-10 else "negative" if x[1] < -1e-10 else "unresolved"
    print("3%, earlier, zero, every omission, both shifts, positive slope",
          *map(verdict, checks), slopes[4] > 0)


if __name__ == "__main__":
    main(*sys.argv[1:])
