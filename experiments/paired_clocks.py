"""Replay #775 and #799 on measured #429 links. See paired-clocks-plan.md."""
from contextlib import redirect_stdout
from hashlib import file_digest
from importlib.util import module_from_spec, spec_from_file_location
from io import StringIO
from pathlib import Path
import sys

import numpy as np

MARCH = "sw15_078"
CUT = 1634625  # centiseconds on c
SOURCES = {
    "pace_transfer": "e0cec289cef68796edbfc3accc336a075d2611fd4e0136076eff50061ead48f5",
    "marked_break": "8ceb93b5456c3b2fdb6a209a014d84387805ed50d70a096151d36b7495e4fa45",
}


def load(folder, name):
    path = folder / (name + ".py")
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != SOURCES[name]:
            raise ValueError(f"Expected the pinned {name}.py")
    spec = spec_from_file_location(name, path)
    src = module_from_spec(spec)
    spec.loader.exec_module(src)
    return src


def measured(row, pairs):
    day, order, start = row[:3]
    if day != MARCH:
        return True
    # Reverse direction does not change the pair's physical grid.
    pair = "".join(sorted(order))
    t = 100 * int(start)
    use = (pair == "ab" or
           (pair in ("ac", "bc") and t + 4000 - pairs[pair] <= CUT) or
           (pair == "cd" and t >= CUT))
    # Independent cross-check. Use the nominal a axis just to locate the
    # boundary. Do not link c/d with a/b to score anything after that point.
    boundary = 1881309
    begin = t + {"a": 0, "b": 122422, "c": 246684}[pair[0]]
    before = set(order) <= set("abc") and begin + 4000 <= boundary
    after = set(order) == set("cd") and begin >= boundary
    assert use == (before or after or set(order) == set("ab"))
    return use


def fit(x, y, keep):
    # Free intercept, ten units of penalty per standardized slope.
    center, scale = x[keep].mean(0), x[keep].std(0)
    design = np.c_[np.ones(len(y)), (x - center) / np.where(scale, scale, 1)]
    penalty = np.sqrt(10) * np.eye(design.shape[1])[1:]
    mat = np.vstack((design[keep], penalty))
    rhs = np.r_[y[keep], np.zeros(len(penalty))]
    return design[~keep] @ np.linalg.lstsq(mat, rhs, rcond=None)[0]


def predict(rows, pace):
    day, order, start = [np.array([r[i] for r in rows]) for i in range(3)]
    assert len(set(zip(day, order, start))) == len(rows)
    x = np.asarray([r[6 if pace else 5] for r in rows])
    if pace:
        delta, y = np.array([r[7:] for r in rows]).T
        base = .25 * (x[:, 1] - x[:, 2])
        pred = np.c_[base, base + .1 * delta, base * 0,
                     base + .1 * (x[:, 4] - x[:, 3]), base * 0, base * 0]
    else:
        gap, delta, stale = np.array([r[7:] for r in rows]).T
        y = (gap > 1.5).astype(float)
        pred = np.zeros((len(y), 3))
    for d in np.unique(day):
        train = day != d
        baseline = fit(x, y, train)
        if pace:
            pred[~train, 4] = baseline
            pred[~train, 5] = fit(np.c_[x, delta], y, train)
        else:
            pred[~train] = np.clip(np.c_[baseline, baseline + .1 * delta[~train],
                                         baseline + .1 * stale[~train]], 0, 1)
    return day, order, y, (pred - y[:, None])**2


def check_original(src, rows, pace, scores, by_day):
    out = StringIO()
    with redirect_stdout(out):
        src.score(rows, False)
    fields = [s.split() for s in out.getvalue().splitlines()]
    tag = "equal" if pace else "total"
    line, = [s for s in fields if s[0] == tag]
    assert int(line[1]) == len(rows)
    np.testing.assert_allclose(scores, np.array(line[-len(scores):], float), atol=1e-12, rtol=0)
    for d, vals in by_day.items():
        line, = [s for s in fields if s[0] == d] if pace else [
            s for s in fields if s[:2] == ["date", d]]
        np.testing.assert_allclose(vals, np.array(line[-len(scores):], float), atol=1e-12, rtol=0)
    if not pace:
        return int(next(s[-1] for s in fields if s[0] == "shift"))
    return "-"


def report(src, rows, pace, label, fixed=None):
    day, order, y, loss = fixed if fixed is not None else predict(rows, pace)
    dates = sorted(set(day))
    assert len(rows) == len(day)
    by_day, support = {}, []
    for d in dates:
        mask = day == d
        support.append(mask.sum())
        groups = [mask & (order == p) for p in sorted(set(order[mask]))]
        by_day[d] = np.mean([loss[g].mean(0) for g in groups], axis=0)
        if d == MARCH:
            print("links", label, *(f"{order[g][0]}={g.sum()}" for g in groups))
        print("day", label, d, mask.sum(), "-" if pace else int(y[mask].sum()), *by_day[d])
    means = np.array(list(by_day.values()))
    scores = means.mean(0)
    rot = "NA" if fixed is not None else check_original(src, rows, pace, scores, by_day)
    wins = means[:, 1] < means[:, 0]
    if pace:
        gate = (sum(n >= 30 for n in support) >= 6 and scores[1] <= .99 * scores[0]
                and scores[1] < min(scores[2:4]) and wins.sum() >= 6
                and scores[5] < scores[4] and
                np.mean([r[0] - r[1] for d, r in by_day.items() if d != "sw15_061"]) > 0)
        joint = "-"
    else:
        joint = int((wins & (means[:, 1] < means[:, 2])).sum())
        omit = (means.sum(0) - means) / (len(dates) - 1)
        gate = joint >= 6 and scores[1] < min(scores[0], scores[2]) and (
            omit[:, 1] < np.minimum(omit[:, 0], omit[:, 2])).all()
    print("result", label, len(day), "-" if pace else int(y.sum()), len(dates),
          min(support), int(wins.sum()), joint, rot, bool(gate), *(f"{v:.10f}" for v in scores))


def audit(src, data, pace):
    prefix = "pace-" if pace else "gap-"
    rows = list(src.sample(data))
    pairs = src.PAIRS[MARCH]
    mask = np.array([measured(r, pairs) for r in rows])
    known = [r for r, ok in zip(rows, mask) if ok]
    assert len(rows) == (2753 if pace else 3092)
    if not pace:
        assert sum(r[7] > 1.5 for r in rows) == 209
    report(src, rows, pace, prefix + "original")
    report(src, known, pace, prefix + "old-fit", tuple(a[mask] for a in predict(rows, pace)))
    report(src, known, pace, prefix + "known")
    report(src, [r for r in known if r[0] != MARCH or "d" not in r[1]], pace, prefix + "no-cd")
    report(src, [r for r in known if r[0] != MARCH], pace, prefix + "no-March")
    if pace:
        past = [r for r in src.sample(data, past_only=True) if measured(r, pairs)]
        report(src, past, True, "pace-past")
    else:
        report(src, [r for r in known if r[6] >= 6], False, "gap-six")


if __name__ == "__main__":
    a, b, file = map(Path, sys.argv[1:])
    p = load(a, "pace_transfer")
    g = load(b, "marked_break")
    assert p.PAIRS == g.PAIRS and p.SHA == g.SHA and p.BLOCK == g.BLOCK == 40 * 10**9
    clicks = p.read(file)  # Identical readers, includes the S429C digest check.
    audit(p, clicks, True)
    audit(g, clicks, False)
