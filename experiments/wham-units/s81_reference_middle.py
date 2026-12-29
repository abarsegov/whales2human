"""Independent S81 geometry reference; run directly for bounded self-tests."""
from itertools import combinations, permutations
import numpy as np

_N = 30
_EPS = 1e-10
_TRIPLES = np.array(list(combinations(range(_N), 3)), dtype=np.int64)
_FOURS = np.array(list(combinations(range(_N), 4)), dtype=np.int64)
_TRIPLE_ID = {tuple(t): i for i, t in enumerate(_TRIPLES.tolist())}
_LOCAL_TRIPLES = tuple(combinations(range(4), 3))
_LOOKUP = np.array([
    [_TRIPLE_ID[tuple(q[j] for j in t)] for t in _LOCAL_TRIPLES]
    for q in _FOURS.tolist()
], dtype=np.int64)
_POWERS = np.array([1, 4, 16, 64], dtype=np.int64)


def _compatible_codes():
    codes = set()
    for order in permutations(range(4)):
        rank = {point: i for i, point in enumerate(order)}
        pattern = []
        for triple in _LOCAL_TRIPLES:
            pattern.append(next(
                point for point in triple
                if sum(rank[other] < rank[point] for other in triple) == 1
            ))
        codes.add(sum(value * (4 ** i) for i, value in enumerate(pattern)))
    table = np.zeros(256, dtype=bool)
    table[list(codes)] = True
    return table


_COMPATIBLE = _compatible_codes()


def farthest(g):
    """Return global vertex opposite each strict longest reconstructed edge."""
    matrix = np.asarray(g, dtype=np.float64)
    if matrix.shape != (_N, _N) or not np.isfinite(matrix).all():
        raise ValueError('g must be a finite 30 by 30 matrix')
    if not np.allclose(matrix, matrix.T, rtol=0, atol=1e-12):
        raise ValueError('g must be symmetric')
    if not np.allclose(matrix.sum(axis=0), 0, rtol=0, atol=1e-10):
        raise ValueError('g must be centered')
    if not np.isclose(np.linalg.norm(matrix, 'fro'), 1, rtol=0, atol=1e-10):
        raise ValueError('g must have unit Frobenius norm')
    values, vectors = np.linalg.eigh(matrix)
    if values.min() < -1e-10:
        raise ValueError('g must be positive semidefinite')
    points = vectors * np.sqrt(np.maximum(values, 0))[None, :]
    a, b, c = (points[_TRIPLES[:, j]] for j in range(3))
    ab = np.sum((a - b) ** 2, axis=1)
    ac = np.sum((a - c) ** 2, axis=1)
    bc = np.sum((b - c) ** 2, axis=1)
    result = np.full(len(_TRIPLES), -1, dtype=np.int64)
    for longest, other1, other2, remaining in (
        (ab, ac, bc, 2), (ac, ab, bc, 1), (bc, ab, ac, 0)
    ):
        mask = ((longest - other1) > _EPS) & ((longest - other2) > _EPS)
        result[mask] = _TRIPLES[mask, remaining]
    return result


def quartets(middle):
    """Count resolved quartets and those compatible with one linear order."""
    arr = np.asarray(middle)
    if arr.shape != (4060,):
        raise ValueError('middle must have shape (4060,)')
    if not np.issubdtype(arr.dtype, np.integer):
        raise ValueError('middle must contain integers')
    valid = (arr == -1) | np.any(arr[:, None] == _TRIPLES, axis=1)
    if not valid.all():
        raise ValueError('each middle must be -1 or a member of its own triple')
    selected = arr[_LOOKUP]
    resolved = np.all(selected != -1, axis=1)
    # Global indices are increasing in each quartet. Count smaller members
    # to obtain its local index, independently of triple enumeration.
    local = np.sum(_FOURS[:, None, :] < selected[:, :, None], axis=2)
    codes = local @ _POWERS
    coherent = resolved & _COMPATIBLE[codes]
    return int(np.count_nonzero(resolved)), int(np.count_nonzero(coherent))


def _gram(points):
    points = np.asarray(points, dtype=np.float64)
    points = points - points.mean(axis=0)
    gram = points @ points.T
    return gram / np.linalg.norm(gram, 'fro')


def _self_test():
    assert np.count_nonzero(_COMPATIBLE) == 12
    # Permuted nonuniform line: its geometric middle is known from coordinates.
    order = (np.arange(30) * 7) % 30
    x = (order.astype(float) + 1) ** 1.3
    line = farthest(_gram(x[:, None]))
    expected = np.array([
        sorted(t, key=lambda i: x[i])[1] for t in _TRIPLES.tolist()
    ], dtype=np.int64)
    assert np.array_equal(line, expected)
    assert quartets(line) == (27405, 27405)
    # Regular simplex has equal edge lengths after reconstruction.
    assert np.all(farthest(_gram(np.eye(30))) == -1)
    # Non-line geometry checked against scalar direct distances of source points.
    theta = np.arange(30) * 0.47
    points = np.column_stack((np.cos(theta), np.sin(theta), theta * 0.03))
    centered = points - points.mean(axis=0)
    scale = np.linalg.norm(centered @ centered.T, 'fro')
    direct = []
    for a, b, c in _TRIPLES.tolist():
        edges = [((points[a] - points[b]) ** 2).sum() / scale,
                 ((points[a] - points[c]) ** 2).sum() / scale,
                 ((points[b] - points[c]) ** 2).sum() / scale]
        ranked = sorted(range(3), key=edges.__getitem__)
        direct.append((c, b, a)[ranked[-1]]
                      if edges[ranked[-1]] - edges[ranked[-2]] > _EPS else -1)
    assert np.array_equal(farthest(_gram(points)), direct)
    missing = np.full(4060, -1, dtype=np.int64)
    assert quartets(missing) == (0, 0)
    indices = _LOOKUP[0]
    missing[indices] = [1, 1, 2, 2]
    assert quartets(missing) == (1, 1)
    missing[indices] = [0, 0, 0, 1]
    assert quartets(missing) == (1, 0)
    for invalid in (np.zeros(5, dtype=int), np.zeros(4060),
                    np.full(4060, 30, dtype=int)):
        try:
            quartets(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid middle was accepted')
    assert line.shape == (4060,) and np.issubdtype(line.dtype, np.signedinteger)
    print('S81 reference self-tests: PASS')


if __name__ == '__main__':
    _self_test()
