"""Exact fixed-window feasibility oracle for one stream."""
from fractions import Fraction


def oracle(calls, width, same, distinct, limits=None):
    """Return closed, merged intervals of feasible window starts."""
    if not isinstance(width, Fraction) or width <= 0:
        raise ValueError('width must be a positive Fraction')
    if limits is not None:
        lower, upper = limits
        if not isinstance(lower, Fraction) or not isinstance(upper, Fraction) or lower > upper:
            raise ValueError('invalid limits')
    events = {}
    for uid, start, end in calls:
        if not isinstance(uid, int) or not isinstance(start, Fraction) or not isinstance(end, Fraction) or end < start:
            raise ValueError('invalid call')
        lo, hi = end - width, start
        if limits is not None:
            lo, hi = max(lo, lower), min(hi, upper)
        if lo <= hi:
            events.setdefault(lo, [[], []])[0].append(uid)
            events.setdefault(hi, [[], []])[1].append(uid)

    def qualifies(active):
        ids = sorted(active)
        edges = [(a, b) for n, a in enumerate(ids) for b in ids[n + 1:] if same(a, b)]
        for n, (a, b) in enumerate(edges):
            for c, d in edges[n + 1:]:
                if len({a, b, c, d}) == 4 and all(distinct(x, y) for x in (a, b) for y in (c, d)):
                    return True
        return False

    active = {}
    result = []

    def add(lo, hi):
        if result and lo <= result[-1][1]:
            result[-1] = (result[-1][0], max(result[-1][1], hi))
        else:
            result.append((lo, hi))

    points = sorted(events)
    for index, point in enumerate(points):
        starts, ends = events[point]
        for uid in starts:
            active[uid] = active.get(uid, 0) + 1
        if qualifies(active):
            add(point, point)
        for uid in ends:
            active[uid] -= 1
            if not active[uid]:
                del active[uid]
        if index + 1 < len(points) and qualifies(active):
            add(point, points[index + 1])
    return result


if __name__ == '__main__':
    from itertools import combinations, product
    F = Fraction
    same = lambda a, b: a // 2 == b // 2
    distinct = lambda a, b: a // 2 != b // 2

    def brute(calls, width, limits=None):
        intervals = []
        for quartet in combinations(calls, 4):
            ids = [call[0] for call in quartet]
            if len(set(ids)) != 4:
                continue
            if not any(same(ids[a], ids[b]) and same(ids[c], ids[d]) and
                       all(distinct(ids[x], ids[y]) for x in (a, b) for y in (c, d))
                       for a, b, c, d in ((0, 1, 2, 3), (0, 2, 1, 3), (0, 3, 1, 2))):
                continue
            lo = max(call[2] - width for call in quartet)
            hi = min(call[1] for call in quartet)
            if limits is not None:
                lo, hi = max(lo, limits[0]), min(hi, limits[1])
            if lo <= hi:
                intervals.append((lo, hi))
        merged = []
        for lo, hi in sorted(intervals):
            if merged and lo <= merged[-1][1]:
                merged[-1] = (merged[-1][0], max(hi, merged[-1][1]))
            else:
                merged.append((lo, hi))
        return merged

    for starts in product(range(3), repeat=4):
        calls = [(i, F(s), F(s + 1)) for i, s in enumerate(starts)]
        for width in (F(1), F(2), F(3)):
            for limits in (None, (F(0), F(0)), (F(-1), F(1))):
                assert oracle(calls, width, same, distinct, limits) == brute(calls, width, limits)
    calls = [(i, F(0), F(1)) for i in (0, 0, 2, 3)]
    assert oracle(calls, F(2), same, distinct) == []
    calls = [(i, F(s), F(s + 1)) for i, s in enumerate((0, 0, 1, 1))]
    assert oracle(calls, F(2), same, distinct) == [(F(0), F(0))]
    print('phase oracle: exhaustive synthetic checks passed')
