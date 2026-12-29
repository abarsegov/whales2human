import numpy as np


def predict(train_x, train_y, days, test_x):
    """Predict date-weighted, ridge-logistic probabilities for held-out rows."""
    x = np.asarray(train_x, dtype=float)
    y = np.asarray(train_y, dtype=float).reshape(-1)
    d = np.asarray(days).reshape(-1)
    test = np.asarray(test_x, dtype=float)
    if x.ndim != 2 or test.ndim != 2 or test.shape[1] != x.shape[1]:
        raise ValueError("train_x and test_x must be compatible matrices")
    n, p = x.shape
    if not n or len(y) != n or len(d) != n or not np.all((y == 0) | (y == 1)):
        raise ValueError("training rows, binary labels, and dates must match")
    if not np.isfinite(x).all() or not np.isfinite(test).all():
        raise ValueError("features must be finite")
    _, inv, counts = np.unique(d, return_inverse=True, return_counts=True)
    w = 1.0 / counts[inv]
    mean = np.sum(w[:, None] * x, axis=0) / w.sum()
    sd = np.sqrt(np.sum(w[:, None] * (x - mean) ** 2, axis=0) / w.sum())
    sd[sd < 1e-12] = 1.0
    design = np.column_stack((np.ones(n), (x - mean) / sd))
    target = np.column_stack((np.ones(len(test)), (test - mean) / sd))
    penalty = np.column_stack((np.zeros(p), np.eye(p)))
    beta = np.zeros(p + 1)

    def objective(b):
        z = design @ b
        return np.sum(w * (np.logaddexp(0.0, z) - y * z)) + 0.5 * (b[1:] @ b[1:])

    for _ in range(200):
        z = design @ beta
        prob = np.exp(-np.logaddexp(0.0, -z))
        curvature = np.maximum(prob * (1.0 - prob), 1e-15)
        root = np.sqrt(w * curvature)
        # Least-squares form solves the penalized Newton step without an inverse.
        augmented = np.vstack((root[:, None] * design, penalty))
        rhs = np.concatenate((root * (z + (y - prob) / curvature), np.zeros(p)))
        candidate = np.linalg.lstsq(augmented, rhs, rcond=None)[0]
        step = candidate - beta
        old = objective(beta)
        alpha = 1.0
        while alpha > 2.0 ** -40 and objective(beta + alpha * step) > old + 1e-14:
            alpha *= 0.5
        beta += alpha * step
        if np.max(np.abs(alpha * step)) < 1e-11:
            break
    logits = np.clip(target @ beta, -30.0, 30.0)
    return np.exp(-np.logaddexp(0.0, -logits))


def _self_check():
    # Two dates contribute equally despite differing numbers of rows.
    x = np.zeros((5, 1))
    y = np.array([0, 0, 0, 0, 1])
    days = np.array([0, 0, 0, 0, 1])
    assert np.allclose(predict(x, y, days, [[0]]), [0.5], atol=1e-10)
    # Duplicating every observation on a date preserves its total contribution.
    x = np.array([[-1.0], [0.5], [2.0], [1.0]])
    y = np.array([0, 1, 1, 0])
    days = np.array([0, 0, 1, 2])
    test = np.array([[-0.5], [1.5]])
    a = predict(x, y, days, test)
    ix = [0, 1, 0, 1, 2, 3]
    assert np.allclose(a, predict(x[ix], y[ix], days[ix], test), atol=1e-10)
    changed = test.copy()
    changed[1] = 999
    assert np.allclose(a[0], predict(x, y, days, changed)[0], atol=1e-12)
    print("fl69_logit: synthetic checks passed")


if __name__ == "__main__":
    _self_check()
