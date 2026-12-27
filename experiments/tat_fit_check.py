"""Independent day-balanced ridge fit and synthetic verification."""

import numpy as np


def check_fit(train_x, train_y, train_day, test_x, test_y, test_day):
    """Return original-unit coefficients, clipped predictions and day-balanced MSE."""
    x = np.asarray(train_x, dtype=float)
    y = np.asarray(train_y, dtype=float)
    days = np.asarray(train_day)
    tx = np.asarray(test_x, dtype=float)
    ty = np.asarray(test_y, dtype=float)
    tdays = np.asarray(test_day)
    _, inverse, counts = np.unique(days, return_inverse=True, return_counts=True)
    weights = 1.0 / counts[inverse]
    mean = np.average(x, axis=0, weights=weights)
    sd = np.sqrt(np.average((x - mean) ** 2, axis=0, weights=weights))
    sd = np.where(sd < 1e-10, 1.0, sd)
    z = (x - mean) / sd
    design = np.column_stack((np.ones(len(y)), z))
    root_w = np.sqrt(weights)
    penalty = np.column_stack((np.zeros(x.shape[1]), np.eye(x.shape[1])))
    augmented_x = np.vstack((design * root_w[:, None], penalty))
    augmented_y = np.concatenate((y * root_w, np.zeros(x.shape[1])))
    fitted = np.linalg.lstsq(augmented_x, augmented_y, rcond=None)[0]
    slopes = fitted[1:] / sd
    coefs = np.concatenate(([fitted[0] - mean @ slopes], slopes))
    prediction = np.clip(coefs[0] + tx @ slopes, 0.0, 20.0)
    _, test_inverse = np.unique(tdays, return_inverse=True)
    errors = (prediction - ty) ** 2
    sums = np.bincount(test_inverse, weights=errors)
    test_counts = np.bincount(test_inverse)
    return coefs, prediction, float(np.mean(sums / test_counts))


def _fixtures():
    x = np.array([[0, 7], [1, 7], [2, 7], [3, 7], [4, 7]], float)
    y = np.array([2, 4, 7, 9, 12], float)
    day = np.array(['a', 'a', 'b', 'b', 'b'])
    tx = np.array([[-100, 7], [1, 7], [100, 7]], float)
    ty = np.array([0, 5, 20], float)
    td = np.array(['u', 'v', 'v'])
    coefs, pred, mse = check_fit(x, y, day, tx, ty, td)
    assert abs(coefs[2]) < 1e-12
    assert pred[0] == 0 and pred[2] == 20
    assert np.isclose(mse, ((pred[0] - ty[0]) ** 2 +
                            np.mean((pred[1:] - ty[1:]) ** 2)) / 2)
    # Replicating every observation of one day preserves each day's total weight.
    replicated = np.array([0, 1, 0, 1, 2, 3, 4])
    repeat = check_fit(x[replicated], y[replicated], day[replicated], tx, ty, td)
    np.testing.assert_allclose(repeat[0], coefs, atol=1e-12)
    np.testing.assert_allclose(repeat[1], pred, atol=1e-12)
    np.testing.assert_allclose(repeat[2], mse, atol=1e-12)
    # A symmetric one-predictor case has standardized slope 4 / (2 + 1).
    c, p, score = check_fit([[-1], [1]], [8, 12], ['a', 'b'],
                            [[-1], [1]], [8, 12], ['a', 'b'])
    np.testing.assert_allclose(c, [10, 4 / 3], atol=1e-12)
    np.testing.assert_allclose(p, [10 - 4 / 3, 10 + 4 / 3], atol=1e-12)
    np.testing.assert_allclose(score, 4 / 9, atol=1e-12)
    print('tat_fit_check: synthetic fixtures passed')


if __name__ == '__main__':
    _fixtures()
