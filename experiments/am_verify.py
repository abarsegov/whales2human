"""Independent numerical checks for cell-residualized harmonic contrasts."""

import numpy as np


def residual(z, w, cells):
    """Project three contrast columns onto each cell's left nullspace."""
    z = np.asarray(z, dtype=np.complex128)
    w = np.asarray(w, dtype=np.complex128)
    if z.ndim != 1 or w.ndim != 1 or z.shape != w.shape:
        raise ValueError("z and w must be one-dimensional and equally sized")
    if not np.all(np.isfinite(z)) or not np.all(np.isfinite(w)) or np.any(z == 0):
        raise ValueError("coefficients must be finite and z must be nonzero")
    cells = list(cells)
    if len(cells) != len(z):
        raise ValueError("one cell identifier is required per observation")
    groups = {}
    for i, cell in enumerate(cells):
        groups.setdefault(cell, []).append(i)

    phase = np.angle(z)
    normal = np.column_stack((-np.sin(phase), np.cos(phase)))
    data = np.column_stack((np.abs(z)[:, None] * normal,
                            normal[:, 0] * w.real + normal[:, 1] * w.imag))
    out = np.zeros((len(z), 3), dtype=np.float64)
    for indices in groups.values():
        n = normal[indices]
        u, singular, _ = np.linalg.svd(n, full_matrices=True)
        rank = int(np.sum(singular > 1e-12 * singular[0])) if singular.size else 0
        null = u[:, rank:]
        out[indices] = null @ (null.T @ data[indices])
    return out


def fit(x, y, wt):
    """Weighted least squares in the Euclidean ball of radius 0.5."""
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    wt = np.asarray(wt, dtype=np.float64)
    if x.ndim != 2 or x.shape[1] != 2 or y.shape != (len(x),) or wt.shape != y.shape:
        raise ValueError("expected x of shape (N, 2), y and wt of shape (N,)")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)) or not np.all(np.isfinite(wt)) or np.any(wt <= 0):
        raise ValueError("inputs must be finite and weights strictly positive")
    gram = x.T @ (wt[:, None] * x)
    rhs = x.T @ (wt * y)
    values, vectors = np.linalg.eigh(gram)
    values = np.maximum(values, 0.0)
    b = vectors.T @ rhs
    # SVD of the weighted design establishes numerical rank without squaring
    # its condition number. The pseudoinverse supplies the minimum-norm tie.
    s = np.linalg.svd(np.sqrt(wt)[:, None] * x, compute_uv=False)
    threshold = (1e-12 * s[0]) ** 2 if s.size else 0.0
    coeff = np.zeros(2)
    np.divide(b, values, out=coeff, where=values > threshold)
    if np.linalg.norm(coeff) <= 0.5:
        return vectors @ coeff
    lo = 0.0
    hi = max(float(np.linalg.norm(b)) / 0.5, float(values[-1]), 1e-300)
    while np.linalg.norm(b / (values + hi)) > 0.5:
        hi *= 2.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if np.linalg.norm(b / (values + mid)) > 0.5:
            lo = mid
        else:
            hi = mid
    return vectors @ (b / (values + hi))


def _test():
    theta = np.array([0., .5, 1.3, 2.1, .4, .4, .4, 2.])
    z = np.array([1., 2., 3., 1.5, 1., 2., 4., 1.]) * np.exp(1j * theta)
    cells = ['a'] * 4 + ['b'] * 3 + ['c']
    beta = np.array([.2, -.1])
    w = np.abs(z) * complex(*beta)
    movement = np.array([2 - 1j] * 4 + [-3 + .7j] * 3 + [9j])
    r = residual(z, w + movement, cells)
    assert np.allclose(r, residual(z, w, cells), atol=1e-12)
    assert np.allclose(r[:, 2], r[:, :2] @ beta, atol=1e-12)
    assert np.allclose(fit(r[:, :2], r[:, 2], np.ones(len(z))), beta, atol=1e-11)
    assert np.allclose(r[-1], 0, atol=1e-14)
    assert np.allclose(r[4:7, :2].T @ np.ones(3), 0, atol=1e-12)
    x = np.array([[1., 0.], [2., 0.]])
    assert np.allclose(fit(x, x @ [.3, 7.], np.ones(2)), [.3, 0.])
    assert np.allclose(fit(np.eye(2), [3., 4.], [1., 1.]), [.3, .4])
    assert np.allclose(fit(np.zeros((2, 2)), [1., 2.], [1., 2.]), [0., 0.])
    print('am_verify: synthetic checks passed')


if __name__ == '__main__':
    _test()
