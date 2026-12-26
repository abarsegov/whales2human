"""Exact construction of affine-drift-resistant pairwise weights."""

from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from statistics import covariance


@lru_cache(maxsize=None)
def _weights(n, mode):
    if n < 2 or mode not in ("full", "weak"):
        raise ValueError("n must be at least 2 and mode must be full or weak")
    edges = list(combinations(range(n), 2))
    rows = [[Fraction(i == k or j == k) for i, j in edges] for k in range(n)]
    if mode == "full":
        rows.extend([[Fraction(j if i == k else i if j == k else 0)
                      for i, j in edges] for k in range(n)])
    else:
        rows.append([Fraction(i * j) for i, j in edges])

    def dot(a, b):
        return sum((x * y for x, y in zip(a, b)), Fraction())

    basis = []
    for row in rows:
        residual = row[:]
        for b in basis:
            factor = dot(residual, b) / dot(b, b)
            residual = [x - factor * y for x, y in zip(residual, b)]
        if any(residual):
            basis.append(residual)
    projected = [Fraction(j == i + 1) for i, j in edges]
    for b in basis:
        factor = dot(projected, b) / dot(b, b)
        projected = [x - factor * y for x, y in zip(projected, b)]
    if not any(projected):
        return None
    scale = sum((x for x, (i, j) in zip(projected, edges) if j == i + 1), Fraction())
    assert scale > 0
    projected = [x / scale for x in projected]
    assert all(dot(row, projected) == 0 for row in rows)
    assert all(x >= 0 for x, (i, j) in zip(projected, edges) if j == i + 1)
    return tuple(float(x) for x in projected)


def weights(n, mode):
    """Return normalized weights in combinations order, or None for zero projection."""
    result = _weights(n, mode)
    return None if result is None else list(result)


def score(rows, mode):
    """Compute weighted sample covariance of columns of log-gap observations."""
    rows = list(rows)
    if len(rows) < 2:
        raise ValueError("at least two rows are required")
    n = len(rows[0])
    if any(len(row) != n for row in rows):
        raise ValueError("rows must have equal length")
    w = weights(n, mode)
    if w is None:
        return None
    columns = list(zip(*rows))
    return sum(weight * covariance(columns[i], columns[j])
               for weight, (i, j) in zip(w, combinations(range(n), 2)))


if __name__ == "__main__":
    from math import isclose

    assert weights(4, "full") is None
    for n in range(4, 10):
        for mode in ("weak", "full"):
            w = weights(n, mode)
            if mode == "full" and n == 4:
                assert w is None
                continue
            assert w is not None
            rows = [[((r + 2) * (i + 3) ** 2 + r * i ** 3) % 17 / 7
                     for i in range(n)] for r in range(7)]
            if mode == "full":
                shifted = [[x + (r - 2) * 0.7 + (r * r - 4) * 0.2 * i
                            for i, x in enumerate(row)] for r, row in enumerate(rows)]
                assert isclose(score(rows, mode), score(shifted, mode), abs_tol=1e-10)
    slope = [[(r - 2) * i for i in range(4)] for r in range(6)]
    assert isclose(score(slope, "weak"), 0.0, abs_tol=1e-10)
    print("Synthetic checks passed for n=4..9")
