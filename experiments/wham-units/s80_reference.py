import itertools
import numpy as np

TRIPLES = np.array(list(itertools.combinations(range(30), 3)), dtype=int)


def coordinate(g, candidate):
    candidate = np.asarray(candidate)
    if g is None or candidate.size == 0:
        return np.empty(0)
    u, _, _ = np.linalg.svd(np.asarray(g), full_matrices=False)
    axis = u[:, 0]
    if axis[0] < 0:
        axis = -axis
    assert axis[0] > 0 and np.array_equal(np.sign(axis), candidate)
    return axis


def middles(values):
    values = np.asarray(values)
    if values.size == 0:
        return np.full(len(TRIPLES), -1, dtype=int)
    if values.shape != (30,):
        raise ValueError('expected 30 values')
    v = values[TRIPLES]
    distances = np.abs(v[:, :, None] - v[:, None, :])
    tied = ((distances[:, 0, 1] <= 1e-10) |
            (distances[:, 0, 2] <= 1e-10) |
            (distances[:, 1, 2] <= 1e-10))
    # For three distinct points the middle has the smallest total distance.
    local = np.argmin(distances.sum(axis=2), axis=1)
    result = TRIPLES[np.arange(len(TRIPLES)), local].copy()
    result[tied] = -1
    return result


def counts(values, rank):
    rank = np.asarray(rank)
    if rank.shape != (30,):
        raise ValueError('expected 30 ranks')
    actual = middles(values)
    expected = middles(rank)
    signs = rank[TRIPLES] > 0
    mixed = np.any(signs, axis=1) & ~np.all(signs, axis=1)
    correct = (actual == expected) & (actual >= 0)
    return (int(correct.sum()), int((correct & mixed).sum()),
            int((correct & ~mixed).sum()), int((actual < 0).sum()))


def agreement(v, w, identity0, identity1):
    v, w = np.asarray(v), np.asarray(w)
    if v.size == 0 or w.size == 0:
        return -1
    identities = [np.asarray(identity0), np.asarray(identity1)]
    if any(x.shape != (30,) or not np.array_equal(np.sort(x), np.arange(30)) for x in identities):
        raise ValueError('identities must be permutations of 0..29')
    a = middles(v[np.argsort(identities[0])])
    b = middles(w[np.argsort(identities[1])])
    return int(((a == b) & (a >= 0) & (b >= 0)).sum())


if __name__ == '__main__':
    rng = np.random.default_rng(42)
    rank = np.linspace(-1, 1, 30)[rng.permutation(30)]
    assert counts(rank, rank) == (4060, 3150, 910, 0)
    assert counts(-rank, rank) == (4060, 3150, 910, 0)
    assert counts(rank ** 3, rank) == (4060, 3150, 910, 0)
    tied = rank.copy()
    tied[0] = tied[1]
    assert counts(tied, rank)[3] == 28
    reversed_within = np.where(rank < 0, -1.1 - rank, 1.1 - rank)
    assert counts(reversed_within, rank) == (910, 0, 910, 0)
    assert counts([], rank) == (0, 0, 0, 4060)
    p = rng.permutation(30)
    q = rng.permutation(30)
    assert agreement(rank[p], rank[q], p, q) == 4060
    assert agreement([], rank, p, q) == -1
    axis = rank / np.linalg.norm(rank)
    if axis[0] < 0:
        axis = -axis
    assert np.allclose(coordinate(np.outer(axis, axis), np.sign(axis)), axis)
    assert coordinate(None, []).size == 0
    print('synthetic self-tests passed')

