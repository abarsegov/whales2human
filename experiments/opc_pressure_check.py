"""Independent synthetic checks for centered curvature and weighted ridge."""

import numpy as np


def curve(p, fs):
    p = np.asarray(p, dtype=float)
    if p.ndim != 1 or p.size < 3 or not np.isfinite(fs) or fs <= 0:
        raise ValueError("expected a segment of at least three samples and positive fs")
    t = (np.arange(p.size, dtype=float) - (p.size - 1) / 2.0) / fs
    t2 = t * t
    centered_t2 = t2 - t2.mean()
    speed = np.dot(t, p) / np.dot(t, t)
    acceleration = 2.0 * np.dot(centered_t2, p) / np.dot(centered_t2, centered_t2)
    return float(speed), float(acceleration)


def forecast(train_x, train_y, weight, test_x):
    x = np.asarray(train_x, dtype=float)
    y = np.asarray(train_y, dtype=float)
    w = np.asarray(weight, dtype=float)
    test = np.asarray(test_x, dtype=float)
    if (x.ndim != 2 or test.ndim != 2 or test.shape[1] != x.shape[1]
            or y.shape != (x.shape[0],) or w.shape != y.shape
            or np.any(w < 0) or not np.isfinite(w).all() or w.sum() <= 0):
        raise ValueError("incompatible inputs or invalid weights")
    w = w / w.sum()
    mean = np.sum(w[:, None] * x, axis=0)
    sd = np.sqrt(np.sum(w[:, None] * (x - mean) ** 2, axis=0))
    sd[sd < 1e-12] = 1.0
    z = (x - mean) / sd
    design = np.column_stack((np.ones(x.shape[0]), z))
    penalty = np.column_stack((np.zeros(x.shape[1]), np.sqrt(0.01) * np.eye(x.shape[1])))
    root_w = np.sqrt(w)
    a = np.vstack((root_w[:, None] * design, penalty))
    b = np.concatenate((root_w * y, np.zeros(x.shape[1])))
    coefficients = np.linalg.lstsq(a, b, rcond=None)[0]
    predictions = np.column_stack((np.ones(test.shape[0]), (test - mean) / sd)) @ coefficients
    return np.maximum(predictions, 0.0)


def _test():
    for n in (3, 4, 15, 16):
        fs = 7.5
        t = (np.arange(n) - (n - 1) / 2) / fs
        p = 12.0 - 2.3 * t + 0.5 * 4.7 * t ** 2
        np.testing.assert_allclose(curve(p, fs), (-2.3, 4.7), atol=1e-11)
        np.testing.assert_allclose(curve(p[::-1], fs), (2.3, 4.7), atol=1e-11)
    x = np.array([[0., 2.], [1., 2.], [2., 2.]])
    y = np.array([1., 3., 5.])
    w = np.array([1., 2., 1.])
    test = np.array([[1., 2.], [2., 2.], [-10., 2.]])
    # Weighted variance is 0.5; ridge shrinks the original slope by 1/1.01.
    expected = np.array([3., 3. + 2. / 1.01, 0.])
    np.testing.assert_allclose(forecast(x, y, w, test), expected, atol=1e-12)
    np.testing.assert_allclose(forecast(x, y, 10 * w, test), expected, atol=1e-12)
    print("synthetic tests passed")


if __name__ == "__main__":
    _test()
