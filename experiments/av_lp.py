"""Independent LP check of summed occupied-slot presence probabilities."""

import math

import numpy as np
from scipy.optimize import brentq, linprog
from scipy.sparse import lil_matrix


def _vertices(w, c):
    if w == 0:
        return [(0.0, 1.0)]
    if c == 0:
        return [(1.0, 0.0)]
    r = min(w, c) / max(w, c)
    x = brentq(lambda t: t - (1 - t) ** r, 0.0, 1.0, xtol=1e-14)
    points = [(1 / (1 + r), r / (1 + r)), (1, r),
              (1, 1), (x, 1 - x)]
    return points if w >= c else [(b, a) for a, b in points]


def verify(cases, expected):
    """Compare the minimum L-infinity distance to the observation box."""
    cases = list(cases)
    vertices = []
    lower = np.zeros(2)
    upper = np.zeros(2)
    for w, lo, hi, obs, top in cases:
        if not all(math.isfinite(v) for v in (w, lo, hi)) or not (w >= 0 and 0 <= lo <= hi and hi > 0):
            raise ValueError("invalid hazards")
        if len(obs) != 2 or len(top) != 2 or any(a not in (0, 1) or b not in (0, 1) or a > b for a, b in zip(obs, top)):
            raise ValueError("invalid observation box")
        pts = _vertices(w, lo) + _vertices(w, hi) if lo else _vertices(w, hi)
        if lo == 0 and w > 0:
            pts += _vertices(w, 0)
        vertices.append(pts)
        lower += obs
        upper += top

    return solve(vertices, lower, upper, expected)


def solve(vertices, lower, upper, expected):
    n = sum(map(len, vertices))
    eq = lil_matrix((len(vertices), n + 1), dtype=float)
    bounds_matrix = lil_matrix((4, n + 1), dtype=float)
    offset = 0
    for i, pts in enumerate(vertices):
        for j, (a, b) in enumerate(pts, offset):
            eq[i, j] = 1
            bounds_matrix[0, j], bounds_matrix[1, j] = a, -a
            bounds_matrix[2, j], bounds_matrix[3, j] = b, -b
        offset += len(pts)
    bounds_matrix[:, n] = -1
    objective = np.zeros(n + 1)
    objective[n] = 1
    result = linprog(objective, A_ub=bounds_matrix.tocsr(),
                     b_ub=[upper[0], -lower[0], upper[1], -lower[1]],
                     A_eq=eq.tocsr(), b_eq=np.ones(len(vertices)),
                     bounds=(0, None), method="highs")
    if not result.success:
        raise RuntimeError(f"linear program failed: {result.message}")
    actual = float(result.fun)
    if not math.isfinite(expected) or abs(actual - expected) > 1e-5:
        raise AssertionError(f"distance {actual:.12g} != expected {expected:.12g}")
    return actual
