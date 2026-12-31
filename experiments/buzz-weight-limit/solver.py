"""Independent mixed-integer check of FL282's clipped MAE optimum."""
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix


def maximum(raw, y, flags, weights):
    raw = np.asarray(raw, dtype=float)
    y = np.asarray(y, dtype=float)
    flags = np.asarray(flags, dtype=float)
    weights = np.asarray(weights, dtype=float)
    n = raw.size
    if (raw.ndim != 1 or y.shape != (n,) or weights.shape != (n,)
            or flags.shape != (n, 5) or not n
            or not all(np.isfinite(a).all() for a in (raw, y, flags, weights))
            or (weights < 0).any() or not np.isclose(weights.sum(), 1, rtol=0, atol=1e-10)):
        raise ValueError('invalid input shapes, values, or weights')
    a = np.column_stack([flags[:, k:].sum(axis=1) - (5-k)*flags.sum(axis=1)/5 for k in range(1, 5)])
    # Bounds are exact over the increment simplex, including the zero vector.
    lo = raw - np.maximum(0, a.max(axis=1))
    hi = raw - np.minimum(0, a.min(axis=1))
    segments = []
    for i in range(n):
        points = sorted(set([lo[i], hi[i]] + [v for v in (0., y[i], 15.) if lo[i] < v < hi[i]]))
        if len(points) == 1:
            points.append(points[0])
        segments.append(list(zip(points[:-1], points[1:])))
    m = sum(map(len, segments))
    # Per segment z is binary; t in [0,z] interpolates the pre-clipped value.
    nv = 4 + 2*m
    c = np.zeros(nv)
    lb = np.zeros(nv)
    ub = np.ones(nv)
    integrality = np.zeros(nv, dtype=int)
    integrality[4:4+m] = 1
    mat = lil_matrix((1 + 2*n + m, nv), dtype=float)
    lower = np.full(mat.shape[0], -np.inf)
    upper = np.full(mat.shape[0], np.inf)
    mat[0, :4] = 1
    upper[0] = 1
    j = 0
    for i, segs in enumerate(segments):
        mat[1+i, :4] = a[i]
        lower[1+i] = upper[1+i] = raw[i]
        lower[1+n+i] = upper[1+n+i] = 1
        for left, right in segs:
            z, t = 4+j, 4+m+j
            mat[1+i, z] = left
            mat[1+i, t] = right-left
            mat[1+n+i, z] = 1
            mat[1+2*n+j, t] = 1
            mat[1+2*n+j, z] = -1
            upper[1+2*n+j] = 0
            f0 = abs(np.clip(left, 0, 15)-y[i])
            f1 = abs(np.clip(right, 0, 15)-y[i])
            c[z] = weights[i]*f0
            c[t] = weights[i]*(f1-f0)
            j += 1
    result = milp(c, integrality=integrality, bounds=Bounds(lb, ub),
                  constraints=LinearConstraint(mat.tocsr(), lower, upper),
                  options={'mip_rel_gap': 0.0})
    if not result.success:
        raise RuntimeError(f'MILP did not prove optimality: {result.message}')
    d = np.maximum(result.x[:4], 0)
    if d.sum() > 1 + 1e-7:
        raise RuntimeError('MILP returned infeasible increments')
    if d.sum() > 1:
        d /= d.sum()
    gain = weights @ (np.abs(np.clip(raw, 0, 15)-y) - np.abs(np.clip(raw-a@d, 0, 15)-y))
    return float(gain), d


if __name__ == "__main__":
    raise SystemExit("Use check.py to compare this second solver against limit.py.")
