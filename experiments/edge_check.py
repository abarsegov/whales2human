"""Synthetic numerical check of conditional clock-shift placement probabilities."""

from bisect import bisect_right
from math import ceil, isfinite


def validate(duration, times, weights, expected):
    """Check four expected probabilities; return the largest absolute error.

    Each weight is the clock rate for one second (the last second may be
    partial). All coda times receive the same displacement in clock units.
    Conditioning follows the observed strict >300-second indicators.
    """
    duration = float(duration)
    times = [float(t) for t in times]
    weights = [float(w) for w in weights]
    if not isfinite(duration) or duration <= 0:
        raise ValueError("duration must be finite and positive")
    if len(weights) != ceil(duration) or any(not isfinite(w) or w <= 0 for w in weights):
        raise ValueError("weights must contain one positive finite rate per second")
    if not times or any(not isfinite(t) or t < 0 or t >= duration for t in times):
        raise ValueError("times must be nonempty and within the rest")
    if any(a > b for a, b in zip(times, times[1:])):
        raise ValueError("times must be sorted")
    keys = ("free", "pre", "post", "both")
    if set(expected) != set(keys) or any(not isfinite(float(expected[k])) or not 0 <= float(expected[k]) <= 1 for k in keys):
        raise ValueError("expected must contain four finite probabilities")

    clock = [0.0]
    for i, weight in enumerate(weights):
        clock.append(clock[-1] + weight * min(1.0, duration - i))
    if not isfinite(clock[-1]) or any(a >= b for a, b in zip(clock, clock[1:])):
        raise ValueError("clock must be finite and strictly increasing at machine precision")

    def h(t):
        if t == duration:
            return clock[-1]
        i = int(t)
        return clock[i] + (t - i) * weights[i]

    def inverse(y):
        if y >= clock[-1]:
            return duration
        i = min(bisect_right(clock, max(0.0, y)) - 1, len(weights) - 1)
        return i + (y - clock[i]) / weights[i]

    span = h(times[-1]) - h(times[0])
    limit = clock[-1] - span
    first_pre = times[0] > 300
    last_post = duration - times[-1] > 300

    # Find the placement coordinate where a coda reaches a time threshold,
    # clamped to the admissible range. This uses inverse-clock evaluations,
    # rather than evaluating the forward clock at the threshold.
    def boundary(offset, threshold):
        if inverse(offset) >= threshold:
            return 0.0
        if inverse(limit + offset) <= threshold:
            return limit
        lo, hi = 0.0, limit
        for _ in range(80):
            mid = (lo + hi) / 2
            if inverse(mid + offset) < threshold:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    pre_cut = boundary(0.0, 300.0)
    post_cut = boundary(span, duration - 300.0)
    event_lo = boundary(span, duration - 600.0)
    event_hi = boundary(span, duration - 300.0)
    actual = {}
    for key in keys:
        lo, hi = 0.0, limit
        if key in ("pre", "both"):
            if first_pre:
                lo = max(lo, pre_cut)
            else:
                hi = min(hi, pre_cut)
        if key in ("post", "both"):
            if last_post:
                hi = min(hi, post_cut)
            else:
                lo = max(lo, post_cut)
        denominator = hi - lo
        if denominator <= 0:
            raise ValueError(f"conditioning event {key!r} has zero placement measure")
        actual[key] = max(0.0, min(hi, event_hi) - max(lo, event_lo)) / denominator
    error = max(abs(actual[k] - float(expected[k])) for k in keys)
    if error > 1e-7:
        raise AssertionError(f"placement probabilities differ: actual={actual}, max error={error:.9g}")
    return error
