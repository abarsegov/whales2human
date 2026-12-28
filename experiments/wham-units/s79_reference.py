"""Independent synthetic checks for the signed within-group residual score."""

import numpy as np


def residual(g, candidate, rank, sharp):
    """Return signed within-sign cosine, or -3 when the score is undefined."""
    if g is None or candidate is None or np.size(candidate) == 0:
        return -3.0
    g = np.asarray(g, dtype=float)
    candidate = np.asarray(candidate)
    rank = np.asarray(rank, dtype=float)
    if (g.shape != (30, 30) or candidate.shape != (30,)
            or rank.shape != (30,) or not np.all(np.isin(candidate, [-1, 1]))
            or not np.all(np.isfinite(g)) or not np.all(np.isfinite(rank))):
        return -3.0
    u, singular, _ = np.linalg.svd(g)
    if singular[0] <= 1e-10:
        return -3.0
    axis = u[:, 0]
    signs = np.sign(axis)
    if not (np.array_equal(signs, candidate) or np.array_equal(signs, -candidate)):
        return -3.0
    groups = np.sign(rank)
    if not np.all(np.isin(groups, [-1, 1])):
        return -3.0
    orientation = float(axis @ groups)
    if abs(orientation) <= 1e-10:
        return -3.0
    axis = axis * np.sign(orientation)
    if sharp:
        target = np.tanh(8 * np.pi * rank)
        target = target * np.sqrt((899 / 2700) / np.mean(target ** 2))
    else:
        target = rank.copy()

    def project(values):
        result = values.copy()
        for group in (-1, 1):
            mask = groups == group
            if not np.any(mask):
                return None
            result[mask] -= np.mean(result[mask])
        return result

    a, b = project(axis), project(target)
    if a is None or b is None:
        return -3.0
    denom_a, denom_b = np.linalg.norm(a), np.linalg.norm(b)
    if denom_a <= 1e-10 or denom_b <= 1e-10:
        return -3.0
    return float((a @ b) / (denom_a * denom_b))


def agree(x, y):
    """Count matching signs, allowing the two labels to be interchanged."""
    if x is None or y is None or np.size(x) == 0 or np.size(y) == 0:
        return -1
    x, y = np.asarray(x), np.asarray(y)
    if (x.shape != (30,) or y.shape != (30,)
            or not np.all(np.isin(x, [-1, 1]))
            or not np.all(np.isin(y, [-1, 1]))):
        return -1
    return int((30 + abs(int(x @ y))) // 2)


if __name__ == '__main__':
    rng = np.random.default_rng(7901)
    rank = (np.arange(30) + 0.5) / 15 - 1
    group = np.sign(rank)

    def gram(v):
        v = v / np.linalg.norm(v)
        return np.outer(v, v)

    for sharp in (False, True):
        target = np.tanh(8 * np.pi * rank) if sharp else rank
        g = gram(target)
        assert np.isclose(residual(g, group, rank, sharp), 1.0)
        assert np.isclose(residual(g, -group, rank, sharp), 1.0)
        order = rng.permutation(30)
        assert np.isclose(residual(g[np.ix_(order, order)], group[order],
                                   rank[order], sharp), 1.0)
        # A feature-space orthogonal rotation leaves the Gram matrix unchanged.
        features = np.column_stack((target, np.zeros((30, 2))))
        rotation, _ = np.linalg.qr(rng.normal(size=(3, 3)))
        rotated = features @ rotation
        assert np.isclose(residual(rotated @ rotated.T, group, rank, sharp), 1.0)
    assert residual(gram(group), group, rank, False) == -3.0
    centered_rank = rank.copy()
    for sign in (-1, 1):
        mask = group == sign
        centered_rank[mask] -= centered_rank[mask].mean()
    wrong = group - centered_rank
    assert np.isclose(residual(gram(wrong), group, rank, False), -1.0)
    assert residual(None, group, rank, False) == -3.0
    assert residual(gram(rank), [], rank, False) == -3.0
    bad = group.copy()
    bad[0] *= -1
    assert residual(gram(rank), bad, rank, False) == -3.0
    assert agree(group, group) == agree(group, -group) == 30
    assert agree(group, bad) == 29
    assert agree(None, group) == -1
    print('Synthetic checks passed: rank, sharp, permutation, rotation, null, wrong direction, missing, swapped.')
