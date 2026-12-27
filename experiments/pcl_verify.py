"""Independent fractional-membership bounds for pooled weighted ratios."""

import itertools
import math
import numpy as np


def extreme(u, d, classes, q, lower=True):
    """Return the minimum or maximum ratio after class-wise fractional removal.

    q[c] is the removed fraction of class c; each membership lies in [0, 1].
    Denominators must be nonnegative and every feasible remainder must have
    positive total denominator. The latter is checked before bisection.
    """
    u = np.asarray(u, dtype=float)
    d = np.asarray(d, dtype=float)
    classes = np.asarray(classes)
    q = np.asarray(q, dtype=float)
    if u.ndim != 1 or d.shape != u.shape or classes.shape != u.shape:
        raise ValueError('u, d and classes must be equal-length vectors')
    if q.shape != (5,) or not np.all(np.isfinite(q)) or np.any((q < 0) | (q > 1)):
        raise ValueError('q must contain five fractions in [0, 1]')
    if not np.issubdtype(classes.dtype, np.integer) or np.any((classes < 0) | (classes > 4)):
        raise ValueError('classes must be integers in 0..4')
    if not np.all(np.isfinite(u)) or not np.all(np.isfinite(d)) or np.any(d < 0):
        raise ValueError('finite u and nonnegative finite d required')
    groups = []
    for c in range(5):
        mask = classes == c
        if np.any(mask):
            dc = d[mask]
            quota = float(q[c] * len(dc))
            groups.append((u[mask], dc, quota))

    def selected_sum(values, quota, largest):
        n = len(values)
        k = min(int(math.floor(quota)), n)
        fraction = quota - k
        if k == n:
            return float(np.sum(values))
        if largest:
            part = np.partition(values, n - k - 1)
            return float(np.sum(part[n-k:]) + fraction * part[n-k-1])
        part = np.partition(values, k)
        return float(np.sum(part[:k]) + fraction * part[k])

    remaining_d = sum(float(dc.sum()) - selected_sum(dc, quota, True)
                      for _, dc, quota in groups)
    if remaining_d <= 0:
        raise ValueError('some feasible remainder has zero denominator')

    def residual(t):
        total = 0.0
        for uc, dc, quota in groups:
            values = uc - t * dc
            total += float(values.sum()) - selected_sum(values, quota, lower)
        return total

    lo, hi = -1.0, 1.0
    if residual(lo) < -1e-10 or residual(hi) > 1e-10:
        raise ValueError('ratio extremum is outside [-1, 1]')
    for _ in range(45):
        mid = (lo + hi) / 2
        if residual(mid) > 0:
            lo = mid
        else:
            hi = mid
    return float((lo + hi) / 2)


def _vertices(n, quota):
    k = int(math.floor(quota))
    frac = quota - k
    for full in itertools.combinations(range(n), k):
        choices = [i for i in range(n) if i not in full] if frac else [None]
        for fractional in choices:
            x = np.zeros(n)
            x[list(full)] = 1
            if fractional is not None:
                x[fractional] = frac
            yield x


def _check(u, d, classes, q):
    u, d, classes = np.asarray(u), np.asarray(d), np.asarray(classes)
    group_indices = [np.flatnonzero(classes == c) for c in range(5)]
    options = [list(_vertices(len(idx), q[c] * len(idx)))
               for c, idx in enumerate(group_indices)]
    ratios = []
    for group_vertices in itertools.product(*options):
        removed = np.zeros(len(u))
        for idx, vertex in zip(group_indices, group_vertices):
            removed[idx] = vertex
        weights = 1 - removed
        ratios.append(float(np.dot(weights, u) / np.dot(weights, d)))
    for lower, expected in ((True, min(ratios)), (False, max(ratios))):
        actual = extreme(u, d, classes, q, lower)
        assert abs(actual - expected) < 1e-11, (actual, expected)


if __name__ == '__main__':
    _check([.2, -.3, .1, .2, -.2], [1, 1, .5, 1, .5],
           [0, 0, 0, 2, 2], [.5, 0, .25, 0, 0])
    _check([.2, .2, -.5, .5], [1, 1, 1, 1],
           [0, 0, 1, 1], [.5, .5, 0, 0, 0])
    _check([-.5, .5, .3], [1, 1, 1], [0, 0, 1], [0, 1, 0, 0, 0])
    print('pcl_verify: exhaustive fractional vertices passed')
