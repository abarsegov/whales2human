"""Independent checks for bearing links and equal-date prediction gain."""

import math
import statistics
from collections import defaultdict


def verify_links(first, second, t, sign, yaw):
    """Return only one-to-one unambiguous bearing matches before the cutoff."""
    candidates = {}
    incoming = defaultdict(int)
    for original, a in first.items():
        edges = []
        for target, b in second.items():
            residuals = []
            for window in a.keys() & b.keys():
                if 30 * (window + 1) > t - 6:
                    continue
                x, y = a[window], b[window]
                if not (math.isfinite(x) and math.isfinite(y)):
                    continue
                delta = y - sign * x - yaw
                residuals.append(abs(math.degrees(math.atan2(math.sin(delta), math.cos(delta)))))
            if len(residuals) >= 2 and statistics.median(residuals) <= 6:
                edges.append(target)
                incoming[target] += 1
        candidates[original] = edges
    return {original: edges[0] for original, edges in candidates.items()
            if len(edges) == 1 and incoming[edges[0]] == 1}


def verify_gain(observations):
    """Return equal-date MSE saving and its fraction of rival MSE."""
    if not observations:
        raise ValueError("observations must not be empty")
    losses = defaultdict(list)
    for date, y, rival, fresh in observations:
        losses[date].append(((y - rival) ** 2, (y - fresh) ** 2))
    rival_mse = statistics.mean(statistics.mean(pair[0] for pair in rows)
                                for rows in losses.values())
    fresh_mse = statistics.mean(statistics.mean(pair[1] for pair in rows)
                                for rows in losses.values())
    saving = rival_mse - fresh_mse
    return saving, saving / rival_mse if rival_mse else math.nan


def _test():
    rad = math.radians
    # Wrapped residuals cross both 180 and 360 degrees; only two completed
    # windows are allowed, including one ending exactly at the cutoff.
    a = {1: {0: rad(179), 1: rad(-179), 2: 0.0}}
    b = {7: {0: rad(-179), 1: rad(179), 2: rad(100)}}
    assert verify_links(a, b, 66, 1, 0) == {1: 7}
    assert verify_links(a, b, 65.999, 1, 0) == {}
    assert verify_links({1: {0: 0, 1: 0}}, {7: {0: 2 * math.pi, 1: -2 * math.pi}}, 66, 1, 0) == {1: 7}
    assert verify_links({1: {0: 0, 1: float('nan')}}, {7: {0: 0, 1: 0}}, 66, 1, 0) == {}
    assert verify_links({1: {0: 0, 1: 0}}, {7: {0: 0}}, 66, 1, 0) == {}
    assert verify_links({1: {0: 0, 1: 0}}, {7: {0: 0, 1: 0}, 8: {0: 0, 1: 0}}, 66, 1, 0) == {}
    assert verify_links({1: {0: 0, 1: 0}, 2: {0: 0, 1: 0}}, {7: {0: 0, 1: 0}}, 66, 1, 0) == {}
    assert verify_links({1: {0: 0, 1: 0}, 2: {0: 0, 1: 0}},
                        {7: {0: 0, 1: 0}, 8: {0: rad(5), 1: rad(5)}}, 66, 1, 0) == {}
    assert verify_links({1: {0: rad(20), 1: rad(50)}},
                        {7: {0: rad(-10), 1: rad(-40)}}, 66, -1, rad(10)) == {1: 7}
    observations = [('a', 0, 2, 0), ('a', 0, 2, 0), ('b', 0, 4, 2)]
    saving, fraction = verify_gain(observations)
    assert math.isclose(saving, 8) and math.isclose(fraction, 0.8)
    saving, fraction = verify_gain([('a', 0, 0, 1)])
    assert saving == -1 and math.isnan(fraction)
    saving, fraction = verify_gain([('a', 0, 1, 2)])
    assert saving == -3 and fraction == -3
    try:
        verify_gain([])
    except ValueError:
        pass
    else:
        raise AssertionError('empty observations accepted')
    print('dwi_verify: synthetic checks passed')


if __name__ == '__main__':
    _test()
