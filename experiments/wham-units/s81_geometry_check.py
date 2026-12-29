"""Independent centered-subspace reference and synthetic geometry checks."""
import numpy as np


def reference(g):
    if g is None:
        return -3., -3., [], []
    g = np.asarray(g, dtype=float)
    n = len(g)
    # Orthonormal Helmert contrasts span the subspace perpendicular to ones.
    h = np.zeros ( (n, n - 1) )
    for k in range(1, n):
        h[:k, k - 1] = 1 / np.sqrt(k * (k + 1))
        h[k, k - 1] = -k / np.sqrt(k * (k + 1))
    b = h.T @ ((g + g.T) / 2) @ h
    b -= np.eye(n - 1) * (np.trace(g) / (n - 1))
    # SVD singular vectors also diagonalize symmetric B, including negative modes.
    # Resolve equal singular values with a small symmetric Rayleigh eigensolve.
    u, _, _ = np.linalg.svd(b)
    projected = u.T @ b @ u
    eig, rot = np.linalg.eigh((projected + projected.T) / 2)
    v = h @ (u @ rot)
    norm2 = float(eig @ eig)
    if np.sqrt(norm2) <= 1e-10:
        return -3., -3., [], []
    diagonal = (v * v) @ eig
    r = float(n * (n - 2) / (n - 1) * (diagonal @ diagonal) / norm2)
    l = float((n - 1) / (n - 2) * eig[-1] ** 2 / norm2)
    candidate = []
    lead = v[:, -1]
    # The omitted constant direction contributes a zero eigenvalue of C.
    gap = eig[-1] - max(eig[-2], 0.)
    if gap > 1e-8 and np.min(np.abs(lead)) > 1e-10:
        candidate = [int(x) for x in np.where(lead * np.sign(lead[0]) > 0, 1, -1)]
    call = []
    if candidate and r <= .4 and l >= .75 and min(candidate.count(1), candidate.count(-1)) >= .2 * n:
        call = candidate.copy()
    return r, l, candidate, call


def direct(g):
    if g is None:
        return -3., -3., [], []
    n = len(g)
    p = np.eye(n) - np.ones((n, n)) / n
    c = g - p * np.trace(g) / (n - 1)
    norm2 = np.sum(c * c)
    if np.sqrt(norm2) <= 1e-10:
        return -3., -3., [], []
    vals, vec = np.linalg.eigh(c)
    r = n * (n - 2) / (n - 1) * np.sum(np.diag(c) ** 2) / norm2
    l = (n - 1) / (n - 2) * vals[-1] ** 2 / norm2
    candidate = []
    lead = vec[:, -1]
    if vals[-1] - vals[-2] > 1e-8 and np.min(np.abs(lead)) > 1e-10:
        candidate = [int(x) for x in np.where(lead * np.sign(lead[0]) > 0, 1, -1)]
    call = candidate.copy() if candidate and r <= .4 and l >= .75 and min(candidate.count(1), candidate.count(-1)) >= .2 * n else []
    return float(r), float(l), candidate, call


def compare(g):
    a, b = reference(g), direct(g)
    np.testing.assert_allclose(a[:2], b[:2], atol=1e-9, rtol=1e-9)
    assert a[2:] == b[2:], (a, b)
    return a


def gram(x):
    x = np.asarray(x, dtype=float)
    x = x - x.mean(axis=0)
    g = x @ x.T
    return g / np.linalg.norm(g)


def main():
    n = 30
    p = np.eye(n) - np.ones((n, n)) / n
    signs = np.r_[np.ones(15), -np.ones(15)]
    g = gram(signs[:, None])
    r, l, candidate, call = compare(g)
    assert abs(r) < 1e-12 and abs(l - 1) < 1e-12
    assert candidate == signs.astype(int).tolist() == call
    graded = gram(np.arange(-29, 30, 2)[:, None])
    compare(graded)
    theta = 2 * np.pi * np.arange(n) / n
    circle = gram(np.column_stack((np.cos(theta), np.sin(theta))))
    r, l, candidate, call = compare(circle)
    assert abs(r) < 1e-12 and abs(l - 27 / 56) < 1e-12
    assert not candidate and not call
    assert compare(p / np.linalg.norm(p)) == (-3., -3., [], [])
    assert compare(np.zeros((n, n))) == (-3., -3., [], [])
    assert compare(None) == (-3., -3., [], [])
    shifted = g + .3 * p
    shifted /= np.linalg.norm(shifted)
    a = compare(shifted)
    np.testing.assert_allclose(a[:2], reference(g)[:2], atol=1e-12)
    assert a[2:] == reference(g)[2:]
    a = compare(2 * g)
    np.testing.assert_allclose(a[:2], reference(g)[:2], atol=1e-12)
    assert a[2:] == reference(g)[2:]
    rng = np.random.default_rng(77)
    perm = rng.permutation(n)
    compare(g[np.ix_(perm, perm)])
    perturb = gram(rng.normal(size=(n, 5)))
    compare((g + .17 * perturb) / np.linalg.norm(g + .17 * perturb))
    print('PASS: synthetic geometry checks; circle L = 27/56')


if __name__ == '__main__':
    main()
