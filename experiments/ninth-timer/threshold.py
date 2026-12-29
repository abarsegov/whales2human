"""Exact canonical-grid verification of a resettable timer with a hard deadline."""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from math import lcm


def ring(marks, d, h):
    """Return the alarm time; an alarm wins ties with arriving marks."""
    d, h = Fraction(d), Fraction(h)
    alarm = min(d, h)
    for mark in marks[1:]:
        if mark >= alarm:
            break
        alarm = min(mark + d, h)
    return alarm


def _grid(boundaries):
    boundaries = sorted({max(Fraction(0), min(Fraction(8), x))
                         for x in boundaries} | {Fraction(0), Fraction(8)})
    return sorted(set(boundaries) | {
        (a + b) / 2 for a, b in zip(boundaries, boundaries[1:])})


def _grids(cases):
    hs, ds = [], []
    for marks, target in cases:
        hs.extend((target, target - 2))
        ds.extend(b - a for a, b in zip(marks, marks[1:]))
        for mark in marks:
            ds.extend((target - mark, target - 2 - mark))
    return _grid(ds), _grid(hs)


def _survival(marks, t):
    """For t > 0, ring >= t iff h >= t and d meets (bound, strict).

    Every mark strictly before t must precede its timer strictly. The final
    timer may equal t. A mark exactly at t therefore is not a restart.
    """
    previous = marks[0]
    bound, strict = Fraction(0), False
    for mark in marks[1:]:
        if mark >= t:
            break
        gap = mark - previous
        if gap >= bound:
            bound, strict = gap, True
        previous = mark
    residual = t - previous
    if residual > bound:
        bound, strict = residual, False
    return bound, strict


def verify_grid(cases, dates):
    """Return best date-balanced score, best count, chosen d/h and its count.

    Empty input is rejected. Inputs follow the contract in the task: marks
    are sorted unique exact fractions, start at zero, and lie in [0, 8].
    Dates are grouping labels. The equal-date optimum uses smallest h then
    largest d on the specified boundary-and-midpoint grid.
    """
    cases, dates = list(cases), list(dates)
    if not cases or len(cases) != len(dates):
        raise ValueError("Need nonempty cases and equally many date labels")
    for marks, target in cases:
        if (not marks or marks[0] != 0 or marks[-1] > 8
                or any(a >= b for a, b in zip(marks, marks[1:]))
                or not 0 <= target <= 10):
            raise ValueError("Invalid marks or target")
    ds, hs = _grids(cases)
    sizes = Counter(dates)
    denominator = lcm(*sizes.values())
    # Each event adds a suffix in h when its d-survival condition turns on.
    # The difference of survival at target-2 and target is exactly a hit.
    events = defaultdict(list)
    for (marks, target), date in zip(cases, dates):
        weight = denominator // sizes[date]
        for t, sign in ((target - 2, 1), (target, -1)):
            if t <= 0:
                di, hi = 0, 0
            elif t > 8:
                continue
            else:
                threshold, strict = _survival(marks, t)
                di = (bisect_right if strict else bisect_left)(ds, threshold)
                hi = bisect_left(hs, t)
            if di < len(ds) and hi < len(hs):
                events[di].append((hi, sign * weight, sign))
    weighted_diff = [0] * len(hs)
    count_diff = [0] * len(hs)
    best_score, best_count = -1, -1
    chosen_d = chosen_h = None
    chosen_count = 0
    for di, d in enumerate(ds):
        for hi, weight, count in events.get(di, ()):
            weighted_diff[hi] += weight
            count_diff[hi] += count
        score = count = 0
        for hi, h in enumerate(hs):
            score += weighted_diff[hi]
            count += count_diff[hi]
            best_count = max(best_count, count)
            if (score > best_score or
                    (score == best_score and
                     (h < chosen_h or (h == chosen_h and d > chosen_d)))):
                best_score = score
                chosen_d, chosen_h, chosen_count = d, h, count
    return (Fraction(best_score, denominator * len(sizes)), best_count,
            chosen_d, chosen_h, chosen_count)


def _brute(cases, dates):
    ds, hs = _grids(cases)
    sizes = Counter(dates)
    best = None
    best_count = -1
    for d in ds:
        for h in hs:
            hits = [ring(marks, d, h) < target <= ring(marks, d, h) + 2
                    for marks, target in cases]
            count = sum(hits)
            score = sum((Fraction(int(hit), sizes[date])
                         for hit, date in zip(hits, dates)), Fraction(0)) / len(sizes)
            key = (score, -h, d)
            if best is None or key > best[0]:
                best = key, d, h, count
            best_count = max(best_count, count)
    return best[0][0], best_count, best[1], best[2], best[3]


if __name__ == "__main__":
    from itertools import combinations, product

    F = Fraction
    assert ring((F(0), F(2), F(4)), F(2), F(8)) == 2
    assert ring((F(0), F(2), F(4)), F(3), F(8)) == 7
    assert ring((F(0), F(2)), F(0), F(8)) == 0
    assert ring((F(0),), F(8), F(0)) == 0
    examples = [
        ([((F(0),), F(0))], ["a"]),
        ([((F(0),), F(2)), ((F(0),), F(10))], ["a", "b"]),
        ([((F(0), F(2), F(4)), F(4)),
          ((F(0), F(1), F(3)), F(5)),
          ((F(0), F(1, 2), F(8)), F(3, 2))], ["a", "a", "b"]),
        ([((F(0), F(1)), F(2)), ((F(0), F(1)), F(4)),
          ((F(0), F(2)), F(8)), ((F(0), F(8)), F(10))],
         ["a", "a", "a", "b"]),
    ]
    for cases, dates in examples:
        assert verify_grid(cases, dates) == _brute(cases, dates)
    # Exhaustively exercise strict/non-strict survival at marks and endpoints.
    for length in range(4):
        for tail in combinations((F(1), F(2), F(3)), length):
            marks = (F(0),) + tail
            for t, d, h in product((F(i, 2) for i in range(1, 9)), repeat=3):
                threshold, strict = _survival(marks, t)
                survives = h >= t and (d > threshold if strict else d >= threshold)
                assert survives == (ring(marks, d, h) >= t)
    # Deterministic varied cases, including repeated date labels and ties.
    import random
    rng = random.Random(1848)
    for _ in range(30):
        cases = []
        for _ in range(rng.randrange(1, 6)):
            marks = (F(0),) + tuple(sorted(F(x, 2) for x in
                                    rng.sample(range(1, 17), rng.randrange(5))))
            cases.append((marks, F(rng.randrange(21), 2)))
        dates = [rng.choice(("a", "b", "c")) for _ in cases]
        assert verify_grid(cases, dates) == _brute(cases, dates)
    print("fl48-clock: exact threshold/grid and brute-force audits passed")
