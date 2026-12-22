"""Rational lower bounds for T-1349, conditional on extracted observations."""
from collections import defaultdict
from fractions import Fraction as Q
import importlib.util
from math import isqrt
from pathlib import Path
from statistics import median
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("refit", Path(__file__).with_name("range_refit.py"))
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
RECT = [(Q(-1), Q(-50)), (Q(1), Q(-50)), (Q(1), Q(50)), (Q(-1), Q(50))]
ZERO = Q(0)


def cut(poly, signed):
    """Sutherland-Hodgman clipping, retaining the closed boundary."""
    out = []
    u = poly[-1]
    x = signed(u)
    for v in poly:
        y = signed(v)
        if x*y < 0:
            out.append(tuple((a*y-b*x)/(y-x) for a, b in zip(u, v)))
        if y >= 0:
            out.append(v)
        u, x = v, y
    return list(dict.fromkeys(out))


def bounds(d, depth):
    """Enclose horizontal range at nonnegative travel d, in integer millimetres."""
    assert d >= 0
    square = max(ZERO, ((1500*d)**2 - depth**2)*1000000)
    lower = isqrt(square.numerator // square.denominator)
    return lower, lower + int(lower*lower != square)


def inputs(data, active):
    t, d, z, y, blocks = data
    origin = Q(float((min(t)+max(t))/2))
    return [(Q(float(d[i])), (Q(float(t[i]))-origin)/1000000, int(y[i]),
             Q(float(z[i])), int(blocks[i])) for i in np.flatnonzero(active)]


def travel(row, point):
    d, tau, side, _, _ = row
    return side*(d-point[0]-point[1]*tau)


def limit(row):
    return max(ZERO, row[3]/1500-Q(1,50))


def admissible(rows):
    region = RECT
    for row in rows:
        region = cut(region, lambda pt: travel(row, pt)-limit(row))
        if not region:
            return []
    return region


def bracket(rows, poly):
    """The median is coordinatewise increasing, including for even block size."""
    lows, highs = defaultdict(list), defaultdict(list)
    for row in rows:
        values = [travel(row, pt) for pt in poly]
        k = row[-1]
        lows[k].append(Q(bounds(min(values), row[3])[0]))
        highs[k].append(Q(bounds(max(values), row[3])[1]))
    a = [median(seq) for seq in lows.values()]
    b = [median(seq) for seq in highs.values()]
    return max(a)-min(b), max(b)-min(a)


def bisect_region(poly, tau):
    ranges = [(min(v), max(v)) for v in zip(*poly)]
    widths = [b-a for a,b in ranges]
    axis = int(widths[1]*tau > widths[0])
    if widths[axis] == 0:
        return []
    mid = sum(ranges[axis])/2
    return [cut(poly, lambda pt: side*(pt[axis]-mid)) for side in (-1,1)]


def certify(rows, target):
    root = admissible(rows)
    assert root
    tau = max(abs(v[1]) for v in rows)
    stack = [(root, 0)]
    seen, deepest = 0, 0
    lower = None
    while stack:
        if seen >= 10000:
            return "unresolved", None, seen, deepest
        poly, depth = stack.pop()
        seen += 1
        deepest = max(deepest, depth)
        low, _ = bracket(rows, poly)
        if low >= target:
            lower = low if lower is None else min(low, lower)
            continue
        center = tuple(sum(coords)/len(poly) for coords in zip(*poly))
        for pt in [center, *poly]:
            if all(travel(v, pt) > limit(v) for v in rows):
                if bracket(rows, [pt])[1] < target:
                    return "counterexample", None, seen, deepest
        parts = bisect_region(poly, tau)
        if depth == 30 or not parts:
            return "unresolved", None, seen, deepest
        stack.extend((part, depth+1) for part in parts)
    return "certified", lower, seen, deepest


def checks():
    assert bounds(Q(1), Q(900)) == (1200000, 1200000)
    assert bounds(Q(1, 1500), Q(2)) == (0,0)
    assert bounds(Q(1, 500), Q(1)) == (2828,2829)
    edge = cut(RECT, lambda v: v[0]-1)
    assert len(edge) == 2 and cut(edge, lambda v: v[1]-50) == [(1,50)]
    assert not cut(edge, lambda v: -v[0])
    # Two ranges always 1500 m apart, independent of the offset.
    rows = [(Q(i), ZERO, 1, ZERO, i) for i in (1,2)]
    assert certify(rows, 1400000)[0] == "certified"
    assert certify(rows, 1600000)[0] == "counterexample"


def crosscheck(data, active, rows, lower):
    grid = np.arange(-1000,1001)/1000, np.arange(-500,501)/1e7
    t = data[0]
    origin = float((min(t)+max(t))/2)
    fit = r.select(data, active, origin, grid)
    result = r.span(data, active, origin, fit)
    r.verify(data, active, origin, result)
    value, (o,p) = result
    point = Q(o), Q(p)*1000000
    assert abs(point[0]) <= 1 and abs(point[1]) <= 50+Q(1,10**10)
    assert all(travel(v, point) >= limit(v)-Q(1,10**10) for v in rows)
    if lower is not None:
        assert float(lower)/1000 <= value+1e-6
    return value


def main(src, path):
    checks()
    data = r.extract(src, path)
    t, _, _, _, b = data
    _, hours = r.window_masks(t)
    cache = {}
    for name, goal, masks in [("full",2000,[b>=0]), ("block",1400,[b!=k for k in set(b)]),
                              ("all hour sets",1400,hours)]:
        results = []
        for active in masks:
            key = (goal, active.tobytes())
            if key not in cache:
                rows = inputs(data, active)
                status, lower, count, level = certify(rows, goal*1000)
                witness = crosscheck(data, active, rows, lower)
                cache[key] = status, lower, count, level, witness
            results.append(cache[key])
        print(name, "target", goal, "m, cases", len(results),
              {s:sum(v[0] == s for v in results) for s in ['certified','counterexample','unresolved']})
        if all(v[1] is not None for v in results):
            bound = min(v[1] for v in results)
            print(f"  conservative floor {int(bound)//1000} m, fine-grid example {min(v[4] for v in results):.3f} m")
        print("  maximum polygons per case", max(v[2] for v in results), "depth", max(v[3] for v in results))
    print("Synthetic checks and fine-grid witness checks passed.")


if __name__ == "__main__":
    main(*sys.argv[1:])
