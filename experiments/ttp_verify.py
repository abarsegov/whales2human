"""Independent checks for blocked rank moments and leave-date-out ridge."""

from itertools import permutations, product
import numpy as np


def _midranks(values):
    values = np.asarray(values, dtype=float)
    order = np.argsort(values, kind="stable")
    ranks = np.empty(len(values), dtype=float)
    i = 0
    while i < len(values):
        j = i + 1
        while j < len(values) and values[order[j]] == values[order[i]]:
            j += 1
        ranks[order[i:j]] = (i + 1 + j) / 2
        i = j
    return ranks - ranks.mean()


def moments(x, y, blocks):
    """Return observed Spearman and its blocked permutation mean and variance."""
    if len(x) != len(y) or len(x) != len(blocks) or not len(x):
        raise ValueError("inputs must have equal nonzero length")
    if not np.isfinite(np.asarray(x, dtype=float)).all() or not np.isfinite(np.asarray(y, dtype=float)).all():
        raise ValueError("intervals must be finite")
    a, b = _midranks(x), _midranks(y)
    denominator = np.linalg.norm(a) * np.linalg.norm(b)
    if denominator == 0:
        return (float("nan"),) * 3
    groups = {}
    for i, key in enumerate(blocks):
        groups.setdefault(key, []).append(i)
    mean = var = 0.0
    for indices in groups.values():
        u, v = a[indices], b[indices]
        size = len(indices)
        mean += u.sum() * v.sum() / size
        if size > 1:
            var += np.sum((u - u.mean()) ** 2) * np.sum((v - v.mean()) ** 2) / (size - 1)
    return float(a @ b / denominator), float(mean / denominator), float(var / denominator**2)


def held(X, y, dates):
    """Predict each row from all other dates, with training-only scaling."""
    X, y = np.asarray(X, dtype=float), np.asarray(y, dtype=float)
    if X.ndim != 2 or y.shape != (len(X),) or len(dates) != len(X):
        raise ValueError("incompatible input shapes")
    dates = np.asarray(dates)
    out = np.empty(len(y), dtype=float)
    for date in dict.fromkeys(dates.tolist()):
        test = dates == date
        train = ~test
        if not train.any():
            raise ValueError("at least two dates are required")
        mean = X[train].mean(axis=0)
        scale = X[train].std(axis=0)
        scale[scale == 0] = 1.0
        z = (X[train] - mean) / scale
        design = np.column_stack((np.ones(train.sum()), z))
        penalty = np.column_stack((np.zeros(X.shape[1]), np.sqrt(10) * np.eye(X.shape[1])))
        beta = np.linalg.lstsq(np.vstack((design, penalty)), np.r_[y[train], np.zeros(X.shape[1])], rcond=None)[0]
        out[test] = np.column_stack((np.ones(test.sum()), (X[test] - mean) / scale)) @ beta
    return out


if __name__ == "__main__":
    x = [1, 1, 3, 2, 4, 4]
    y = [2, 3, 3, 1, 4, 2]
    blocks = ["a", "a", "a", "b", "b", "c"]
    observed, mean, variance = moments(x, y, blocks)
    samples = []
    for first, second in product(permutations(x[:3]), permutations(x[3:5])):
        samples.append(moments(list(first) + list(second) + x[5:], y, blocks)[0])
    assert np.isclose(observed, np.corrcoef(_midranks(x), _midranks(y))[0, 1])
    assert np.isclose(mean, np.mean(samples)) and np.isclose(variance, np.var(samples))
    assert all(np.isnan(moments([1, 1], [1, 2], [0, 0])))
    X = np.arange(12, dtype=float).reshape(-1, 1)
    dates = ["a"] * 4 + ["b"] * 4 + ["c"] * 4
    y = 3 + 2 * X[:, 0]
    pred = held(X, y, dates)
    for date in set(dates):
        train = np.array([d != date for d in dates])
        test = ~train
        center, std = X[train, 0].mean(), X[train, 0].std()
        z = (X[train, 0] - center) / std
        slope = np.dot(z, y[train] - y[train].mean()) / (np.dot(z, z) + 10)
        expected = y[train].mean() + slope * (X[test, 0] - center) / std
        assert np.allclose(pred[test], expected)
    assert np.allclose(pred, held(np.column_stack((X, np.ones(len(X)))), y, dates))
    print("ttp_verify: synthetic checks passed")