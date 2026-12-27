"""Enumeration-based verifier for expected earlier-observation squared loss."""

import numpy as np


def _expanded(x, earlier):
    x = np.asarray(x, dtype=float)
    if x.ndim != 2 or len(earlier) != x.shape[0]:
        raise ValueError("x and earlier must contain the same number of rows")
    pools = [np.asarray(pool, dtype=float) for pool in earlier]
    if any(pool.ndim != 1 or pool.size == 0 for pool in pools):
        raise ValueError("each earlier pool must be a nonempty vector")
    counts = np.fromiter((pool.size for pool in pools), dtype=np.intp, count=len(pools))
    rows = np.repeat(np.arange(x.shape[0]), counts)
    design = np.column_stack((x[rows], np.concatenate(pools)))
    return design, rows, counts


def solve(y, w, x, earlier):
    """Fit the no-intercept model by weighted enumeration of candidate values."""
    design, rows, counts = _expanded(x, earlier)
    y, w = np.asarray(y, dtype=float), np.asarray(w, dtype=float)
    if y.shape != counts.shape or w.shape != counts.shape or np.any(w < 0):
        raise ValueError("y and nonnegative w must have one entry per row")
    scale = np.sqrt(w[rows] / counts[rows])
    return np.linalg.lstsq(design * scale[:, None], y[rows] * scale, rcond=None)[0]


def loss(beta, y, x, earlier):
    """Return the mean squared residual over each row's candidate pool."""
    design, rows, counts = _expanded(x, earlier)
    y = np.asarray(y, dtype=float)
    if y.shape != counts.shape:
        raise ValueError("y must have one entry per row")
    residual = design @ np.asarray(beta, dtype=float) - y[rows]
    return np.bincount(rows, weights=residual ** 2, minlength=len(counts)) / counts


def _test():
    pools = [np.array([1., 1., 3.]), np.array([2.]), np.array([-1., 0.])]
    x = np.array([[1., 2.], [2., -1.], [1., 1.]])
    y = np.array([2., -1., 4.])
    w = np.array([2., 0.5, 3.])
    design, target, weights = [], [], []
    for i, pool in enumerate(pools):
        for value in pool:
            design.append([*x[i], value])
            target.append(y[i])
            weights.append(w[i] / len(pool))
    design, target, weights = map(np.asarray, (design, target, weights))
    expected = np.linalg.lstsq(design * np.sqrt(weights)[:, None],
                               target * np.sqrt(weights), rcond=None)[0]
    beta = solve(y, w, x, pools)
    np.testing.assert_allclose(beta, expected)
    np.testing.assert_allclose(loss(beta, y, x, pools),
                               [np.mean([(np.dot(x[i], beta[:-1]) + beta[-1] * v - y[i]) ** 2
                                         for v in pool]) for i, pool in enumerate(pools)])
    x0 = np.empty((3, 0))
    b0 = solve(y, w, x0, pools)
    assert b0.shape == (1,)
    np.testing.assert_allclose(loss(b0, y, x0, pools),
                               [np.mean([(b0[0] * v - y[i]) ** 2 for v in pool])
                                for i, pool in enumerate(pools)])
    assert np.dot(w, loss(b0, y, x0, pools)) <= np.dot(w, loss(b0 + 0.1, y, x0, pools))


if __name__ == "__main__":
    _test()
    print("erh_verify: enumeration tests passed")
