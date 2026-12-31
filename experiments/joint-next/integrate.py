"""Independent piecewise-constant competing-risk integration."""

from __future__ import annotations

from math import exp, expm1, isfinite


def allocation(tracks, newcomer):
    """Return conditional shares for tracks and a constant-rate newcomer.

    Each track is ``(age, rates)``.  Rates are sampled in 0.25-second bins
    using the specified clamped index.  Hazards are accumulated over all
    intervals first. Survival is evaluated from cumulative hazard at each
    boundary. Condition on an event by the horizon.
    """
    horizon = 15.0
    step = 0.25
    tol = 1e-12
    tracks = list(tracks)
    if not isfinite(newcomer) or newcomer < 0:
        raise ValueError("newcomer rate must be finite and nonnegative")

    for age, rates in tracks:
        if not isfinite(age) or not 0 <= age <= 30:
            raise ValueError("track age must be finite and in [0, 30]")
        if len(rates) != 121:
            raise ValueError("each track must provide 121 rates")
        if any(not isfinite(rate) or rate < 0 for rate in rates):
            raise ValueError("track rates must be finite and nonnegative")

    # Collect all rate-change boundaries and coalesce numerical duplicates.
    raw = [0.0, horizon]
    for age, _ in tracks:
        first = int(age / step) + 1
        raw.extend(k * step - age for k in range(first, 121) if 0 < k * step - age < horizon)
    raw.sort()
    boundaries = []
    for boundary in raw:
        if not boundaries or boundary - boundaries[-1] > tol:
            boundaries.append(boundary)

    hazards = []
    total_hazard = 0.0
    contributions = [0.0] * (len(tracks) + 1)
    for left, right in zip(boundaries, boundaries[1:]):
        if right - left <= tol:
            continue
        midpoint = (left + right) / 2.0
        rates = [track[1][min(120, int((track[0] + midpoint) / step))] for track in tracks]
        rates.append(newcomer)
        total = sum(rates)
        interval = right - left
        hazards.append((total_hazard, interval, rates, total))
        total_hazard += total * interval

    if total_hazard <= 0.0:
        raise ValueError("zero total event probability")

    # Use cumulative hazard at each boundary to evaluate survival directly.
    for cumulative, interval, rates, total in hazards:
        if total <= 0.0:
            continue
        survival = exp(-cumulative)
        interval_mass = survival * (-expm1(-total * interval))
        for index, rate in enumerate(rates):
            contributions[index] += interval_mass * rate / total
    denom = -expm1(-total_hazard)
    assert abs(sum(contributions) - denom) <= 1e-11 * denom
    return [v / denom for v in contributions]


def self_test():
    """Run compact hand-checkable fixtures and raise AssertionError on failure."""
    def close(a, b):
        assert abs(a - b) < 1e-11, (a, b)

    constant = [.001] * 121
    one = allocation([(0.0, constant)], 0.0)
    close(one[0], 1.0)
    close(one[1], 0.0)

    equal = allocation([(0.0, [1.0] * 121), (7.0, [1.0] * 121)], 1.0)
    expected = 1.0 / 3.0
    for value in equal:
        close(value, expected)

    try:
        allocation([], 0.0)
    except ValueError:
        pass
    else:
        raise AssertionError("zero-rate fixture did not fail")

    first = [0.0] * 121
    second = [0.0] * 121
    first[0], first[1] = 1.0, 3.0
    second[0], second[1] = 2.0, 4.0
    two_step = allocation([(0.0, first), (0.0, second)], 0.0)
    first_interval = (1.0 - exp(-0.75)) / 3.0
    close(two_step[0] * (1.0 - exp(-2.5)), first_interval + exp(-0.75) * (1.0 - exp(-1.75)) * 3.0 / 7.0)
    close(two_step[1] * (1.0 - exp(-2.5)), 2.0 * first_interval + exp(-0.75) * (1.0 - exp(-1.75)) * 4.0 / 7.0)
    close(sum(two_step), 1.0)


if __name__ == "__main__":
    self_test()
