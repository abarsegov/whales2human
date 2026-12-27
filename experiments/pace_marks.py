"""Stress test of the T-1469 forecast against suspect marks in past histories."""
import sys
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from statistics import median

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pace_support as base
import pma_verify as check


@dataclass
class History:
    t0: int
    track: list
    edges: set

    def feat(self, drop=()):
        t = [u/1e6 for u, i, _ in self.track if i not in drop]
        ans = []
        for a in (self.t0-20, self.t0-10):
            gaps = [y-x for x, y in zip(t, t[1:])
                    if a <= y < a+10 and x >= a-2 and .25 <= y-x <= 2]
            if len(gaps) < 3:
                return None
            ans.append(float(np.log(median(gaps))))
        return tuple(ans)


def histories(rows, clicks, buoys):
    groups = base.index_clicks(clicks)
    snaps = {(base.key(r), r["t0_rel"]): r for r in buoys}
    cases = []
    for r in rows:
        t0 = int(r["t0_rel"])
        clock = t0 * 1_000_000
        gaps = base.forbidden(snaps[base.key(r), r["t0_rel"]], 100, 2, 1, 10)
        both = []
        for s in ("a", "b"):
            data = groups[base.key(r), r["tid_"+s]]
            track = [p for p in data if clock-22_000_000 <= p[0] < clock]
            edges = set()
            past = [p for p in track if p[0] >= clock-20_000_000]
            for (_, i, a), (_, j, b) in combinations(past, 2):
                if any(max(a[k], b[k]) <= clock+599_000 and abs(a[k]-b[k]) in gaps[k]
                       for k in a.keys() & b.keys()):
                    edges.add(tuple(sorted((i, j))))
            h = History(t0, track, edges)
            np.testing.assert_allclose(h.feat(), [float(r[s+k]) for k in "12"],
                                       atol=1e-12, rtol=0)
            both.append(h)
        cases.append(both)
    return cases


def data():
    rows, clicks, buoys = base.load_data()
    d, x, y = base.vectors(rows)
    target = np.array([float(r["b3"]) for r in rows])
    cases = histories(rows, clicks, buoys)
    grouped = base.index_clicks(clicks)
    for r, b3 in zip(rows, target):
        track = grouped[base.key(r), r["tid_b"]]
        assert abs(base.feature(track, int(r["t0_rel"])+4)-b3) < 1e-12
    keep, _, _, within, _, _ = base.masks(rows, clicks, buoys, "primary")
    derived = np.array([bool(a.edges or b.edges) for a, b in cases])
    np.testing.assert_array_equal(derived, within)
    assert (len(rows), sum(keep), sum(within)) == (140, 70, 35)
    assert len(set.union(*(h.edges for pair in cases for h in pair))) == 77
    assert not (within & keep).any()
    xy = np.column_stack((x, y))
    np.testing.assert_allclose(xy[:, 0] + y, target, atol=1e-12, rtol=0)
    return d, xy, target, cases, within, keep


def predict(coef, data):
    return coef[:, 0] + data[:, :3] @ coef[:, 1:].T


def fit(xy, dates):
    """Affine coefficients on the original scale, last column zero for M0."""
    w = base.weights(dates)
    w *= len(w) / w.sum()
    out = np.zeros((2, 4))
    for j, n in enumerate((2, 3)):
        x = xy[:, :n]
        mu = np.average(x, axis=0, weights=w)
        sd = np.maximum(1e-8, np.sqrt(np.average((x-mu)**2, axis=0, weights=w)))
        D = np.column_stack((np.ones(len(x)), (x-mu)/sd))
        xtw = D.T * w
        beta = np.linalg.solve(xtw @ D + np.diag([0]+[20]*n), xtw @ xy[:, 3])
        out[j, 1:n+1] = beta[1:]/sd
        out[j, 0] = beta[0] - mu @ out[j, 1:n+1]
    return out


