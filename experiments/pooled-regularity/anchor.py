"""FL209. Rebuild comparisons and ablate the current outside span."""

from collections import Counter
from fractions import Fraction as F
from itertools import groupby
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pool


def extremes(r):
    gaps = [b-a for a, b in zip(r.m, r.m[1:])]
    return max(gaps), min(gaps)


def ratio(r):
    hi, lo = extremes(r)
    return F(hi)/F(lo)


def sign(x):
    return int(x > 0)-int(x < 0)


def change(later, earlier):
    hi, lo = extremes(later)
    h, l = extremes(earlier)
    return sign(hi*l-h*lo)


def key(c):
    h, l = extremes(c.y)
    category = (c.y.n, 2*h <= 3*l) if c.y.n <= 7 else (8, False)
    return c.panel, c.x.scope, c.x.role, c.x.n, category


def edges(cases):
    for _, group in groupby(sorted(cases, key=key), key=key):
        earlier = None
        for current in sorted(group, key=lambda c: c.z.s):
            if earlier is not None and earlier.z.e < current.z.s:
                yield earlier, current
            earlier = current


def donors(catalogue, side, n):
    rows = [getattr(c, side) for c in catalogue]
    same = [r for r in rows if r.n == n]
    return [ratio(r) for r in (same or rows)], int(not same)


def compare(a, b, cases):
    train = [c for c in cases if c.panel == "S19A" and c.cluster != b.cluster]
    assert a.cluster == b.cluster and b.x.n == a.x.n
    outside, fall_x = donors(train, "x", a.x.n)
    focal, fall_z = donors(train, "z", a.z.n)
    previous = ratio(a.x)
    carry = change(b.y, a.z)
    x = change(b.x, a.x)
    y = change(b.y, a.y)
    z = change(b.z, a.z)
    assert abs(x*z) == 1
    shared = (a.z.tag, a.z.i) == (b.y.tag, b.y.i)
    if shared:
        assert a.z is b.y and carry == 0
    tie_broken = carry or sign(median(focal) - ratio(a.z))
    x_median = sign(median(outside)-previous)
    x_average = F(sum(sign(value - previous) for value in outside), len(outside))
    predictions = [x, y, carry, tie_broken, x_median, x_average]
    credits = tuple((1+F(p)*z)/2 for p in predictions)
    return b.cluster, b.panel, shared, credits, fall_x, fall_z


def report(label, rows):
    if not rows:
        print(label, "empty")
        return -1
    values = [tuple(r[3]) for r in rows]
    totals = tuple(map(sum, zip(*values)))
    gains = [totals[0]-t for t in totals[3:]]
    n = len(values)
    print(label, n, *(f"{float(t/n):.6f}" for t in totals),
          "min-diff", f"{float(min(gains)/n):+.6f}")
    return min(gains)/n


def main():
    cases, _ = pool.roster()
    rows = [compare(a, b, cases) for a, b in edges(cases)]
    values = [r[3] for r in rows]
    assert len(rows) == 63
    sums = tuple(map(sum, zip(*values)))
    assert sums[:3] == (39, 29, F(77, 2))
    print("reconstructed scores", *sums[:3])
    print("fallbacks X, Z", sum(r[4] for r in rows), sum(r[5] for r in rows))
    for i, expected in [(1, (20, 10)), (2, (3, 8))]:
        assert tuple(sum(v[0] == j and v[i] == 1-j for v in values)
                     for j in (1, 0)) == expected
    table = Counter()
    for _, _, shared, v, _, _ in rows:
        tie = v[2] == F(1, 2)
        category = ("shared" if shared else "other-tie") if tie else (
            "agree" if v[0] == v[2] else "opposite")
        table[category, int(v[0])] += 1
    delta = 0
    for label in ("agree", "opposite", "shared", "other-tie"):
        w, l = table[label, 1], table[label, 0]
        weight = {"agree": 0, "opposite": 1}.get(label, F(1, 2))
        gain = weight*(w-l)
        delta += gain
        print(label, "X correct/incorrect and X minus carry credits", w, l, gain)
    assert delta == sums[0]-sums[2] == F(1, 2)
    print("group n X Y carry tie-broken X-median X-mean")
    gain = report("both", rows)
    report("shared", [r for r in rows if r[2]])
    checks = [report("distinct", [r for r in rows if not r[2]])]
    for panel in ["S19A", "S04"]:
        checks.append(report(panel, [r for r in rows if r[1] == panel]))
    for i, key in enumerate(sorted({c.cluster for c in cases}), 1):
        checks.append(report(f"omit{i:02}", [r for r in rows if r[0] != key]))
    print("new-cue gate", gain >= F(1, 20) and min(checks) > 0)


if __name__ == "__main__":
    main()
