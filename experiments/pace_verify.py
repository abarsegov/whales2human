"""Independent bounded isotonic least-squares verifier; Python 3.11+ stdlib."""

from fractions import Fraction
from math import fsum, isclose, isfinite

_TOL = 1e-10


def _reference(points, cap):
    if not points or not isfinite(cap) or cap < 0:
        raise ValueError("Need points and a finite, nonnegative cap")
    pooled = {}
    for strength, target, weight in points:
        if not isinstance(strength, Fraction) or not isfinite(target) or not isfinite(weight) or weight <= 0:
            raise ValueError("Invalid strength, target, or weight")
        pooled.setdefault(strength, []).append((target, weight))
    strengths = sorted(pooled)
    weights = [fsum(w for _, w in pooled[x]) for x in strengths]
    sums = [fsum(y * w for y, w in pooled[x]) for x in strengths]
    # Weighted min-max characterization, evaluated directly over all intervals.
    # Clipping the unconstrained projection gives the constant-bound solution.
    values = {}
    for k, x in enumerate(strengths):
        value = max(
            min(fsum(sums[i:j + 1]) / fsum(weights[i:j + 1])
                for j in range(k, len(strengths)))
            for i in range(k + 1)
        )
        values[x] = min(cap, max(0.0, value))
    return values


def _check(fit, points, cap):
    expected = _reference(points, cap)
    actual = fit(list(points), cap)
    if set(actual) != set(expected):
        raise AssertionError("Fit must return exactly the distinct training strengths")
    delta = 0.0
    for x, value in expected.items():
        got = actual[x]
        if not isfinite(got) or not isclose(got, value, rel_tol=0.0, abs_tol=_TOL):
            raise AssertionError(f"Prediction mismatch at {x}: {got} versus {value}")
        delta = max(delta, abs(got - value))
    actual_loss = fsum(w * (y - actual[x]) ** 2 for x, y, w in points)
    expected_loss = fsum(w * (y - expected[x]) ** 2 for x, y, w in points)
    if not isclose(actual_loss, expected_loss, rel_tol=0.0, abs_tol=_TOL):
        raise AssertionError(f"Objective mismatch: {actual_loss} versus {expected_loss}")
    return delta


def verify(fit, groups, cap):
    """Check each independent group and four fixed toys; return counts and max error.

    `fit(points, cap)` maps every distinct Fraction strength to a fitted float.
    Objectives are weighted sums of squared signed-target residuals. The maximum
    difference includes both supplied groups and toys; comparisons are absolute.
    """
    real_groups = [list(group) for group in groups]
    if any(not group for group in real_groups):
        raise ValueError("Groups must be nonempty")
    F = Fraction
    toys = [
        ([(F(2), .08, 1.), (F(1), .10, 1.), (F(2, 1), .02, 3.), (F(3), .09, 1.)], .10,
         {F(1): .048, F(2): .048, F(3): .09}),
        ([(F(3), -.1, 7.), (F(1), -.4, 1.), (F(2), -.2, 4.)], .10,
         {F(1): 0., F(2): 0., F(3): 0.}),
        ([(F(3), .2, 2.), (F(1), .01, 1.), (F(2), .05, 3.)], .10,
         {F(1): .01, F(2): .05, F(3): .10}),
        ([(F(2), .04, 1.), (F(1), .08, 3.), (F(3), .06, 2.)], .10,
         {F(1): 1 / 15, F(2): 1 / 15, F(3): 1 / 15}),
    ]
    maximum = 0.0
    for points, toy_cap, analytic in toys:
        ref = _reference(points, toy_cap)
        for x, value in analytic.items():
            if not isclose(ref[x], value, rel_tol=0.0, abs_tol=_TOL):
                raise AssertionError("Independent reference failed analytic toy")
        maximum = max(maximum, _check(fit, points, toy_cap))
    for group in real_groups:
        maximum = max(maximum, _check(fit, group, cap))
    return len(real_groups), sum(map(len, real_groups)), maximum, len(toys)
