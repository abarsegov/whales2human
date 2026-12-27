"""Independent exact checker for a common latency (all quantities are exact)."""
from fractions import Fraction as F


def verify(pairs, e, T, b):
    pairs = [(F(d), F(D)) for d, D in pairs]
    e, T, b = F(e), F(T), F(b)
    if not pairs or e < 0 or T < 0 or not 0 <= b <= 1:
        raise ValueError("expected a nonempty group, e,T >= 0 and b in [0,1]")
    if any(d <= 2 * e for d, _ in pairs):
        raise ValueError("each d must exceed 2e")

    def interval(d, D, x):
        u = min(T, D - 2 * e)
        if u < 0:
            return None
        if x == 1:
            return (None, u) if d - 2 * e > D + 2 * e else None
        return ((D + 2 * e - x * (d - 2 * e)) / (1 - x), u)

    def feasible(x):
        # Forbidden sets are (lower, upper], with lower=-infinity for x=1.
        spans = [v for d, D in pairs if (v := interval(d, D, x)) is not None]
        spans = [(lo, hi) for lo, hi in spans if lo is None or lo < hi]
        spans.sort(key=lambda v: (v[0] is not None, v[0] or F(0)))
        end = None
        for lo, hi in spans:
            if end is None:
                if lo is not None and lo >= 0:
                    return True
                end = hi
            elif lo is not None and lo > end:
                return True
            else:
                end = max(end, hi)
            if end >= T:
                return False
        return True

    # The count is constant between all open lower and closed upper endpoints.
    points = {F(0), T}
    for d, D in pairs:
        span = interval(d, D, b)
        if span:
            lo, hi = span
            points.add(hi)
            if lo is not None and 0 <= lo <= T:
                points.add(lo)
    points = sorted(points)
    samples = points + [(a + c) / 2 for a, c in zip(points, points[1:])]
    minimum = min(sum(t <= D - 2 * e and
                      D + 2 * e < t + b * (d - 2 * e - t)
                      for d, D in pairs) for t in samples)

    # Coverage of [0,T] can change only when a moving open lower endpoint
    # meets zero or a closed upper endpoint. Generate exact crossing values.
    ends = {F(0), T}
    ends.update(min(T, D - 2 * e) for _, D in pairs if D >= 2 * e)
    candidates = {F(0), F(1)}
    for d, D in pairs:
        for t in ends:
            denominator = d - 2 * e - t
            if t <= D - 2 * e and denominator > 0:
                value = (D + 2 * e - t) / denominator
                if 0 <= value <= 1:
                    candidates.add(value)
    candidates = sorted(candidates)
    left, right = 0, len(candidates)
    while left < right:
        mid = (left + right) // 2
        if feasible(candidates[mid]):
            left = mid + 1
        else:
            right = mid
    if left == len(candidates):
        supremum = F(1)
    else:
        previous, following = candidates[left - 1], candidates[left]
        # A breakpoint may be feasible while every larger value is not.
        supremum = following if feasible((previous + following) / 2) else previous
    return minimum, supremum, feasible(supremum)


if __name__ == "__main__":
    assert verify([(2, 1)], 0, 0, F(1, 2)) == (0, F(1, 2), True)
    assert verify([(2, 1)], 0, 0, 1) == (1, F(1, 2), True)
    assert verify([(3, 1)], 0, 2, 1) == (0, F(1), True)
    assert verify([(10, 1), (4, 2)], 0, 2, 1) == (1, F(1, 3), False)
    assert verify([(4, 1), (8, 2)], 0, 2, F(1, 3)) == (1, F(1, 4), True)
    assert verify([(10, 1)], F(1, 2), 0, F(1, 4)) == (1, F(2, 9), True)
    for bad in [([], 0, 0, 0), ([(1, 1)], 1, 0, 0), ([(2, 1)], 0, -1, 0)]:
        try:
            verify(*bad)
            raise AssertionError("invalid input accepted")
        except ValueError:
            pass
    print("lat_verify: synthetic fixtures passed")
