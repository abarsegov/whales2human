"""Independent distance check for two annular rays.

The intervals are closed ranges of radii in metres.  The rays share an
origin and are separated by ``degrees``; only the two-dimensional geometry
matters here.
"""

from __future__ import annotations

import math
from typing import Tuple


Range = Tuple[float, float]


def minimum(a: Range, b: Range, degrees: float) -> float:
    """Return the minimum distance between two ranged rays.

    ``a`` and ``b`` are ``(lower, upper)`` pairs, with non-negative bounds;
    an upper bound may be ``math.inf``.  For each radius on the first ray,
    the best radius on the second ray is obtained analytically by clipping
    ``x*cos(theta)`` to ``b`` (and using ``b[0]`` when the cosine is negative).
    The remaining one-dimensional minimization is a bounded golden-section
    search, with both endpoints explicitly included.
    """
    _validate_range(a, "a")
    _validate_range(b, "b")
    if not math.isfinite(degrees) or not 11.0 <= degrees <= 180.0:
        raise ValueError("degrees must be finite and in [11, 180]")

    lo_a, hi_a = a
    lo_b, hi_b = b
    theta = math.radians(degrees)
    cosine = math.cos(theta)
    sine = math.sin(theta)

    # An infinite upper bound cannot improve the minimum beyond the largest
    # lower bound: once x exceeds that value, the unconstrained projection
    # onto the other ray is no larger than x and the angular term increases.
    # This also gives a finite search interval when either upper is infinite.
    cap = max(lo_a, lo_b)
    search_hi = min(hi_a, cap) if math.isinf(hi_a) else hi_a
    if search_hi < lo_a:
        # The finite interval case has already been validated; this branch is
        # only defensive for the infinity cap when lo_a > lo_b.
        search_hi = lo_a
    if math.isinf(search_hi):
        search_hi = cap

    def second_radius(x: float) -> float:
        projected = x * cosine if cosine > 0.0 else 0.0
        return min(hi_b, max(lo_b, projected))

    def distance(x: float) -> float:
        y = second_radius(x)
        # hypot avoids avoidable overflow/cancellation in the final square
        # root while retaining the law-of-cosines geometry.
        return math.hypot(x - y * cosine, y * sine)

    if search_hi <= lo_a:
        return distance(lo_a)

    # Golden-section search is bounded and does not evaluate outside the
    # supplied range.  The objective is unimodal: distance to a clipped ray
    # is monotone on either side of its closest point.
    left, right = lo_a, search_hi
    golden = (math.sqrt(5.0) - 1.0) / 2.0
    x1 = right - golden * (right - left)
    x2 = left + golden * (right - left)
    f1, f2 = distance(x1), distance(x2)
    for _ in range(160):
        if f1 <= f2:
            right, x2, f2 = x2, x1, f1
            x1 = right - golden * (right - left)
            f1 = distance(x1)
        else:
            left, x1, f1 = x1, x2, f2
            x2 = left + golden * (right - left)
            f2 = distance(x2)

    return min(distance(lo_a), distance(search_hi), f1, f2)


def _validate_range(value: Range, name: str) -> None:
    if len(value) != 2:
        raise ValueError(f"{name} must be a (lower, upper) pair")
    lower, upper = value
    if not math.isfinite(lower) or lower < 0.0:
        raise ValueError(f"{name} lower bound must be finite and non-negative")
    if upper < lower or math.isnan(upper):
        raise ValueError(f"{name} upper bound must be >= lower bound")


if __name__ == "__main__":
    # Small, data-free numerical smoke checks (metres).
    assert abs(minimum((10.0, 10.0), (10.0, 10.0), 90.0) - math.sqrt(200.0)) < 1e-5
    assert abs(minimum((0.0, 0.0), (100.0, 100.0), 11.0) - 100.0) < 1e-5
    assert abs(minimum((100.0, math.inf), (100.0, math.inf), 11.0) - 200.0 * math.sin(math.radians(5.5))) < 1e-5
    assert abs(minimum((50.0, 150.0), (80.0, 120.0), 180.0) - 130.0) < 1e-5
    print("range_check smoke checks passed")
