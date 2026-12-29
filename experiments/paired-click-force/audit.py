"""Small, dependency-free (apart from NumPy) audit utilities for FL49.

The radial increment is a sharp lower bound for any relative rotation: for
vectors u,v and any orthogonal R, the reverse triangle inequality gives
||Ru-v|| >= | ||u||-||v|| |.  Equality is attained by choosing R so that Ru
and v have the same direction (with the zero-vector case handled by any
rotation).  Thus the radial series is the minimum possible increment series
over arbitrary relative rotations, point by point.
"""

import numpy as np


def dynamic(a):
    """Return (raw log RMS, radial log RMS) for adjacent 10 Hz increments.

    ``a`` has shape (n, 3), n >= 2.  Raw increments are Euclidean distances;
    radial increments are absolute changes in distance from the origin.  Each
    RMS is floored at 1e-12 before taking its natural logarithm.
    """
    a = np.asarray(a, dtype=float)
    if a.ndim != 2 or a.shape[1] != 3 or a.shape[0] < 2:
        raise ValueError("a must have shape (n, 3), n >= 2")
    d = 10.0 * np.diff(a, axis=0)
    raw_rms = np.sqrt(np.mean(np.sum(d * d, axis=1)))
    r = np.linalg.norm(a, axis=1)
    radial_rms = np.sqrt(np.mean((10.0 * np.abs(np.diff(r))) ** 2))
    return (float(np.log(max(raw_rms, 1e-12))),
            float(np.log(max(radial_rms, 1e-12))))


def _groups(dates, joint):
    """Return group labels, preserving the requested 0..3 date semantics."""
    dates = np.asarray(dates)
    if dates.ndim != 1 or not np.issubdtype(dates.dtype, np.integer):
        raise ValueError("dates must be a one-dimensional integer vector")
    if np.any((dates < 0) | (dates > 3)):
        raise ValueError("dates must contain integers in 0..3")
    return np.where(joint & ((dates == 2) | (dates == 3)), 23, dates)


def _weights(dates, groups, keep):
    """Equal group, then date, then row weights over the selected training set."""
    idx = np.flatnonzero(keep)
    if idx.size == 0:
        raise ValueError("a crossfit fold has no training rows")
    present_groups = np.unique(groups[idx])
    w = np.zeros(dates.size, dtype=float)
    ng = len(present_groups)
    for g in present_groups:
        gi = idx[groups[idx] == g]
        present_dates = np.unique(dates[gi])
        for day in present_dates:
            di = gi[dates[gi] == day]
            w[di] = 1.0 / ng / len(present_dates) / len(di)
    # This is exact up to floating point roundoff and makes the contract clear.
    w *= 1.0 / w.sum()
    return w


def _fit_predict(xtr, ytr, wtr, xte):
    """Weighted ridge with an unpenalized intercept, using augmented LS."""
    mu = np.sum(wtr[:, None] * xtr, axis=0)
    sd = np.sqrt(np.sum(wtr[:, None] * (xtr - mu) ** 2, axis=0))
    scale = np.where(np.ptp(xtr, axis=0) > 0.0, sd, 1.0)
    ztr = (xtr - mu) / scale
    zte = (xte - mu) / scale
    # sqrt(w) turns ordinary least squares into the specified weighted loss.
    design = np.column_stack((np.ones(len(ztr)), ztr))
    aug = np.vstack((np.sqrt(wtr)[:, None] * design,
                     np.column_stack((np.zeros(xtr.shape[1]),
                                      np.sqrt(0.01) * np.eye(xtr.shape[1])))))
    rhs = np.concatenate((np.sqrt(wtr) * ytr, np.zeros(xtr.shape[1])))
    beta, *_ = np.linalg.lstsq(aug, rhs, rcond=None)
    return np.column_stack((np.ones(len(zte)), zte)) @ beta


def oof(x, y, dates, joint=False):
    """Return leave-one-date (or joint 2+3) ridge predictions in input order.

    Training weights give equal mass to each available group, equal mass to
    dates within a group, and equal mass to rows within a date.  Standardizing
    predictors and fitting the ridge use training rows only.  The intercept is
    unpenalized; slopes have penalty 0.01.  No held-out outcome enters a fit.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    dates = np.asarray(dates)
    if x.ndim != 2 or y.ndim != 1 or dates.ndim != 1:
        raise ValueError("x must be 2-D and y/dates must be 1-D")
    if len(x) != len(y) or len(y) != len(dates) or len(x) == 0:
        raise ValueError("x, y, dates must have equal nonzero length")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        raise ValueError("x and y must be finite")
    groups = _groups(dates, bool(joint))
    unique = np.unique(groups)
    if len(unique) < 2:
        raise ValueError("crossfit requires at least two present dates/groups")
    out = np.empty(len(y), dtype=float)
    for held in unique:
        test = groups == held
        train = ~test
        w = _weights(dates, groups, train)
        out[test] = _fit_predict(x[train], y[train], w[train], x[test])
    return out


def _rotation_witness_check():
    """Check the bound with an explicit 2-D rotation witness."""
    u = np.array([3.0, 4.0, 0.0])
    v = np.array([0.0, 2.0, 0.0])
    # Rotate u onto v's direction; this is an explicit orthogonal matrix.
    ru = np.array([0.0, 5.0, 0.0])
    assert np.isclose(np.linalg.norm(ru - v), abs(np.linalg.norm(u) - np.linalg.norm(v)))
    assert np.linalg.norm(ru - v) <= np.linalg.norm(u - v) + 1e-12


if __name__ == "__main__":
    _rotation_witness_check()
    t = np.arange(5.0)
    pitched = np.column_stack((np.cos(t), np.sin(t), np.zeros_like(t)))
    radial = np.column_stack((np.arange(5.0), np.zeros(5), np.zeros(5)))
    translated = np.column_stack((np.arange(5.0), np.arange(5.0) ** 2, np.zeros(5)))
    assert dynamic(pitched)[1] == np.log(1e-12)
    assert dynamic(radial)[1] > np.log(1e-12)
    assert dynamic(translated)[1] > np.log(1e-12)

    x = np.array([[0.0], [1.0], [2.0], [3.0], [4.0], [5.0]])
    dates = np.array([0, 0, 1, 1, 2, 3], dtype=int)
    y = np.array([0.0, 1.0, 4.0, 9.0, 16.0, 25.0])
    p = oof(x, y, dates)
    y2 = y.copy()
    y2[dates == 1] += 1000.0
    p2 = oof(x, y2, dates)
    assert np.allclose(p[dates == 1], p2[dates == 1])
    pj = oof(x, y, dates, joint=True)
    assert np.all(np.isfinite(p)) and np.all(np.isfinite(pj))
    print("fl49-audit: dynamic, rotation, and OOF self-checks passed")