def held(d, train, test, skip=None):
    coefs, changes = {}, np.empty((len(test), 2))
    for date in sorted(set(d)):
        ix = d == date
        tr = ~ix if skip is None else ~ix & ~skip
        c = fit(train[tr], d[tr])
        coefs[date] = c
        changes[ix] = predict(c, test[ix])
        p, slope = check.fit((train[tr], d[tr]), (test[ix], d[ix]))
        np.testing.assert_allclose(changes[ix], p, atol=1e-11, rtol=0)
        assert abs(c[1, -1]-slope) < 1e-11
    return changes + test[:, 0, None], coefs


def scores(t, pred):
    loss = (t[:, None] - pred)**2
    return np.column_stack((loss, loss[:, 0]-loss[:, 1]))


def avg(d, v):
    return np.average(v, weights=base.weights(d), axis=0)


def anchor():
    d, xy, target, cases, within, keep = data()
    pred, coefs = held(d, xy, xy)
    table = scores(target, pred)
    overall = avg(d, table)
    np.testing.assert_allclose(overall[:2], [0.065394786, 0.064887982], atol=1e-8, rtol=0)
    print("140 held-date levels, 35 disputed windows, 77 distinct pairs.")
    print("M0 %.9f M1 %.9f gain %+.9f" % tuple(overall))
    weights = base.weights(d)
    contributions = []
    for name, ix in (("within", within), ("retained", keep), ("other", ~(within | keep))):
        share = weights[ix].sum() / weights.sum()
        delta = weights[ix] @ table[ix, 2] / weights.sum()
        contributions.append(delta)
        print(f"{name} n={ix.sum()} weight={share:.6f} contribution={delta:+.9f} "
              "own_caps M0=%.9f M1=%.9f gain=%+.9f" % tuple(avg(d[ix], table[ix])))
    assert abs(sum(contributions)-overall[2]) < 1e-12
    for date in coefs:
        ix = d == date
        print(date, f"n={ix.sum()} disputed={(ix & within).sum()} "
              f"gain={table[ix, 2].mean():+.9f} slope={coefs[date][1, -1]:+.9f}")
    print("Independent augmented least squares matches all predictions and slopes.")


LIMIT = 2_000_000


def graph(h):
    adj = {}
    for i, j in h.edges:
        adj.setdefault(i, set()).add(j)
        adj.setdefault(j, set()).add(i)
    return adj


def allowed(h):
    """Every removed vertex must retain at least one immediate neighbor."""
    adj = graph(h)
    keys = sorted(adj)

    def visit(start, drop):
        yield drop
        for k in range(start, len(keys)):
            v = keys[k]
            candidate = drop | {v}
            if all(adj[x]-candidate for x in candidate):
                yield from visit(k+1, candidate)

    return visit(0, set())


def options(h):
    values, valid, bad = set(), 0, 0
    for drop in allowed(h):
        if valid + bad >= LIMIT:
            raise OverflowError("too many admissible patterns")
        value = h.feat(drop)
        if value is None:
            bad += 1
        else:
            values.add(value)
            valid += 1
    assert h.feat() in values
    other, ok, invalid = check.choices(h.track, h.t0, h.edges)
    assert (valid, bad) == (ok, invalid)
    np.testing.assert_allclose(sorted(values), sorted(other), atol=1e-12, rtol=0)
    return values, valid, bad


def combined(da, b, y):
    if len(da)*len(b) > LIMIT:
        raise OverflowError("combined feature limit")
    rows = np.empty((len(da)*len(b), 4))
    rows[:, 0] = np.repeat([t[1] for t in b], len(da))
    rows[:, 1] = np.repeat([t[1]-t[0] for t in b], len(da))
    rows[:, 2] = np.tile(da, len(b))
    rows[:, 3] = y - rows[:, 0]
    return rows


def gain_bounds(x, i, d, xy, coefs):
    c = coefs[d[i]]
    diff = x[:, 3, None] - predict(c, x)
    delta = diff[:, 0]**2 - diff[:, 1]**2
    if len(x) > 1:
        # Validate every combination using a separately fitted design matrix.
        j = d != d[i]
        p, _ = check.fit((xy[j], d[j]), (x, np.repeat(d[i], len(x))))
        error = (x[:, 3, None] - p)**2
        np.testing.assert_allclose(delta, error[:, 0] - error[:, 1], atol=1e-11, rtol=0)
    return np.array([delta.min(), delta.max()])


