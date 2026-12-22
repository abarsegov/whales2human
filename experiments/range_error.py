"""Bounded independent path-delay errors, conditional on the T-1349 clock filter."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
import importlib.util
import math
from pathlib import Path
from statistics import median
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("blind", Path(__file__).with_name("range_blind.py"))
blind = importlib.util.module_from_spec(spec)
spec.loader.exec_module(blind)
n = blind.n
c = n.c
ERR = Q(1, 50)


def enclosure(rows, polygon):
    """Bound the smallest error-adjusted span; common units are millimetres."""
    # For each block take monotone medians of lower/upper distance endpoints.
    bins = defaultdict(lambda:[[],[],[],[]])
    for row in rows:
        values = [c.travel(row, p) for p in polygon]
        z, k = row[-2:]
        a = c.bounds(max(z/1500, min(values)-ERR), z)[0]
        b = c.bounds(max(z/1500, max(values)-ERR), z)[1]
        u = c.bounds(min(values)+ERR, z)[0]
        v = c.bounds(max(values)+ERR, z)[1]
        for seq, val in zip(bins[k], (a,b,u,v)):
            seq.append(Q(val))
    la, lb, ua, ub = zip(*[[median(x) for x in seq] for seq in bins.values()])
    return max(0, max(la)-min(ub)), max(0, max(lb)-min(ua))


def scalar(rows, pt, target):
    ranges = defaultdict(list)
    for row in rows:
        z, k = float(row[3]), row[4]
        q = float(c.travel(row, pt))
        assert q > max(0, z/1500-.02)
        low = max(z, q*1500-30.)
        high = q*1500+30.
        assert high > low
        ranges[k].append((math.sqrt((low-z)*(low+z)), math.sqrt((high-z)*(high+z))))
    # Pick a feasible median in every group using a common interpolation
    # parameter for all distances in that group. Keep away from zero travel.
    ends = [(median(a),median(b)) for a,b in (zip(*pairs) for pairs in ranges.values())]
    left, right = min(u for _,u in ends), max(l for l,_ in ends)
    expected = max(0.,right-left)
    picked = []
    for pairs, (l,u) in zip(ranges.values(), ends):
        goal = min(u, max(l, (left+right)/2))
        lo, hi = 1e-11, 1.-1e-11
        for _ in range(48):
            t = (lo+hi)/2
            med = median(a+t*(b-a) for a,b in pairs)
            if med < goal:
                lo = t
            else:
                hi = t
        picked.append(med)
    actual = max(picked)-min(picked)
    assert abs(actual-expected) < 1e-5 and 1000*actual < target
    return actual


def examine(rows, root, target):
    stack = [(root,0)]
    tau = max(abs(x[1]) for x in rows)
    for _ in range(10000):
        if not stack:
            return "covered", None
        poly, level = stack.pop()
        if enclosure(rows, poly)[0] >= target:
            continue
        mid = n.center(poly)
        # Move corners slightly towards the strictly feasible centroid.
        for pt in [mid, *[tuple((999*a+b)/1000 for a,b in zip(x,mid)) for x in poly]]:
            if all(c.travel(row, pt) > c.limit(row) for row in rows):
                if enclosure(rows, [pt])[1] < target-1:
                    return "witness", scalar(rows, pt, target)
        if level >= 30:
            return "unresolved", None
        parts = c.bisect_region(poly,tau)
        if not parts:
            return "unresolved", None
        stack.extend((part,level+1) for part in parts)
    return "unresolved", None


def tests():
    c.checks()
    point = (Q(0),Q(0))
    for times, expected in [([1,2],1440000), ([1,Q(101,100)],0)]:
        rows = [(Q(q), Q(0), 1, Q(0), i) for i,q in enumerate(times)]
        assert enclosure(rows,[point]) == (expected,expected)
        assert abs(scalar(rows,point,expected+1)*1000-expected) < .01


def check(data, use, either, goals):
    rows = c.inputs(data,use)
    if either:
        cells = list(n.feasible(rows))
    else:
        region = c.admissible(rows)
        cells = [(0, rows, region)]
    assert cells
    out = {}
    for goal in goals:
        status, span = "covered", None
        for _, signed, poly in cells:
            assert poly and all(c.travel(row, n.center(poly)) > c.limit(row) for row in signed)
            result, value = examine(signed, poly, goal*1000)
            if result == "witness":
                status, span = result, value
                break
            if result == "unresolved":
                status = result
        out[goal] = status, span
        if status == "covered":
            for smaller in goals:
                if smaller < goal:
                    out[smaller] = "covered", None
            break
    return out


def run(data, hours, either):
    b = data[-1]
    cache = {}
    for title, masks, goals in [("Full", [b>=0], [2000,1900]),
                                ("Block", [b!=k for k in sorted(set(b))], [1400,1000]),
                                ("Hour", hours, [1400,1000])]:
        results = []
        for active in masks:
            key = (active.tobytes(), goals[0])
            if key not in cache:
                cache[key] = check(data, active, either, goals)
            results.append(cache[key])
        for target in goals:
            counts = Counter(x[target][0] for x in results)
            adverse = [x[target][1] for x in results if x[target][1] is not None]
            print(len(b),title,target,"m",dict(sorted(counts.items())),
                  f"smallest witness {min(adverse):.3f} m" if adverse else "")


def main(src, path):
    tests()
    clicks = c.r.extract(src, path)
    run(clicks, n.exact_masks(clicks[0], clicks[-1]), False)
    unfiltered, hours = blind.extract(src, path)
    run(unfiltered, hours, True)


if __name__ == "__main__":
    main(*sys.argv[1:])
