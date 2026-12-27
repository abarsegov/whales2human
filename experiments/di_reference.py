"""Independent point-estimate check for DI-03; no input loading or resampling."""
import numpy as np


def _weights(panel, dates):
    rec = np.asarray(panel['rec'])
    day = np.asarray(panel['date'])
    weight = np.empty(len(rec), dtype=float)
    recordings = np.unique(rec)
    for recording in recordings:
        mask = rec == recording
        if dates:
            days = np.unique(day[mask])
            if len(days) != 1:
                raise ValueError('A recording crosses date groups')
            count = len(np.unique(rec[day == days[0]]))
            mass = 1.0 / (len(np.unique(day)) * count)
        else:
            mass = 1.0 / len(recordings)
        weight[mask] = mass / mask.sum()
    return weight / weight.sum()


def _design(panel):
    own = np.asarray(panel['own'], dtype=float)
    history = np.column_stack([own, panel['rate'], panel['slope'], panel['prior'],
                               np.asarray(panel['earlier']) - own])
    gap = np.asarray(panel['current'], dtype=float) - own
    target = np.asarray(panel['future'], dtype=float) - own
    return history, gap, target


def _ridge(x, y, new, w):
    mean = w @ x
    scale = np.sqrt(w @ ((x - mean) ** 2))
    scale = np.where(scale < 1e-10, 1.0, scale)
    z = (x - mean) / scale
    znew = (new - mean) / scale
    target_mean = w @ y
    # Augmented least squares, with no penalty on the intercept.
    matrix = np.vstack([z * np.sqrt(w)[:, None], 0.1 * np.eye(x.shape[1])])
    rhs = np.r_[(y - target_mean) * np.sqrt(w), np.zeros(x.shape[1])]
    coef = np.linalg.lstsq(matrix, rhs, rcond=None)[0]
    return target_mean + znew @ coef


def _residual(x, gap, new, new_gap, w):
    # Weighted covariance eigendecomposition, independently of a WLS solve.
    mean = w @ x
    gap_mean = w @ gap
    scale = np.sqrt(w @ ((x - mean) ** 2))
    scale = np.where(scale < 1e-10, 1.0, scale)
    z = (x - mean) / scale
    covariance = (z.T * w) @ z
    eigenvalues, vectors = np.linalg.eigh(covariance)
    threshold = max(eigenvalues.max(), 0.0) * max(z.shape) * np.finfo(float).eps
    inverse = np.zeros_like(eigenvalues)
    inverse[eigenvalues > threshold] = 1.0 / eigenvalues[eigenvalues > threshold]
    coefficients = vectors @ (inverse * (vectors.T @ (z.T @ (w * (gap - gap_mean)))))
    return (gap - gap_mean - z @ coefficients,
            new_gap - gap_mean - ((new - mean) / scale) @ coefficients)


def reference(a, b):
    """Return percent MSE savings for each training/scoring weight combination."""
    x, gap, y = _design(a)
    test, test_gap, actual = _design(b)
    out = {'raw': {}, 'orth': {}}
    for train in 'DF':
        w = _weights(a, train == 'D')
        baseline = _ridge(x, y, test, w)
        raw = _ridge(np.column_stack((x, gap)), y, np.column_stack((test, test_gap)), w)
        r, rtest = _residual(x, gap, test, test_gap, w)
        if np.sqrt(w @ (r * r)) < 1e-10:
            orth = baseline
        else:
            orth = _ridge(np.column_stack((x, r)), y, np.column_stack((test, rtest)), w)
        for scoring in 'DF':
            t = _weights(b, scoring == 'D')
            loss = t @ ((actual - baseline) ** 2)
            for label, prediction in [('raw', raw), ('orth', orth)]:
                out[label][train + scoring] = float(100.0 * (1.0 - (t @ ((actual - prediction) ** 2)) / loss))
    return out
