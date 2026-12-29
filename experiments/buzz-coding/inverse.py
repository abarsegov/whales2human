"""Independent causal ridge verifier using inverse rank-one updates."""
import numpy as np


def forecasts(X, y, mark, u, v, k, transport=False):
    """Predict each error using only preceding rows; ridge strength is 10."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    if X.ndim != 2 or X.shape[1] != 3 or y.shape != (len(X),):
        raise ValueError("Expected X of shape (n,3) and y of shape (n,)")
    if k not in (1, 2) or not np.all(X[:, 0] == 1):
        raise ValueError("k must be 1 or 2 and first column must be one")
    if not np.isfinite(X).all() or not np.isfinite(y).all():
        raise ValueError("Inputs must be finite")
    if not np.isfinite([u, v]).all():
        raise ValueError("Recoding parameters must be finite")
    if mark is None:
        design = X
        inverse = np.eye(3) / 10.0
    else:
        mark = np.asarray(mark, dtype=float)
        if mark.shape != (len(X),) or not np.isin(mark, [0, 1]).all():
            raise ValueError("mark must be a length-n binary vector")
        design = np.column_stack((X, mark - u - v * X[:, k]))
        inverse = np.eye(4) / 10.0
        if transport:
            # Raw coefficients = T @ recoded coefficients.  T^{-1}
            # has +u and +v in its final column; no matrix solve is used.
            inverse_transform = np.eye(4)
            inverse_transform[0, 3] = u
            inverse_transform[k, 3] = v
            inverse = inverse_transform @ inverse_transform.T / 10.0
    rhs = np.zeros(design.shape[1])
    result = np.empty(len(X))
    for i, row in enumerate(design):
        result[i] = row @ (inverse @ rhs)
        projected = inverse @ row
        inverse -= np.outer(projected, projected) / (1.0 + row @ projected)
        rhs += row * y[i]
    return result


def _prefix_reference(X, y, mark, u, v, k, transport):
    """Separate stacked-prefix least-squares implementation for tests only."""
    design = X if mark is None else np.column_stack((X, mark - u - v * X[:, k]))
    penalty = np.eye(design.shape[1])
    if transport and mark is not None:
        penalty[0, 3] = -u
        penalty[k, 3] = -v
    result = np.empty(len(y))
    for i in range(len(y)):
        stacked = np.vstack((design[:i], np.sqrt(10.0) * penalty))
        target = np.concatenate((y[:i], np.zeros(design.shape[1])))
        coefficients = np.linalg.lstsq(stacked, target, rcond=None)[0]
        result[i] = design[i] @ coefficients
    return result


def self_test():
    rng = np.random.default_rng(240319)
    cases = [
        np.column_stack((np.ones(64), rng.normal(size=(64, 2)))),
        np.ones((19, 3)),
        np.column_stack((np.ones(23), np.zeros((23, 2)))),
        np.column_stack((np.ones(31), np.tile(np.arange(31)[:, None] / 31, (1, 2)))),
        np.empty((0, 3)),
    ]
    for X in cases:
        n = len(X)
        y = rng.normal(size=n)
        for mark in (None, np.zeros(n), np.ones(n), rng.integers(0, 2, n)):
            for k in (1, 2):
                raw = forecasts(X, y, mark, 0, 0, k)
                for u, v in ((0, 0), (0.4, -1.7), (-3, 2), (12, -7)):
                    for transport in (False, True):
                        got = forecasts(X, y, mark, u, v, k, transport)
                        expected = _prefix_reference(X, y, mark, u, v, k, transport)
                        np.testing.assert_allclose(got, expected, atol=2e-10, rtol=2e-10)
                        if transport:
                            np.testing.assert_allclose(got, raw, atol=2e-10, rtol=2e-10)
                        if n:
                            cut = n // 2
                            changed = y.copy()
                            changed[cut:] += rng.normal(size=n - cut) * 100
                            after = forecasts(X, changed, mark, u, v, k, transport)
                            np.testing.assert_array_equal(got[:cut + 1], after[:cut + 1])
                            assert got[0] == 0
    print("fl40-check: prefix least-squares, transported penalty, singular cases, and causality passed")


if __name__ == "__main__":
    self_test()
