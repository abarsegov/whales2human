"""Exact removal masks and minimum sign changes for three conditional range claims."""
import importlib.util
import math
from fractions import Fraction as Q
from pathlib import Path
from statistics import median
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("bounds", Path(__file__).with_name("range_certificate.py"))
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def exact_masks(t, ids):
    a = [Q(float(v)) for v in t]
    assert list(np.cumsum([0]+[int(v-u > 600) for u,v in zip(a,a[1:])])) == list(ids)
    e = sorted(set(a) | {u-3600 for u in a})
    probes = e + [(u+v)/2 for u,v in zip(e,e[1:])]
    def sets(starts):
        return {tuple(not (s <= u < s+3600) for u in a) for s in starts} - {(True,)*len(a)}
    exact = sets(probes)
    at, old = c.r.window_masks(t)
    assert sets(a) == set(map(tuple, at))
    assert exact == set(map(tuple, old)) and len(exact) == 84
    print("Exact boundaries match the original 30 blocks, 45 median starts and 84 hour sets")
    return [np.array(key) for key in sorted(exact)]


def center(poly):
    return tuple(sum(v)/len(poly) for v in zip(*poly))


def reverse(row):
    d, tau, side, depth, group = row
    return d, tau, -side, depth, group


def feasible(rows):
    """Branch on both arrival orders. A larger depth floor prunes the tree earlier."""
    rows = sorted(rows, key=lambda row:-row[3])
    def visit(i, poly, chosen, cost):
        if i == len(rows):
            # Any strictly feasible point implies strict feasibility at the
            # mean of the vertices for this finite family of linear constraints.
            pt = center(poly)
            if all(c.travel(row, pt) > c.limit(row) for row in chosen):
                yield cost, chosen, poly
            return
        for flip, row in enumerate((rows[i], reverse(rows[i]))):
            floor = c.limit(row)
            q = c.cut(poly, lambda pt:c.travel(row, pt)-floor)
            if q:
                yield from visit(i+1, q, chosen+[row], cost+flip)
    yield from visit(0, c.RECT, [], 0)


def verify(original, pt, cost, goal):
    """Recompute from unsigned lags without the assigned alternate labels."""
    offset, slope = pt
    assert abs(offset) <= 1 and abs(slope) <= 50
    groups, flips = {}, 0
    for d, tau, label, z, group in original:
        delta = d - offset - tau*slope
        assert abs(delta) > max(Q(0), z/1500-Q(1,50))
        flips += (delta*label < 0)
        meters = abs(float(delta))*1500
        groups.setdefault(group, []).append(math.sqrt(max(0., meters**2-float(z)**2)))
    vals = [median(g) for g in groups.values()]
    assert flips == cost
    span = max(vals)-min(vals)
    assert 1000*span < goal
    return span


def decide(rows, root, goal):
    """Conservative interval bound or an explicit, strictly feasible violation."""
    tau = max(abs(x[1]) for x in rows)
    stack = [(root,0)]
    for _ in range(10000):
        if not stack:
            return "covered", None
        poly, depth = stack.pop()
        if c.bracket(rows, poly)[0] >= goal:
            continue
        for pt in [center(poly), *poly]:
            if all(c.travel(row, pt) > c.limit(row) for row in rows):
                if c.bracket(rows, [pt])[1] < goal:
                    return "witness", pt
        if depth == 30:
            return "unresolved", None
        sub = c.bisect_region(poly, tau)
        if not sub:
            return "unresolved", None
        stack.extend((piece,depth+1) for piece in sub)
    return "unresolved", None


def run(data, title, masks, goal, cache):
    by_cost = {}
    for active in masks:
        key = active.tobytes()
        if key not in cache:
            original = c.inputs(data, active)
            cache[key] = original, list(feasible(original))
        original, cells = cache[key]
        assert sum(cost == 0 for cost, _, _ in cells) == 1
        for cost, rows, poly in cells:
            by_cost.setdefault(cost, []).append((original,rows,poly))
    print(title, len(masks), "panels, feasible sign polygons", sum(map(len,by_cost.values())))
    unknown = None
    evaluated = 0
    for cost, cases in sorted(by_cost.items()):
        for original,rows,poly in cases:
            status, pt = decide(rows, poly, goal)
            evaluated += 1
            assert cost or status == "covered"
            if status == "unresolved":
                if unknown is None:
                    unknown = cost
            if status == "witness":
                span = verify(original, pt, cost, goal)
                lo = cost if unknown is None else unknown
                print(f"  minimum changes {lo}..{cost}, witness span {span:.3f} m,",
                      f"retained {len(rows)}, polygons checked {evaluated}")
                return
    if unknown is None:
        print("  target guaranteed across all feasible signs")
    else:
        print("  unresolved from change count", unknown)


def main(src, path):
    c.checks()
    data = c.r.extract(src, path)
    b = data[-1]
    hours = exact_masks(data[0], b)
    cache = {}
    run(data, "Full", [b>=0], 2000000, cache)
    run(data, "Block", [b!=k for k in sorted(set(b))], 1400000, cache)
    run(data, "Hour", hours, 1400000, cache)


if __name__ == "__main__":
    main(*sys.argv[1:])
