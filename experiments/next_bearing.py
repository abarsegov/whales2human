"""Retrospective bearing forecast across whole, consecutive 10-minute blocks."""
from collections import Counter, defaultdict
from datetime import timedelta
from itertools import combinations
from pathlib import Path
import math
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pacific_current as panel
import nbq_verify as independent


def slope(t):
    z, speed = panel.rate(t)
    alt = independent.slope(t.tolist())
    assert np.allclose((z, speed), alt, atol=1e-9, rtol=1e-10)
    return float(z), float(speed)


def nominations(files, groups):
    choices = {}
    for run_id, group in enumerate(groups):
        for rec, i, j, _, _, _ in group:
            a, b = files[rec][i], files[rec][j]
            lo, hi = max(a[0, 0], b[0, 0]), min(a[-1, 0], b[-1, 0])
            x, y = [t[(t[:, 0] >= lo) & (t[:, 0] <= hi)] for t in (a, b)]
            assert min(len(x), len(y)) >= 4 and hi - lo >= 120
            zi, zj = slope(x)[0], slope(y)[0]
            c = math.cos(math.radians(x[:, 1].mean() - y[:, 1].mean()))
            for focal, other, own, cue in [(i, j, zi, c*zj), (j, i, zj, c*zi)]:
                if files[rec][focal][-1, 0] < 450:
                    continue
                key = rec, focal
                rank = lo-hi, other
                if key not in choices or rank < choices[key][0]:
                    choices[key] = rank, run_id, own, cue
    return choices


def outcome(points):
    later = points[points[:, 0] >= points[0, 0] + 60]
    if len(later) < 4 or later[-1, 0] - later[0, 0] < 120:
        return "short"
    # Exact sign for integer seconds and bearings saved to hundredths.
    x, y = np.rint(later * [1, 100]).astype(np.int64).T
    num = len(x) * (x @ y) - x.sum() * y.sum()
    estimate = slope(later)[1]
    if num == 0:
        assert abs(estimate) < 1e-9
        return "flat"
    assert np.sign(estimate) == np.sign(num)
    return int(num > 0)


def match(files, calls, radius):
    dates = {(panel.site(rec), panel.date(rec)): rec for rec in files}
    assert len(dates) == len(files)
    rejected, scored, occupied = Counter(), [], set()
    for (rec, i), (_, run, own, cue) in sorted(calls.items()):
        s = panel.site(rec)
        after = dates.get((s, panel.date(rec) + timedelta(seconds=600)))
        if after is None:
            rejected["no next block in table"] += 1
            continue
        before = {k: p[-1, 1] for k, p in files[rec].items() if p[-1, 0] >= 450}
        future = {k: p[0, 1] for k, p in files[after].items() if p[0, 0] <= 90}
        edges = [(u, v) for u, x in before.items() for v, y in future.items()
                 if abs(panel.wrap(x - y)) <= radius]
        targets = [v for u, v in edges if u == i]
        if not targets:
            rejected["no near start"] += 1
            continue
        if len(targets) != 1 or sum(v == targets[0] for _, v in edges) != 1:
            rejected["ambiguous"] += 1
            continue
        j, = targets
        assert (after, j) not in occupied
        occupied.add((after, j))
        label = outcome(files[after][j])
        if isinstance(label, str):
            rejected[label] += 1
            continue
        scored.append((run, s, own, cue, label))
    assert sum(rejected.values()) + len(scored) == len(calls)
    return scored, rejected


def coverage(scored):
    return len(scored), len({v[0] for v in scored}), len({v[1] for v in scored})


def support(files, groups, calls, scored, rejected):
    # Re-issue every prediction with every other block removed. Ignore
    # run number, used solely to group observations for evaluation.
    blockwise = {}
    for rec, tracks in files.items():
        single = {rec: tracks}
        partial = nominations(single, panel.grouped(single))
        blockwise.update(partial)
    assert set(calls) == set(blockwise)
    for k, (rank, _, own, cue) in calls.items():
        alt = blockwise[k]
        assert rank == alt[0] and (own, cue) == alt[2:]
    print("source pairs", sum(map(len, groups)), "runs", len(groups))
    print("forecasts", len(calls), "source blocks", len({x[0] for x in calls}))
    print("all nominations and scores identical with every other block hidden")
    print("excluded", sorted(rejected.items()))
    print("scored rows runs sites", *coverage(scored))
    print("support gate", all(x >= y for x, y in zip(coverage(scored), (40, 16, 2))))


