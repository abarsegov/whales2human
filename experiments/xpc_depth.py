"""Exact oracle gains for choosing between two clipped depth forecasts. Python 3.10+."""
import hashlib
import runpy
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

import choice_check

PINS = {
    "score.py": "6cd7a40639cd318d4f042180b55c8c617946db1e5ad72ff617f8be7ce826b8ae",
    "inputs.sha256": "fb28043d154b86ffa985b0178e2d7dad364eb87b6c9d3c4383eb235451e75e40",
}


def restore(root):
    base = Path(root) / "experiments/pace-crossover"
    for name, digest in PINS.items():
        assert hashlib.sha256((base / name).read_text().rstrip().encode()).hexdigest() == digest
    reader = runpy.run_path(str(base / "score.py"))
    reader["verify"]()
    counts = Counter()
    data = list(reader["replay"](True, counts))
    assert len({(r.recorder, r.stamp, r.b, r.minute + 2) for r in data}) == len(data) == 2374
    assert Counter(r.status for r in data) == {"scored": 1193, "short": 702, "missing": 479}
    assert all(r.x < r.y and 0 <= abs(r.fx - r.fy) <= 20 and
               (r.target is None) == (r.status != "scored") for r in data)
    return reader, data


def file_id(r):
    return r.recorder, r.stamp


def groups(rows):
    by = defaultdict(list)
    for r in rows:
        by[file_id(r), r.b, r.x, r.y].append(r)
    return list(by.values())


def weights(rows, flat=False):
    # Every member of a block has the same weight, including forecast ties.
    files = Counter(map(file_id, rows))
    runs = defaultdict(set)
    for r in rows:
        runs[r.run].add(file_id(r))
    wt = {file_id(r): (F(1, len(rows)) if flat else
                      F(1, len(runs) * len(runs[r.run]) * files[file_id(r)])) for r in rows}
    assert sum(wt[file_id(r)] for r in rows) == 1
    return wt


def blend(known, free=0, high=0):
    # Weighted median of projected target positions z/d, adding free endpoint mass.
    points = [(F(z, d), d) for d, z in known] + [(F(0), free - high), (F(1), high)]
    total = sum(w for _, w in points)
    cumulative = 0
    for mid, weight in sorted(points):
        cumulative += weight
        if 2 * cumulative >= total:
            return sum(w * abs(z - mid) for z, w in points)
    raise AssertionError()


def order_bounds(rows):
    known, free = [], []
    for x, y, t in rows:
        d = abs(x - y)
        if t is None:
            free.append(d)
        else:
            known.append((d, max(0, min(d, t - min(x, y)))))
    lo = sum(z for d, z in known)
    hi = sum(d - z for d, z in known)
    oracle = sum(min(z, d - z) for d, z in known)
    sums = {0}
    for d in free:
        sums |= {s + d for s in sums}
    mass = sum(free)
    hard_max = max(min(lo + s, hi + mass - s) for s in sums) - oracle
    blend_max = max(blend(known, mass, s) for s in sums)
    return min(lo, hi) - oracle, hard_max, blend(known), blend_max


def bounds(rows):
    parts = [order_bounds([(x, y, t) for x, y, t in rows if (x-y)*sign > 0])
             for sign in (1, -1)]
    result = tuple(map(sum, zip(*parts)))
    assert result == choice_check.check(rows)
    return result


def tests():
    choice_check.selfcheck()
    for target in (None, -1, F(3, 2), 5):
        toy = [(0, 3, target), (1, 3, None), (0, 4, None), (3, 2, 0), (0, 0, 1)]
        lower, upper, soft_min, soft_max = bounds(toy)
        grid = [[t] if t is not None else [F(j, 2) for j in range(2*x-1, 2*y+2)]
                for x, y, t in toy]
        for values in product(*grid):
            h, s = choice_check._gains([(x, y, v) for (x, y, _), v in zip(toy, values) if x != y])
            assert lower <= h <= upper and soft_min <= s <= soft_max


def compute(block):
    rows = [(r.fx, r.fy, r.target) for r in block]
    _, cap, _, soft_cap = bounds([(x, y, None) for x, y, _ in rows])
    h, hmax, b, bmax = bounds(rows)
    assert 0 <= h <= hmax <= cap == soft_cap and 0 <= b <= bmax <= cap
    rivals = [(x, y, min(x, y), max(x, y)) for x, y, _ in rows]
    margin = []
    for rule in zip(*rivals):
        known = sum(abs(a-r.target) - abs(r.f-r.target)
                    for a, r in zip(rule, block) if r.target is not None)
        free = sum(abs(a-r.f) for a, r in zip(rule, block) if r.target is None)
        margin.append((sum(abs(a-r.f) for a, r in zip(rule, block)), known-free, known+free))
    pace_cap, pace_lo, pace_hi = map(min, zip(*margin))
    assert pace_cap <= cap and pace_hi <= hmax
    return dict(design=cap, hard_lo=h, hard_hi=hmax, mix_lo=b, mix_hi=bmax,
                fast_cap=pace_cap, fast_lo=pace_lo, fast_hi=pace_hi)


def aggregate(blocks, flat=False):
    wt = weights([r for g, _ in blocks for r in g], flat)
    return {k: sum(vals[k] * wt[file_id(g[0])] for g, vals in blocks)
            for k in blocks[0][1]}


def display(values):
    return " ".join(f"{k}={float(v):.6f}" for k, v in values.items())


def evaluate(rows, issued):
    blocks = [(g, compute(g)) for g in groups(rows)]
    runs = sorted({r.run for r in rows})
    counts = (len(rows), len(set(map(file_id, rows))), len(runs), len(blocks),
              sum(r.fx != r.fy for r in rows))
    assert counts == ((2374, 205, 21, 1283, 886) if issued else (1193, 175, 20, 743, 455))
    print("rows files runs blocks differing", *counts)
    print("status", sorted(Counter(r.status for r in rows).items()))
    primary = aggregate(blocks)
    for key in primary:
        positive = [g for g, v in blocks if v[key] > 0]
        print(key, "positive blocks rows runs", len(positive), sum(map(len, positive)),
              len({g[0].run for g in positive}))
    print("panel", display(primary))
    print("flat", display(aggregate(blocks, True)))
    print("drop BLE2018-384", display(aggregate([(g, v) for g, v in blocks
                                               if g[0].recorder != "BLE2018-384"])))
    deletions = [aggregate([(g, v) for g, v in blocks if g[0].run != run]) for run in runs]
    for func in (min, max):
        print("omit", func.__name__, display({k: func(d[k] for d in deletions) for k in primary}))
    parent = [round(float(primary[k]), 6) for k in ("fast_cap", "fast_lo", "fast_hi")]
    assert parent == ([0.470101, -4.527137, -0.374198] if issued else
                      [0.285285, -1.993276, -1.993276])
    print("PASS parent roster and scores, synthetic interiors, exhaustive endpoint checks")


if __name__ == "__main__":
    root, mode = sys.argv[1:]
    assert mode in {"measured", "issued"} and __debug__
    tests()
    _, data = restore(root)
    evaluate([r for r in data if mode == "issued" or r.status == "scored"], mode == "issued")
