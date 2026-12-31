"""Small, independent same-clock coda interval verifier."""

from bisect import bisect_left, bisect_right
from itertools import combinations
from random import Random


def _merge(xs):
    if not xs:
        return []
    xs = sorted(xs)
    out = [xs[0]]
    for lo, hi in xs[1:]:
        a, b = out[-1]
        if lo <= b:
            out[-1] = (a, max(b, hi))
        else:
            out.append((lo, hi))
    return out


def intervals(clicks, marks, e):
    """Return the real union of shifts supporting an ordered 3-match."""
    c = tuple(clicks)
    m = tuple(marks)
    if len(c) < 3 or len(m) < 3 or e <= 0:
        return []
    if any(c[i] >= c[i + 1] for i in range(len(c) - 1)):
        raise ValueError("clicks must be strictly sorted")
    if any(m[i] >= m[i + 1] for i in range(len(m) - 1)):
        raise ValueError("marks must be sorted")

    # A coda triple has only 15 choose 3 possibilities.  For each left mark,
    # enumerate only local mark triples, then intersect the three shift bands.
    triples = [(c[a], c[b], c[d]) for a, b, d in combinations(range(len(c)), 3)]
    # Enumerate the two outer marks first. Only a compatible span can
    # enclose a valid middle mark. Intersect their shift bands.
    found = []
    for a, b, d in triples:
        for i, x in enumerate(m):
            lower = bisect_left(m, x+d-a-2*e, i+2)
            upper = bisect_right(m, x+d-a+2*e, lower)
            for k in range(lower, upper):
                z = m[k]
                lo = max(x-a, z-d)-e
                hi = min(x-a, z-d)+e
                for j in range(i+1, k):
                    u, v = max(lo, m[j]-b-e), min(hi, m[j]-b+e)
                    if u <= v:
                        found.append((u, v))
    return _merge(found)


def peak(groups):
    """Maximum rows covered at one real offset, checked at interval endpoints."""
    rows = []
    points = set()
    for group in groups:
        merged = _merge(group)
        if merged:
            rows.append(merged)
            for lo, hi in merged:
                points.add(lo)
                points.add(hi)
    starts_by_row = [[a for a, _ in row] for row in rows]
    best = 0
    # Endpoint candidates suffice for closed intervals.  bisect is used to
    # locate the containing interval in each row, independently of a sweep.
    for x in sorted(points):
        n = 0
        for row, starts in zip(rows, starts_by_row):
            q = bisect_right(starts, x) - 1
            if q >= 0 and row[q][1] >= x:
                n += 1
        best = max(best, n)
    return best


def _brute(clicks, marks, e):
    out = []
    for a, b, d in combinations(clicks, 3):
        for x, y, z in combinations(marks, 3):
            lo = max(x - a - e, y - b - e, z - d - e)
            hi = min(x - a + e, y - b + e, z - d + e)
            if lo <= hi:
                out.append((lo, hi))
    return _merge(out)


def _self_test():
    cases = [
        ((10, 20, 31), (100, 110, 121), 1),
        ((0, 4, 9, 20), (30, 34, 39, 50), 1),
        ((0, 5, 10), (100, 104, 110, 115), 2),
    ]
    for c, m, e in cases:
        assert intervals(c, m, e) == _brute(c, m, e)
    r = Random(7)
    for _ in range(40):
        c = sorted(r.sample(range(30), 5))
        m = sorted(r.sample(range(45), 8))
        e = r.randrange(1, 4)
        assert intervals(c, m, e) == _brute(c, m, e)
    assert peak([[(0, 2)], [(2, 4)], [(5, 6)]]) == 2
    assert peak([[(0, 10)], [(2, 3), (8, 9)]]) == 2
    return "fl252_verify: synthetic boundary, tie, planted, brute-force, and peak tests passed"


if __name__ == "__main__":
    print(_self_test())
