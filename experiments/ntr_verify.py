"""Exact piecewise-linear sensitivity bounds for weighted paired gains."""

import math


def bounds(rows, r, mode):
    """Return the minimum weighted gain under free, common, or single shifts.

    Each row is (signed displacement, actual forecast, two controls, weight).
    Forecasts and weights must be nonnegative and weights must sum to one.
    """
    if mode not in ('free', 'common', 'single'):
        raise ValueError('mode must be free, common, or single')
    if not math.isfinite(r) or r < 0:
        raise ValueError('radius must be finite and nonnegative')
    rows = list(rows)
    for row in rows:
        if len(row) != 5 or not all(math.isfinite(x) for x in row):
            raise ValueError('each row must have five finite values')
        if any(x < 0 for x in row[1:]):
            raise ValueError('forecasts and weights must be nonnegative')
    if not math.isclose(math.fsum(row[4] for row in rows), 1.0,
                        rel_tol=1e-12, abs_tol=1e-12):
        raise ValueError('weights must sum to one')

    def gain(row, t):
        y, a, b, c, _ = row
        z = max(0.0, y + t)
        return 0.5 * (abs(b - z) + abs(c - z)) - abs(a - z)

    def knots(row):
        y, a, b, c, _ = row
        return [-r, r] + [x - y for x in (0.0, a, b, c)
                          if -r <= x - y <= r]

    if mode == 'common':
        points = {-r, r}
        for row in rows:
            points.update(knots(row))
        return float(min(math.fsum(row[4] * gain(row, t) for row in rows)
                         for t in points))
    baseline = math.fsum(row[4] * gain(row, 0.0) for row in rows)
    improvements = [row[4] * (min(gain(row, t) for t in knots(row))
                               - gain(row, 0.0)) for row in rows]
    if mode == 'single':
        return float(baseline + min([0.0] + improvements))
    return float(baseline + math.fsum(improvements))


def _test():
    # Opposing slopes cancel for a common displacement, but not for free shifts.
    rows = [(1, 0, 2, 2, 0.5), (1, 2, 0, 0, 0.5)]
    assert math.isclose(bounds(rows, 1, 'common'), 0, abs_tol=1e-12)
    assert math.isclose(bounds(rows, 1, 'free'), -2, abs_tol=1e-12)
    assert math.isclose(bounds(rows, 1, 'single'), -1, abs_tol=1e-12)
    # Negative observations clip to zero until the shift crosses zero.
    clipped = [(-1, 2, 0, 0, 1), (7, 0, 1, 1, 0)]
    for mode in ('common', 'free', 'single'):
        assert math.isclose(bounds(clipped, 3, mode), -2, abs_tol=1e-12)
        assert math.isclose(bounds(clipped, 0, mode), -2, abs_tol=1e-12)
    # An interior forecast knot can be the unique minimum.
    interior = [(1, 2, 1, 1, 1)]
    assert math.isclose(bounds(interior, 2, 'common'), -1, abs_tol=1e-12)
    for bad in (-1, float('inf'), float('nan')):
        try:
            bounds(rows, bad, 'free')
        except ValueError:
            pass
        else:
            raise AssertionError('invalid radius accepted')
    print('ntr_verify: synthetic tests passed')


if __name__ == '__main__':
    _test()
