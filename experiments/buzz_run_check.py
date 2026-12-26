"""Independent synthetic checks for date-held-out ridge predictions."""

import numpy as np


def verify(X, y, dates, pred, penalty=0.1):
    """Assert predictions match weighted, date-held-out ridge fits."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    dates = np.asarray(dates)
    pred = np.asarray(pred, dtype=float)
    if X.ndim != 2 or y.shape != (len(X),) or dates.shape != y.shape or pred.shape != y.shape:
        raise ValueError("incompatible input shapes")
    if penalty < 0 or not np.isfinite(penalty):
        raise ValueError("penalty must be finite and nonnegative")
    if not (np.isfinite(X).all() and np.isfinite(y).all() and np.isfinite(pred).all()):
        raise ValueError("inputs must be finite")
    unique = np.unique(dates)
    if len(unique) < 2:
        raise ValueError("at least two dates are required")
    expected = np.empty(len(y))
    for held in unique:
        train = dates != held
        train_dates = dates[train]
        _, inverse, counts = np.unique(train_dates, return_inverse=True, return_counts=True)
        weights = 1.0 / (len(counts) * counts[inverse])
        mean = np.sum(X[train] * weights[:, None], axis=0)
        centered = X[train] - mean
        sd = np.sqrt(np.sum(weights[:, None] * centered ** 2, axis=0))
        sd[sd < 1e-10] = 1.0
        design = np.column_stack((np.ones(train.sum()), centered / sd))
        root_w = np.sqrt(weights)
        regularizer = np.zeros((X.shape[1], X.shape[1] + 1))
        regularizer[:, 1:] = np.sqrt(penalty) * np.eye(X.shape[1])
        coefficients = np.linalg.lstsq(
            np.vstack((design * root_w[:, None], regularizer)),
            np.concatenate((y[train] * root_w, np.zeros(X.shape[1]))),
            rcond=None,
        )[0]
        test_design = np.column_stack((np.ones((~train).sum()), (X[~train] - mean) / sd))
        expected[~train] = test_design @ coefficients
    np.testing.assert_allclose(pred, expected, rtol=0, atol=1e-6)
    return True


def timing(gaps):
    """Mean normalized internal click time, centered at one half."""
    gaps = np.asarray(gaps, dtype=float)
    if gaps.ndim != 1 or len(gaps) < 10 or not np.isfinite(gaps).all() or np.any(gaps < 0) or gaps.sum() <= 0:
        raise ValueError("gaps must be finite, nonnegative, and have positive sum")
    n = len(gaps)
    return float(np.dot(gaps[:-1], np.arange(n - 1, 0, -1)) / ((n - 1) * gaps.sum()) - 0.5)


def fixtures():
    """Exercise uneven dates, constant features, and zero gaps."""
    dates = np.array(['a', 'a', 'b', 'c', 'c', 'c'])
    X = np.column_stack((np.ones(6), np.arange(6, dtype=float)))
    y = np.full(6, 3.0)
    assert verify(X, y, dates, np.full(6, 3.0))
    try:
        verify(X, y, dates, np.zeros(6))
    except AssertionError:
        pass
    else:
        raise AssertionError("incorrect predictions passed")
    gaps = np.array([0, 1, 3, 0, 2, 4, 1, 0, 2, 3, 1], dtype=float)
    expected = np.mean(np.cumsum(gaps)[:-1] / gaps.sum()) - 0.5
    np.testing.assert_allclose(timing(gaps), expected, rtol=0, atol=1e-15)
    np.testing.assert_allclose(timing(np.ones(10)), 0, rtol=0, atol=1e-15)
    return True


if __name__ == '__main__':
    fixtures()
