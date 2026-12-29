"""Exact translation sweep for intervals on an integer tick line."""

from collections import Counter
from fractions import Fraction


def _merged(clips):
    items = sorted((int(a), int(b)) for a, b in clips)
    if any(a >= b for a, b in items):
        raise ValueError("clips must have positive duration")
    out = []
    for a, b in items:
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def _windows(windows):
    out = sorted((int(a), int(b)) for a, b in windows)
    if any(a >= b for a, b in out):
        raise ValueError("windows must have positive duration")
    return out


def _overlap(windows, clips, t):
    total = Fraction(0)
    for a, b in windows:
        for s, e in clips:
            lo = max(Fraction(a), Fraction(s) + t)
            hi = min(Fraction(b), Fraction(e) + t)
            if hi > lo:
                total += hi - lo
    return total


def _covered(windows, clips, t):
    n = 0
    for a, b in windows:
        if any(Fraction(s) + t <= a and b <= Fraction(e) + t
               for s, e in clips):
            n += 1
    return n


def _allowed(lo, hi, bound):
    if bound is None:
        return lo, hi
    return max(lo, Fraction(-bound)), min(hi, Fraction(bound))


def sweep(windows, clips, bound):
    """Return independent maxima for one common translation of ``clips``.

    Durations and endpoints are exact.  ``bound=None`` permits every real
    translation; otherwise the common translation is in [-bound, bound].
    """
    windows = _windows(windows)
    clips = _merged(clips)
    if bound is not None and (not isinstance(bound, int) or bound < 0):
        raise ValueError("bound must be a non-negative integer or None")
    if not windows or not clips:
        return (0, 0)

    # Integrate the slope of each trapezoidal overlap, not its value at
    # every knot. Begin before the earliest nonzero contribution.
    slope_changes = Counter()
    for a, b in windows:
        for s, e in clips:
            slope_changes[a-e] += 1
            slope_changes[a-s] -= 1
            slope_changes[b-e] -= 1
            slope_changes[b-s] += 1
    lo, hi = ((min(slope_changes), max(slope_changes)) if bound is None
              else (-bound, bound))
    max_total = duration = slope = 0
    previous = min(lo, min(slope_changes))
    for x in sorted(set(slope_changes) | {lo, hi}):
        duration += (x-previous)*slope
        if lo <= x <= hi:
            max_total = max(max_total, duration)
        slope += slope_changes[x]
        previous = x
    assert duration == slope == 0

    # A complete-coverage interval is inclusive: [b-e, a-s].  Count all such
    # intervals by a second endpoint sweep, so a one-point solution is kept.
    cover_events = {}
    for a, b in windows:
        for s, e in clips:
            left, right = _allowed(Fraction(b - e), Fraction(a - s), bound)
            if left <= right:
                cover_events.setdefault(left, [0, 0])[0] += 1
                cover_events.setdefault(right, [0, 0])[1] += 1
    max_count = 0
    active = 0
    for x in sorted(set(cover_events) | {lo, hi}):
        # starts are inclusive and ends remain active at this coordinate
        starts, ends = cover_events.get(x, (0, 0))
        active += starts
        max_count = max(max_count, active)
        active -= ends
    return (max_total, max_count)


def _brute_candidates(windows, clips, bound):
    clips = _merged(clips)
    pts = set()
    for a, b in windows:
        for s, e in clips:
            pts.update((Fraction(a - e), Fraction(a - s),
                        Fraction(b - e), Fraction(b - s)))
    if bound is not None:
        pts.update((Fraction(-bound), Fraction(bound)))
        pts = {x for x in pts if -bound <= x <= bound}
    else:
        pts = {x for x in pts if min(pts) <= x <= max(pts)}
    return pts


def self_test():
    assert sweep([], [(0, 1)], 2) == (0, 0)
    assert sweep([(0, 2)], [], 2) == (0, 0)
    assert sweep([(0, 2), (5, 7)], [(0, 3), (3, 5)], 5) == (2, 1)
    # Two components touch and must merge; both endpoint ties count.
    assert sweep([(0, 4)], [(0, 2), (2, 4)], 0) == (4, 1)
    # Compare every small integer-bounded example with exhaustive event points.
    cases = [
        ([(0, 2), (4, 5)], [(-1, 1), (2, 4)], 2),
        ([(0, 3)], [(-2, 0), (1, 2)], 3),
        ([(1, 2), (4, 6)], [(0, 1), (3, 5)], 4),
    ]
    for ws, cs, bd in cases:
        got = sweep(ws, cs, bd)
        pts = _brute_candidates(ws, cs, bd)
        want = (max(_overlap(ws, _merged(cs), x) for x in pts),
                max(_covered(ws, _merged(cs), x) for x in pts))
        assert got == want, (ws, cs, got, want)
    assert sweep([(0,5),(10,15)],[(2,5),(4,7),(12,17)],None) == (10,2)
    for x in range(-5, 6):
        for z in range(-5, 6):
            ws = [(0,3),(5,8)]
            cs = _merged([(x,x+2),(z,z+4)])
            brute = (max(_overlap(ws,cs,t) for t in range(-3,4)),
                     max(_covered(ws,cs,t) for t in range(-3,4)))
            assert sweep(ws,cs,3) == brute
    print("Synthetic overlaps, equality and 121 small examples passed")


if __name__ == "__main__":
    self_test()
