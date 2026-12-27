"""RPH-01. Exact relative translations on a millisecond grid without wrapping."""
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import product
from math import gcd
import sys
from typing import NamedTuple

from occupied_voice import Block, intervals
from role_mixture import GROUPS, multiply, sw


class Cell(NamedTuple):
    start: int
    end: int   # exclusive
    switches: int


def encode(b):
    # Keep decimal residues. Only the increment of the displacement is 1 ms.
    places = max([3]+[-x.as_tuple().exponent for x in b.time+b.length])
    scale = 10**places
    xs = [[], []]
    for t, d, bit in zip(b.time, b.length, b.bits):
        assert int(t*scale) == t*scale and int(d*scale) == d*scale
        xs[bit].append((int(t*scale), int(d*scale)))
    return xs[1], xs[0], scale//1000


def add(seq, i, j, s):
    if seq and seq[-1].end == i and seq[-1].switches == s:
        seq[-1] = Cell(seq[-1].start, j, s)
    else:
        seq.append(Cell(i, j, s))


def partition(b):
    # Label 1 is fixed. Translate the entire outside stream (label 0).
    a, z, step = encode(b)
    result = {name: [] for name in "CSME"}
    if not a or not z:
        return {name: [Cell(0, 1, 0)] for name in result}
    gap = 10000*step
    binwidth = 2000*step
    original = max(a[-1][0], z[-1][0])-min(a[0][0], z[0][0])
    low = original//binwidth*binwidth
    high = low+binwidth
    # Include both extremal equalities. The first and last series may be 10 s apart.
    lo = -((z[-1][0]-a[0][0]+gap)//step)
    hi = (a[-1][0]-z[0][0]+gap)//step+1
    assert lo <= 0 < hi
    cuts = {lo, hi}

    def cut(t):
        j = t//step
        for v in (j, j+1):
            if lo < v < hi:
                cuts.add(v)

    for width in (low, high):
        cut(a[-1][0]-z[0][0]-width)
        cut(a[0][0]-z[-1][0]+width)
    opens, closes = [], []
    for x, d in a:
        for y, e in z:
            delta = x-y
            # Order, tied starts, reset rule, cross-overlap boundaries.
            for change in (delta, delta-gap, delta+gap, delta-e, delta+d):
                cut(change)
            opens.append(delta-e)
            closes.append(delta+d)
    opens.sort()
    closes.sort()

    def overlap(u):
        return bisect_left(opens, u)-bisect_right(closes, u)

    target = overlap(0)
    cuts = sorted(cuts)
    first = b.bits[0]
    last = b.bits[-1]
    for start, end in zip(cuts, cuts[1:]):
        u = start*step
        starts = sorted([(x, 1) for x, d in a]+[(y+u, 0) for y, e in z])
        if any(t2 <= t or t2-t > gap for (t, _), (t2, _) in zip(starts, starts[1:])):
            continue
        switches = sw([bit for t, bit in starts])
        add(result["C"], start, end, switches)
        if low <= starts[-1][0]-starts[0][0] < high:
            add(result["S"], start, end, switches)
            if overlap(u) == target:
                add(result["M"], start, end, switches)
                if starts[0][1] == first and starts[-1][1] == last:
                    add(result["E"], start, end, switches)
    for cells in result.values():
        assert [s for i, j, s in cells if i <= 0 < j] == [sw(b.bits)]
    return result


def hist(cells):
    bins = [0]*(1+max(c.switches for c in cells))
    for i, j, s in cells:
        assert j > i
        bins[s] += j-i
    return bins


def moment(h):
    return sum(j*w for j, w in enumerate(h))


def joint(laws):
    poly = [1]
    for h in sorted(laws, key=len):
        den = gcd(*h)
        poly = multiply(poly, [v//den for v in h])
    assert F(moment(poly), sum(poly)) == sum(F(moment(h), sum(h)) for h in laws)
    return poly


def upper(poly, observed):
    return F(sum(poly[observed:]), sum(poly))


def decimal(x):
    with localcontext() as ctx:
        ctx.prec = 10
        return str(D(x.numerator)/D(x.denominator))


class Score(NamedTuple):
    residual: F
    tail: F
    groups: tuple
    variable: int
    dates: int
    edges: int


def score(blocks, partitions, rule, title, date_law=None):
    assert len(blocks) == len(partitions)
    laws = [hist(p[rule]) for p in partitions]
    mixed = [len(set(b.bits)) == 2 for b in blocks]
    varying = [sum(v > 0 for v in h) > 1 for h in laws]
    days = {b.tag for v, b in zip(varying, blocks) if v}
    sizes = sorted(sum(h) for h, m in zip(laws, mixed) if m)
    observed = sum(sw(b.bits) for b in blocks)
    edges = sum(len(b.bits)-1 for b in blocks)
    diffs = [sw(b.bits)-F(moment(h), sum(h)) for b, h in zip(blocks, laws)]
    groups = tuple(sum(d for b, d in zip(blocks, diffs) if b.tag in tags) for tags in GROUPS.values())
    poly = joint(laws if date_law is None else date_law)
    assert poly[observed] > 0 or date_law is not None
    mu = F(moment(poly), sum(poly))
    excess = observed-mu
    assert excess == sum(diffs)
    p = upper(poly, observed)
    print(title, "blocks mixed variable dates edges", len(blocks), sum(mixed), sum(varying), len(days), edges)
    print("mixed offsets min median_lower max sum", sizes[0], sizes[(len(sizes)-1)//2], sizes[-1], sum(sizes))
    print("S E excess per100 inclusive_upper", observed, "%.6f %.6f %.6f" % (mu, excess, 100*excess/edges), decimal(p))
    print("excess A UF S J", *("%.6f" % g for g in groups))
    return Score(excess, p, groups, sum(varying), len(days), edges)


def brute(b):
    """Direct grid comparison on short cases, including ties and exact boundaries."""
    a, z, step = encode(b)
    assert a and z
    result = {name: [] for name in "CSME"}
    cross = lambda u: sum(x < y+u+e and y+u < x+d for x, d in a for y, e in z)
    goal = cross(0)
    bucket = (max(b.time)-min(b.time))//2
    for k in range(-35000, 35001):
        row = sorted([(x, 1) for x, _ in a]+[(y+k*step, 0) for y, _ in z])
        if not all(0 < y[0]-x[0] <= 10000*step for x, y in zip(row, row[1:])):
            continue
        s = sw(tuple(bit for t, bit in row))
        add(result["C"], k, k+1, s)
        if (row[-1][0]-row[0][0])//(2000*step) == bucket:
            add(result["S"], k, k+1, s)
            if cross(k*step) == goal:
                add(result["M"], k, k+1, s)
                if (row[0][1], row[-1][1]) == (b.bits[0], b.bits[-1]):
                    add(result["E"], k, k+1, s)
    return result


def small():
    for times, durations, bits in [
        (("0", "10"), ("10", "1"), "10"),
        (("0", ".0012", "1", "2"), (".0008", "1.1", "1.0", ".72"), "0110"),
        (("0", "1", "3", "10", "20"), ("3", "2", ".001", "5.5", "1"), "10010"),
        (("0", ".1", ".2", ".3", ".4"), (".1", ".2", ".3", ".1", ".1"), "01010"),
        (("0", "5", "10", "11.0001", "20.5"), ("6", "5", ".7", "2", "1"), "01101")]:
        b = Block("toy", tuple(map(D, times)), tuple(map(D, durations)), tuple(map(int, bits)))
        assert partition(b) == brute(b)
    print("five exhaustive grid checks, four nested rules each")


def report(path):
    from rph_check import reference
    small()
    blocks, _ = intervals(path)
    parts = [partition(b) for b in blocks]
    ref = reference(blocks)
    assert [(sum(hist(p["M"])), moment(hist(p["M"]))) for p in parts] == ref
    print("independent M weights and switch sums agree on", len(blocks), "blocks")
    for rule in "CSM":
        s = score(blocks, parts, rule, rule)
    print("M passes size tail groups support", 100*s.residual >= s.edges, s.tail <= F(1, 40),
          min(s.groups) > 0, s.variable >= 20 and s.dates >= 6)


if __name__ == "__main__":
    report(sys.argv[1])
