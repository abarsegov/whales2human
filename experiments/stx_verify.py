from collections import defaultdict
from fractions import Fraction
import random


def _sweep(intervals):
    events = defaultdict(lambda: [0, 0])
    count = 0
    for a, b in intervals:
        if a >= b or b < 0 or a >= 50:
            continue
        if a < 0 <= b:
            count += 1
        if 0 <= a < 50:
            events[a][0] += 1
        if 0 <= b < 50:
            events[b][1] += 1
    best = count
    for x in sorted(events):
        starts, ends = events[x]
        # The count at x includes intervals ending there, but not those starting.
        best = min(best, count)
        count += starts - ends
        # This count holds on the open interval immediately to the right.
        best = min(best, count)
    return best


def minima(rows, fraction):
    if not 0 < fraction < 1:
        raise ValueError('fraction must be strictly between 0 and 1')
    groups = defaultdict(list)
    intervals = []
    for group, d, D in rows:
        a = (D + 2 - fraction * (d - 2)) / (1 - fraction)
        b = D - 2
        intervals.append((a, b))
        groups[group].append((a, b))
    return _sweep(intervals), sum(_sweep(v) for v in groups.values())


def _direct(rows, f):
    points = {Fraction(0), Fraction(50)}
    for _, d, D in rows:
        a = (D + 2 - f * (d - 2)) / (1 - f)
        b = D - 2
        points.update(x for x in (a, b) if 0 <= x <= 50)
    ordered = sorted(points)
    points.update((x + y) / 2 for x, y in zip(ordered, ordered[1:]))
    def count(subset, t):
        return sum(t <= D - 2 and D + 2 < t + f * (d - 2 - t)
                   for _, d, D in subset)
    overall = min(count(rows, t) for t in points)
    grouped = defaultdict(list)
    for row in rows:
        grouped[row[0]].append(row)
    return overall, sum(min(count(rs, t) for t in points) for rs in grouped.values())


def _selftest():
    rng = random.Random(614)
    for f in (Fraction(1, 2), Fraction(3, 10)):
        cases = [[], [(0, Fraction(10), Fraction(2))],
                 [(0, Fraction(30), Fraction(10)), (1, Fraction(30), Fraction(10)),
                  (0, Fraction(54), Fraction(52)), (1, Fraction(6), Fraction(2))]]
        for _ in range(100):
            cases.append([(rng.randrange(3), Fraction(rng.randrange(-10, 101)),
                           Fraction(rng.randrange(-10, 71)))
                          for _ in range(rng.randrange(12))])
        for rows in cases:
            assert minima(rows, f) == _direct(rows, f), (f, rows)
    print('stx_verify: synthetic exact sweep checks passed')


if __name__ == '__main__':
    _selftest()
