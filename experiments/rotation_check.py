"""Independent exact date-shared rotation check for synthetic inputs."""
from fractions import Fraction
from itertools import product
import math
import numpy as np


def validate(r, model, expected):
    """Compare exact weighted rotation upper tails with expected probabilities.

    Rows must be chronological within listener. Each date gets one independent
    uniform rank shared by its listeners; ties in t are included within 1e-10.
    """
    if model != "date":
        raise ValueError("only the date-shared reference is supported")
    r = np.asarray(r, dtype=float)
    if r.ndim != 2 or r.shape[1] != 6 or not np.isfinite(r).all():
        raise ValueError("r must be a finite n by 6 matrix")
    if len(r) == 0 or np.any(r[:, :2] != np.floor(r[:, :2])):
        raise ValueError("date and listener identifiers must be integers")
    if not expected:
        raise ValueError("expected must contain at least one cut")
    if any(not math.isfinite(float(a)) or not math.isfinite(float(p)) or
           not 0 <= float(p) <= 1 for a, p in expected.items()):
        raise ValueError("expected must contain finite cuts and probabilities")

    dates = np.unique(r[:, 0])
    listeners = np.unique(r[:, 1])
    groups = [np.flatnonzero(r[:, 1] == listener) for listener in listeners]
    if any(len(np.unique(r[idx, 0])) != 1 for idx in groups):
        raise ValueError("each listener must belong to exactly one date")
    x = r[:, 2].copy()
    for idx in groups:
        x[idx] -= x[idx].mean()
    scale = x.std(ddof=0)
    if not np.isfinite(scale) or scale == 0:
        raise ValueError("within-listener cue has zero variance")
    x /= scale

    nuisance = np.column_stack([(r[:, 1] == listener).astype(float)
                                for listener in listeners] + [r[:, 3], r[:, 4]])
    # Orthogonal nuisance projection gives the same OLS coefficient and t as
    # fitting all raw listener indicators and both covariates on every draw.
    u, singular, _ = np.linalg.svd(nuisance, full_matrices=False)
    rank = int(np.sum(singular > singular[0] * max(nuisance.shape) * np.finfo(float).eps))
    q = u[:, :rank]
    df = len(r) - rank - 1
    if df <= 0:
        raise ValueError("insufficient residual degrees of freedom")

    def residual(v):
        return v - q @ (q.T @ v)

    dates_options = []
    for date in dates:
        gs = [idx for idx in groups if r[idx[0], 0] == date]
        breaks = sorted({Fraction(k, len(idx)) for idx in gs
                         for k in range(len(idx) + 1)})
        options = []
        for left, right in zip(breaks, breaks[1:]):
            midpoint = (left + right) / 2
            options.append((tuple((idx, np.roll(x[idx], int(midpoint * len(idx))))
                                  for idx in gs), float(right - left)))
        dates_options.append(options)

    results = {}
    for cut, target in expected.items():
        y = residual(r[:, 5] + float(cut) * x)
        yy = float(y @ y)
        def statistic(candidate):
            v = residual(candidate)
            vv = float(v @ v)
            if vv <= np.finfo(float).eps * max(1.0, float(candidate @ candidate)):
                raise ValueError("cue is unidentifiable for a rotation")
            xy = float(v @ y)
            sse = yy - xy * xy / vv
            if sse <= np.finfo(float).eps * max(1.0, yy):
                raise ValueError("residual variance is zero or numerically unstable")
            return xy / math.sqrt(vv * sse / df)
        observed = statistic(x)
        total = 0.0
        rotated = np.empty_like(x)
        for choices in product(*dates_options):
            weight = 1.0
            for assignments, w in choices:
                weight *= w
                for idx, values in assignments:
                    rotated[idx] = values
            if statistic(rotated) >= observed - 1e-10:
                total += weight
        results[cut] = total
    error = max(abs(results[a] - float(expected[a])) for a in expected)
    if error > 1e-7:
        raise AssertionError(f"rotation probabilities differ: actual={results}, max error={error:.9g}")
    return error