def count_patterns(h):
    # Disconnected graphs factor. This counts only, before constructing any input.
    adj = graph(h)
    seen = set()
    n = 1
    for i in sorted(adj):
        if i in seen:
            continue
        stack, component = [i], set()
        while stack:
            j = stack.pop()
            component.add(j)
            stack.extend(adj[j] - component)
        seen |= component
        part = History(h.t0, h.track, {(a,b) for a,b in h.edges if a in component})
        n *= sum(1 for _ in allowed(part))
    if n > LIMIT:
        try:
            check.choices(h.track, h.t0, h.edges)
        except OverflowError:
            return n
        raise AssertionError("component count disagreement")
    return n


def envelope():
    d, xy, target, cases, within, keep = data()
    pred, coefs = held(d, xy, xy)
    orig = scores(target, pred)[:, 2]
    box = np.full((len(d), 3, 2), np.nan)
    counts = {"A": [], "B": []}
    details = []
    for i, (a, b) in enumerate(cases):
        aa = bb = None
        for name, h in zip("AB", (a, b)):
            n = count_patterns(h)
            if n > LIMIT:
                print(f"STOP row={i+1} side={name} date={d[i]} "
                      f"edges={len(h.edges)} vertices={len(graph(h))} patterns={n} limit={LIMIT}")
                continue
            values, ok, bad = options(h)
            assert n == ok+bad
            if name == "A":
                aa = sorted({max(-.5, min(.5, v-u)) for u, v in values})
                k = len(aa)
            else:
                bb = sorted(values)
                k = len(bb)
            counts[name].append((n, bad, k))
        for j, (da, pairs) in enumerate(((aa, [b.feat()]), ([xy[i, 2]], bb), (aa, bb))):
            if da is None or pairs is None or len(da)*len(pairs) > LIMIT:
                continue
            x = combined(da, pairs, target[i])
            bounds = gain_bounds(x, i, d, xy, coefs)
            assert bounds[0] <= orig[i]+1e-11 and orig[i] <= bounds[1]+1e-11
            if not within[i]:
                np.testing.assert_allclose(bounds, orig[i], atol=1e-11, rtol=0)
            box[i, j] = bounds
        if within[i]:
            details.append(f"{i+1} {len(aa) if aa else 'NA'} {len(bb) if bb else 'NA'} "
                           f"{orig[i]:+.9f} {box[i, 2, 0]:+.9f} {box[i, 2, 1]:+.9f}")
    for name, rows in counts.items():
        n, bad, size = np.array(rows).T
        print(name, f"scored={len(n)} patterns={n.sum()} invalid={bad.sum()} "
              f"largest_scored={max(n)} variable_inputs={sum(size>1)}")
    for date in [None, *sorted(set(d))]:
        ix = d != date if date else np.ones(len(d), bool)
        bounds = avg(d[ix], box[ix])
        print("all" if date is None else "omit "+str(date),
              "observed=%+.9f" % avg(d[ix], orig[ix]),
              *[f"{group}=[{l:+.9f},{r:+.9f}]" if np.isfinite(l) else group+"=unresolved"
                for group, (l, r) in zip(("A", "B", "AB"), bounds)])
    print("Independent enumeration agrees on all scored sets and counts. nan/NA = blocked.")
    print("row_1based_among_140 n_da n_B observed_gain min_AB max_AB")
    print(*details, sep="\n")


def rule(h, reverse):
    adj = graph(h)
    retained, deleted = set(), set()
    for _, i, _ in sorted(h.track, reverse=reverse):
        if retained.intersection(adj.get(i, ())):
            deleted.add(i)
        else:
            retained.add(i)
    assert all(adj[i] & retained for i in deleted)
    value = h.feat(deleted)
    return (h.feat() if value is None else value), int(value is None), len(deleted)