def losses(scored):
    ids = np.array([r[0] for r in scored])
    b, a, y = np.array([r[2:] for r in scored]).T
    p = .5 + np.stack((b, .75*b, .75*b + .25*a), axis=1) / 8
    assert np.all((p >= .125) & (p <= .875))
    loss, flipped = (p - y[:, None])**2, (p - (1-y[:, None]))**2
    means = np.array([loss[ids == g].mean(axis=0) for g in sorted(set(ids))])
    delta = means[:, :2] - means[:, 2:]
    expected = independent.gains([(g, x, z, label) for g, _, x, z, label in scored])
    assert np.allclose(expected, delta.mean(axis=0), atol=1e-11, rtol=0)
    return means, delta, loss, flipped


def line(label, vector):
    print(label, *(f"{v:+.8f}" for v in vector))


def forecast(scored):
    means, delta, _, _ = losses(scored)
    n = len(means)
    ix = np.random.default_rng(4259).integers(n, size=(10000, n))
    lo, hi = np.percentile(delta[ix].mean(axis=1), (2.5, 97.5), axis=0)
    print("positive slopes", sum(y for *_, y in scored), "of", len(scored))
    line("loss own shrunk combined", means.mean(axis=0))
    line("gain own shrunk", delta.mean(axis=0))
    line("lower", lo)
    line("upper", hi)
    print("effect and interval gate", bool(np.all(delta.mean(axis=0) >= .010) and np.all(lo > 0)))


def stress(files, calls, scored):
    _, delta, loss, flipped = losses(scored)
    for idx, kind in enumerate(("run", "site")):
        levels = sorted({r[idx] for r in scored})
        if len(levels) < 2:
            print(kind, "omission undefined")
            continue
        values = [losses([r for r in scored if r[idx] != k])[1].mean(axis=0) for k in levels]
        line(kind + " omission minimum", np.min(values, axis=0))
        line(kind + " omission maximum", np.max(values, axis=0))
    strict, _ = match(files, calls, 3)
    print("3 degrees rows runs sites", *coverage(strict))
    if strict:
        line("strict gains", losses(strict)[1].mean(axis=0))
    sizes = Counter(r[0] for r in scored)
    wt = np.array([1 / (len(sizes) * sizes[r[0]]) for r in scored])
    for k, kind in enumerate(("own", "shrunk")):
        g = (loss[:, k] - loss[:, 2])*wt
        alt = (flipped[:, k] - flipped[:, 2])*wt
        assert abs(g.sum() - delta[:, k].mean()) < 1e-11
        line(kind + " attainable gain", (np.minimum(g, alt).sum(), np.maximum(g, alt).sum()))
        decrease = np.sort(g-alt)[::-1]
        if g.sum() <= 1e-12:
            count = 0
        else:
            candidates = np.flatnonzero(np.cumsum(decrease) >= g.sum() - 1e-12)
            count = int(candidates[0]) + 1 if candidates.size else "impossible"
        print(kind, "reversals to nonpositive", count)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("assertions required")
    mode, path = sys.argv[1:]
    files = panel.load(Path(path))
    groups = panel.grouped(files)
    assert len(groups) == 46 and sum(map(len, groups)) == 430
    calls = nominations(files, groups)
    scored, rejected = match(files, calls, 6)
    if mode == "support":
        support(files, groups, calls, scored, rejected)
    elif not scored:
        raise ValueError("no targets")
    elif mode == "forecast":
        forecast(scored)
    elif mode == "stress":
        stress(files, calls, scored)
    else:
        raise ValueError("choose support, forecast or stress")
