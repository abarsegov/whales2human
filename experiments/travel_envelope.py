"""Sharp travel and absolute-error-gain bounds for five ten-tick bins."""

from math import inf, isfinite
from statistics import median
import unittest


def envelope(start, visible, base, forecast):
    """Return sharp bounds on travel and abs(travel-base)-abs(travel-forecast).

    Each bin's median range comes from replacing all missing ticks by -inf
    or +inf. Any finite median between the resulting endpoints is achievable:
    fill every missing tick with a common real value and vary it continuously.
    Bins are independent. Travel is continuous on their connected product, so
    it fills the interval between its extrema (infinite endpoints are limits).
    """
    values = list(visible)
    if len(values) > 50 or not all(isfinite(x) for x in [start, base, forecast, *values]):
        raise ValueError("expected at most 50 finite pressure values and finite arguments")

    intervals = []
    for i in range(0, 50, 10):
        known = values[i:i + 10]
        missing = 10 - len(known)
        low = sorted(known + [-inf] * missing)
        high = sorted(known + [inf] * missing)
        intervals.append(((low[4] + low[5]) / 2, (high[4] + high[5]) / 2))

    # The points attaining the minimum cost form an interval at each step.
    best_lo = best_hi = start
    lo = 0.0
    for left, right in intervals:
        if right < best_lo:
            lo += best_lo - right
            best_lo = best_hi = right
        elif left > best_hi:
            lo += left - best_hi
            best_lo = best_hi = left
        else:
            best_lo, best_hi = max(best_lo, left), min(best_hi, right)

    if any(not isfinite(x) for pair in intervals for x in pair):
        hi = inf
    else:
        prev_left = prev_right = start
        cost_left = cost_right = 0.0
        for left, right in intervals:
            new_left = max(cost_left + abs(left - prev_left), cost_right + abs(left - prev_right))
            new_right = max(cost_left + abs(right - prev_left), cost_right + abs(right - prev_right))
            prev_left, prev_right = left, right
            cost_left, cost_right = new_left, new_right
        hi = max(cost_left, cost_right)

    # The gain is piecewise linear, with corners at base and forecast.
    points = [lo]
    if isfinite(hi):
        points.append(hi)
    points.extend(x for x in (base, forecast) if lo <= x <= hi)
    gains = [abs(x - base) - abs(x - forecast) for x in points]
    if hi == inf:
        gains.append(forecast - base)
    return lo, hi, min(gains), max(gains)


class EnvelopeTests(unittest.TestCase):
    def test_exact(self):
        values = sum(([v] * 10 for v in (1, 4, 2, 2, 5)), [])
        self.assertEqual(envelope(0, values, 3, 9), (9, 9, 6, 6))

    def test_partial_final_bin(self):
        values = [0] * 40 + [1, 2, 3, 4, 5, 6]
        self.assertEqual(envelope(0, values, 2, 4), (1.5, 5.5, -2, 2))

    def test_incomplete_prior_bins(self):
        self.assertEqual(envelope(0, [3] * 10 + [4] * 6, 1, 8), (4, inf, -1, 7))
        self.assertEqual(envelope(0, [], 1, 2), (0, inf, -1, 1))


if __name__ == "__main__":
    unittest.main()