def repair(cases, target, reverse):
    out, fallback, tried = [], 0, 0
    for i, (a, b) in enumerate(cases):
        (a1, a2), f, m = rule(a, reverse)
        (b1, b2), g, n = rule(b, reverse)
        out.append([b2, b2-b1, np.clip(a2-a1, -.5, .5), target[i]-b2])
        fallback += f + g
        tried += m+n
    return np.asarray(out), fallback, tried


def summarize(label, d, target, keep, result):
    pred, coefs = result
    loss = scores(target, pred)
    print(label)
    print("  full M0=%.9f M1=%.9f gain=%+.9f" % tuple(avg(d, loss)))
    print("  retained M0=%.9f M1=%.9f gain=%+.9f" % tuple(avg(d[keep], loss[keep])))
    win = 0
    for date in sorted(coefs):
        ix = d == date
        gain = loss[ix, 2].mean()
        win += int(gain > 0)
        print(f"  {date} gain={gain:+.9f} slope={coefs[date][1, 3]:+.9f} "
              f"omit={avg(d[~ix], loss[~ix, 2]):+.9f} retained={loss[ix & keep, 2].mean():+.9f}")
    print("  date wins", win, "of", len(coefs))


def sign_test(d, xy, cases):
    print("Sign of added slope under any allowed A-only training changes")
    bounds = []
    for a, _ in cases:
        if count_patterns(a) > LIMIT:
            bounds.append([np.nan, np.nan])
            continue
        choices, _, _ = options(a)
        values = [max(-.5, min(.5, v-u)) for u, v in choices]
        bounds.append([min(values), max(values)])
    bounds = np.array(bounds)
    for date in sorted(set(d)):
        ix = d != date
        if not np.isfinite(bounds[ix]).all():
            print(f"  {date} unresolved (training includes over-budget A history)")
            continue
        z, dt = xy[ix].copy(), d[ix]
        w = base.weights(dt)
        w *= len(w) / w.sum()
        fit0 = fit(z, dt)
        residual = z[:, 3] - predict(fit0, z)[:, 0]
        assert abs(residual @ w) < 1e-10
        choices = w[:, None] * residual[:, None] * bounds[ix]
        ends = []
        for endpoint in (np.argmin, np.argmax):
            which = endpoint(choices, axis=1)
            x = z.copy()
            x[:, 2] = bounds[ix][np.arange(len(dt)), which]
            dot = (w*residual) @ x[:, 2]
            model = fit(x, dt)
            _, alt = check.fit((x, dt), (xy[~ix], d[~ix]))
            assert abs(model[1, 3]-alt) < 1e-11
            assert abs(dot) < 1e-10 or np.sign(dot) == np.sign(alt)
            ends.append((dot, alt))
        print(f"  {date} numerator=[{ends[0][0]:+.9f},{ends[1][0]:+.9f}] "
              f"slopes at numerator endpoints {ends[0][1]:+.9f} {ends[1][1]:+.9f}")


def training():
    d, xy, target, cases, within, keep = data()
    baseline, _ = held(d, xy, xy)
    for reverse, name in enumerate(("earlier", "later")):
        edited, fallback, tried = repair(cases, target, bool(reverse))
        changed = (np.abs(edited[:, :3] - xy[:, :3]) > 1e-12).any(axis=1)
        assert not changed[~within].any()
        print(name, f"drop attempts across histories={tried} fallbacks={fallback} inputs changed={sum(changed)}")
        fixed = held(d, xy, edited)
        np.testing.assert_allclose(fixed[0][~within], baseline[~within], atol=1e-11, rtol=0)
        summarize(name + " fixed", d, target, keep, fixed)
        summarize(name + " refit", d, target, keep, held(d, edited, edited))
    summarize("omit disputed from training", d, target, keep, held(d, xy, xy, within))
    sign_test(d, xy, cases)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("anchor", "envelope", "training"):
        raise SystemExit("choose anchor, envelope or training")
    globals()[sys.argv[1]]()
