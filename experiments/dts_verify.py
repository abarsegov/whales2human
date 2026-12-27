"""Independent direct piecewise check of the clipped-offset optimum."""

import numpy as np


def minimum(p, y, w):
    """Return min_c sum(w * (maximum(0, p + c) - y)**2)."""
    p = np.asarray(p, dtype=float)
    y = np.asarray(y, dtype=float)
    w = np.asarray(w, dtype=float)
    if (p.ndim != 1 or p.shape != y.shape or p.shape != w.shape
            or not np.all(np.isfinite(p)) or not np.all(np.isfinite(y))
            or not np.all(np.isfinite(w)) or np.any(p < 0)
            or np.any(y < 0) or np.any(w <= 0)):
        raise ValueError("expected equally sized finite 1D arrays with p,y >= 0 and w > 0")
    if p.size == 0:
        return 0.0

    # At and below the smallest breakpoint all predictions are zero.
    best = float(np.dot(w, y * y))
    breaks = np.unique(-p)
    for i, left in enumerate(breaks):
        right = breaks[i + 1] if i + 1 < breaks.size else np.inf
        # Immediately to the right of left, these observations are active.
        active = p + left >= 0
        c = np.dot(w[active], y[active] - p[active]) / np.sum(w[active])
        c = max(left, min(right, c))
        residual = np.maximum(0.0, p + c) - y
        best = min(best, float(np.dot(w, residual * residual)))
    return best


if __name__ == "__main__":
    def check(p, y, w, expected):
        assert np.isclose(minimum(p, y, w), expected, rtol=1e-12, atol=1e-12)

    check([], [], [], 0.0)
    check([1, 1], [0, 2], [1, 3], 3.0)  # tied breakpoints, weighted
    check([1, 2], [0, 0], [2, 1], 0.0)  # all-zero solution
    check([0, 2], [0, 1], [1, 1], 0.0)  # clipping is essential
    check([0, 2], [4, 1], [1, 1], 12.5)  # competing local minima
    check([0, 2], [4, 0], [1, 1], 16.0)  # all-zero beats a local minimum
    check([1], [3], [7], 0.0)
    print("DTS-01 verifier synthetic checks passed")
