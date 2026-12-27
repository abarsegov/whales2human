"""Independent grouped ridge prediction and session aggregation checks."""

import numpy as np


def predict(x, y, group):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    group = np.asarray(group)
    result = np.empty(y.shape, dtype=float)
    for held_out in np.unique(group):
        test = group == held_out
        train_x, train_y = x[~test], y[~test]
        mean = train_x.mean(axis=0)
        scale = train_x.std(axis=0, ddof=0)
        scale[scale == 0] = 1
        z = (train_x - mean) / scale
        design = np.column_stack((np.ones(len(z)), z))
        penalty = np.zeros((x.shape[1], x.shape[1] + 1))
        penalty[:, 1:] = np.sqrt(20) * np.eye(x.shape[1])
        coefficients = np.linalg.lstsq(
            np.vstack((design, penalty)),
            np.concatenate((train_y, np.zeros(x.shape[1]))),
            rcond=None,
        )[0]
        test_design = np.column_stack((np.ones(test.sum()), (x[test] - mean) / scale))
        result[test] = np.maximum(0, test_design @ coefficients)
    return result


def aggregate(values, group, session):
    values = np.asarray(values, dtype=float)
    group = np.asarray(group)
    session = np.asarray(session)
    result = {}
    for current in np.unique(group):
        selected = group == current
        session_means = [values[selected & (session == item)].mean()
                         for item in np.unique(session[selected])]
        result[current] = float(np.mean(session_means))
    return result


if __name__ == "__main__":
    x = np.array([[0, 7], [2, 7], [10, 3], [12, 3]], dtype=float)
    y = np.array([1, 3, 10, 12], dtype=float)
    groups = np.array([0, 0, 1, 1])
    # A two-row training set has standardized x values -1 and 1.
    expected = np.array([11 - 11 / 11, 11 - 9 / 11,
                         2 + 9 / 11, 2 + 11 / 11])
    np.testing.assert_allclose(predict(x, y, groups), expected)
    np.testing.assert_allclose(predict(np.ones((4, 1)), [-3, -1, 2, 4], groups),
                               [3, 3, 0, 0])
    actual = aggregate([1, 3, 10, 2, 4, 8, 14],
                       [0, 0, 0, 1, 1, 1, 1],
                       ['a', 'a', 'b', 'a', 'a', 'a', 'b'])
    assert actual == {0: 6.0, 1: (14 / 3 + 14) / 2}
    print('ps_verify: toy fixtures passed')
