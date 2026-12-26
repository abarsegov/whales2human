"""Dynamic-programming validation for one stream's release intervals."""

from fractions import Fraction
from itertools import combinations


def optimum(intervals, lag):
    """Return the largest disjoint subset of ``(issue, start, end)`` intervals.

    An interval occupies ``[issue, end + lag)``; a later interval may start at
    the previous right endpoint.  The recurrence is evaluated in descending
    issue-time order, rather than using a greedy choice.
    """
    if not isinstance(lag, Fraction) or lag < 0:
        raise ValueError("lag must be a non-negative Fraction")
    try:
        rows = list(intervals)
    except TypeError as exc:
        raise ValueError("intervals must be iterable") from exc

    normalized = []
    ends_by_start = {}
    for row in rows:
        if not isinstance(row, (tuple, list)) or len(row) != 3:
            raise ValueError("each interval must be a 3-item tuple")
        issue, start, end = row
        if not all(isinstance(value, Fraction) for value in (issue, start, end)):
            raise ValueError("interval values must be Fractions")
        if not issue < start <= end:
            raise ValueError("interval must satisfy issue < start <= end")
        previous_end = ends_by_start.setdefault(start, end)
        if previous_end != end:
            raise ValueError("same target_start must have the same target_end")
        normalized.append((issue, end + lag))

    normalized.sort(key=lambda item: item[0])
    n = len(normalized)
    dp = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        issue, right = normalized[i]
        next_i = i + 1
        while next_i < n and normalized[next_i][0] < right:
            next_i += 1
        dp[i] = max(dp[i + 1], 1 + dp[next_i])
    return dp[0]


def _brute(intervals, lag):
    best = 0
    for size in range(len(intervals) + 1):
        for chosen in combinations(intervals, size):
            occupied = sorted((issue, end + lag) for issue, _, end in chosen)
            if all(occupied[i][0] >= occupied[i - 1][1]
                   for i in range(1, len(occupied))):
                best = max(best, size)
    return best


def _self_test():
    f = Fraction
    cases = [
        ([], f(0)),
        ([(f(0), f(1), f(5)), (f(2), f(3), f(3)), (f(6), f(7), f(8))], f(0)),
        ([(f(0), f(1), f(1)), (f(1), f(2), f(2)), (f(2), f(3), f(3))], f(0)),
        ([(f(0), f(1), f(1)), (f(0), f(1), f(1)), (f(2), f(3), f(3))], f(0)),
        ([(f(0), f(1), f(2)), (f(1), f(2), f(4)), (f(3), f(4), f(4))], f(1)),
    ]
    for intervals, lag in cases:
        assert optimum(intervals, lag) == _brute(intervals, lag)

    atoms = [(f(0), f(1), f(1)), (f(0), f(1), f(1)),
             (f(1), f(2), f(2)), (f(2), f(3), f(3))]
    for mask in range(1 << len(atoms)):
        sample = [atom for i, atom in enumerate(atoms) if mask & (1 << i)]
        assert optimum(sample, f(0)) == _brute(sample, f(0))
    for bad in [([(f(1), f(1), f(2))], f(0)),
                ([(f(0), f(1), f(2)), (f(2), f(1), f(3))], f(0)),
                ([(f(0), f(1), f(2)), (f(1), f(1), f(2))], f(0))]:
        try:
            optimum(*bad)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid input was accepted")


if __name__ == "__main__":
    _self_test()
    print("self-tests passed")
