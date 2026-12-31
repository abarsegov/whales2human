"""Small, NumPy-only weighted logistic-ridge fit used for FL260 verification."""
import numpy as np


def predict(X, y, w, Z):
    """Fit weighted logistic ridge and return probabilities for rows of Z.

    Columns are centered and scaled with the training weighted population
    moments.  The intercept is unpenalized; standardized slopes have penalty
    0.5 * ||beta||^2.
    """
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float).reshape(-1)
    w = np.asarray(w, dtype=float).reshape(-1)
    Z = np.asarray(Z, dtype=float)
    if X.ndim != 2 or Z.ndim != 2 or Z.shape[1] != X.shape[1]:
        raise ValueError("X and Z must be matrices with matching columns")
    n, d = X.shape
    if y.size != n or w.size != n or not np.all(np.isfinite(X)):
        raise ValueError("bad training shapes or non-finite X")
    if not np.all((y == 0) | (y == 1)) or np.any(w <= 0) or not np.all(np.isfinite(w)):
        raise ValueError("y must be binary and weights positive")
    sw = w.sum()
    if not np.isfinite(sw) or sw <= 0:
        raise ValueError("invalid weights")
    w = w / sw
    mu = np.sum(w[:, None] * X, axis=0)
    sd = np.sqrt(np.sum(w[:, None] * (X - mu) ** 2, axis=0))
    sd[sd <= 1e-12] = 1.0
    Q = (X - mu) / sd
    if not np.all(np.isfinite(Z)):
        raise ValueError("non-finite Z")

    def fg(theta):
        eta = theta[0] + Q @ theta[1:]
        # np.logaddexp is stable even for very large logits.
        loss = np.dot(w, np.logaddexp(0.0, eta) - y * eta)
        loss += 0.5 * np.dot(theta[1:], theta[1:])
        p = np.empty_like(eta)
        pos = eta >= 0
        p[pos] = 1.0 / (1.0 + np.exp(-eta[pos]))
        e = np.exp(eta[~pos])
        p[~pos] = e / (1.0 + e)
        r = w * (p - y)
        g = np.empty(d + 1)
        g[0] = r.sum()
        g[1:] = Q.T @ r + theta[1:]
        return loss, g

    # A neutral start avoids a special case for strongly imbalanced samples.
    t = np.zeros(d + 1)
    H = np.eye(d + 1)
    f, g = fg(t)
    for _ in range(20000):
        if np.max(np.abs(g)) < 5e-9:
            break
        direction = -H @ g
        if not np.all(np.isfinite(direction)) or np.dot(direction, g) >= 0:
            H = np.eye(d + 1)
            direction = -g
        gd = np.dot(g, direction)
        step = 1.0
        while step > 1e-15:
            trial = t + step * direction
            f2, g2 = fg(trial)
            if np.isfinite(f2) and f2 <= f + 1e-4 * step * gd:
                break
            step *= 0.5
        else:
            raise RuntimeError("line search failed")
        s = trial - t
        oldg = g
        t, f, g = trial, f2, g2
        q = g - oldg
        sy = np.dot(s, q)
        if sy > 1e-12 * np.linalg.norm(s) * np.linalg.norm(q):
            rho = 1.0 / sy
            I = np.eye(d + 1)
            H = (I - rho * np.outer(s, q)) @ H @ (I - rho * np.outer(q, s)) + rho * np.outer(s, s)
            if not np.all(np.isfinite(H)):
                H = np.eye(d + 1)
    else:
        raise RuntimeError("optimizer iteration limit")
    if np.max(np.abs(g)) >= 5e-9:
        raise RuntimeError("optimizer gradient tolerance not reached")
    return 1.0 / (1.0 + np.exp(-(t[0] + ((Z - mu) / sd) @ t[1:])))


def _tests():
    rng = np.random.default_rng(260)
    X = np.column_stack((np.linspace(-2, 2, 31), np.ones(31)))
    y = (X[:, 0] > 0.2).astype(float)
    w = np.linspace(1, 2, len(y)); w /= w.sum()
    p = predict(X, y, w, X[:5])
    assert p.shape == (5,) and np.all((p > 0) & (p < 1))
    X2 = np.column_stack((3 * X[:, 0] + 7, 5 * X[:, 1] - 2))
    Z2 = np.column_stack((3 * X[:5, 0] + 7, 5 * X[:5, 1] - 2))
    assert np.max(np.abs(p - predict(X2, y, w, Z2))) < 2e-8
    X3 = rng.normal(size=(80, 2)); yy = (X3[:, 0] - .7 * X3[:, 1] > .1).astype(float)
    pp = predict(X3, yy, np.ones(80), X3[:3]); assert np.all((pp > 0) & (pp < 1))
    print("fl260_fit: synthetic intercept/constant, simple, and transformed-column tests passed")


if __name__ == "__main__":
    _tests()
