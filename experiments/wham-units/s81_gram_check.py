"""Synthetic audit of event Gram aggregation; no model or audio required."""

import numpy as np

EPS = 1e-10


def reference(features):
    if len(features) != 4:
        raise ValueError("four feature matrices required")
    arrays = [np.asarray(x) for x in features]
    shape = arrays[0].shape
    if (len(shape) != 2 or shape[0] < 10 or shape[1] < 1
            or any(x.shape != shape or not np.isrealobj(x)
                   or not np.issubdtype(x.dtype, np.number)
                   or not np.isfinite(x).all() for x in arrays)):
        raise ValueError("expected four finite real matrices of identical shape")
    n = shape[0]
    joint = np.concatenate(arrays, axis=0).astype(float)
    block_gram = joint @ joint.T
    center = np.eye(n) - np.ones((n, n)) / n
    blocks = [[center @ block_gram[i*n:(i+1)*n, j*n:(j+1)*n] @ center
               for j in range(4)] for i in range(4)]
    norms = np.array([np.linalg.norm(blocks[i][i], 'fro') for i in range(4)])
    if np.any(norms <= EPS):
        return None, None
    scales = 1 / np.sqrt(norms)
    k = sum(blocks[i][i] * scales[i]**2 for i in range(4)) / 4
    v = sum(blocks[i][j] * scales[i] * scales[j]
            for i in range(4) for j in range(4)) / 16

    def normalize(x):
        norm = np.linalg.norm(x, 'fro')
        return None if norm <= EPS else x / norm

    return normalize(k), normalize(v)


def direct(xs):
    centered = [x - x.mean(axis=0) for x in xs]
    norms = [np.linalg.norm(x @ x.T, 'fro') for x in centered]
    if any(n <= EPS for n in norms):
        return None, None
    scaled = [x / np.sqrt(n) for x, n in zip(centered, norms)]
    k = sum(x @ x.T for x in scaled) / 4
    avg = sum(scaled) / 4
    v = avg @ avg.T
    return tuple(None if np.linalg.norm(x, 'fro') <= EPS
                 else x / np.linalg.norm(x, 'fro') for x in (k, v))


def check_equal(a, b):
    for x, y in zip(a, b):
        assert (x is None) == (y is None)
        if x is not None:
            np.testing.assert_allclose(x, y, atol=1e-10, rtol=1e-10)


if __name__ == '__main__':
    rng = np.random.default_rng(75)
    xs = [rng.normal(size=(24, 5)) + i for i in range(4)]
    check_equal(reference(xs), direct(xs))
    rotation, _ = np.linalg.qr(rng.normal(size=(5, 5)))
    check_equal(reference(xs), reference([x @ rotation for x in xs]))
    check_equal(reference(xs), reference([x * s for x, s in zip(xs, [0.2, 2, 3, 7])]))
    x = rng.normal(size=(24, 5))
    check_equal(reference([x, x, x, x]), direct([x, x, x, x]))
    check_equal(reference([x, -x, x, -x]), direct([x, -x, x, -x]))
    assert reference([x, -x, x, -x])[1] is None
    angles = 2 * np.pi * np.arange(24) / 24
    base = np.column_stack((np.cos(angles), np.sin(angles)))
    quadrature = [base @ np.array([[np.cos(t), -np.sin(t)],
                                    [np.sin(t), np.cos(t)]])
                  for t in (0, np.pi/2, np.pi, 3*np.pi/2)]
    check_equal(reference(quadrature), direct(quadrature))
    assert reference(quadrature)[1] is None
    partial = quadrature[:3] + quadrature[:1]
    k, v = reference(partial)
    check_equal((k, v), direct(partial))
    # A phase-dependent view produces a distinct event geometry.
    varying = [base, base, base, np.column_stack((np.cos(2*angles), np.sin(2*angles)))]
    k, v = reference(varying)
    check_equal((k, v), direct(varying))
    assert np.linalg.norm(k - v, 'fro') > 0.01
    assert reference([x, x, x, np.ones_like(x)]) == (None, None)
    print('PASS')
