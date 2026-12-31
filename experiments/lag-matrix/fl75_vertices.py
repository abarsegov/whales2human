"""Exact vertex enumeration for a small three-output mixture model."""

from fractions import Fraction
from itertools import combinations
from typing import Optional


def _rank_and_pivot_rows(matrix):
    """Return rank and pivot row indices for a matrix (rows x columns)."""
    a = [list(row) for row in matrix]
    if not a:
        return 0, []
    nr, nc = len(a), len(a[0])
    pivots = []
    row = 0
    for col in range(nc):
        pivot = next((r for r in range(row, nr) if a[r][col]), None)
        if pivot is None:
            continue
        a[row], a[pivot] = a[pivot], a[row]
        p = a[row][col]
        a[row] = [v / p for v in a[row]]
        for r in range(nr):
            if r != row and a[r][col]:
                q = a[r][col]
                a[r] = [u - q * v for u, v in zip(a[r], a[row])]
        pivots.append(row)
        row += 1
        if row == nr:
            break
    return row, pivots


def _solve_square(a, b):
    """Solve a nonsingular square Fraction system."""
    n = len(a)
    aug = [list(row) + [rhs] for row, rhs in zip(a, b)]
    for col in range(n):
        pivot = next((r for r in range(col, n) if aug[r][col]), None)
        if pivot is None:
            return None
        aug[col], aug[pivot] = aug[pivot], aug[col]
        p = aug[col][col]
        aug[col] = [v / p for v in aug[col]]
        for r in range(n):
            if r != col and aug[r][col]:
                q = aug[r][col]
                aug[r] = [u - q * v for u, v in zip(aug[r], aug[col])]
    return [aug[i][-1] for i in range(n)]


def extrema(columns, y, nfirst) -> Optional[tuple[Fraction, Fraction]]:
    """Return the exact min/max of ``2*sum(x[:nfirst])`` over feasible x.

    ``x`` is nonnegative, its tail sums to one, and its three-output response
    is proportional to ``y``.  Vertices are enumerated by all supports of size
    at most three; all equations are checked after solving, including zeros in
    ``y`` and rank-degenerate response equations.
    """
    if not isinstance(nfirst, int) or isinstance(nfirst, bool):
        raise ValueError("nfirst must be an integer")
    if nfirst <= 0 or nfirst >= len(columns):
        raise ValueError("nfirst must satisfy 0 < nfirst < len(columns)")
    if len(y) != 3 or y[0] <= 0 or any(not isinstance(v, int) or v < 0 for v in y):
        raise ValueError("y must be three nonnegative integers with y[0] > 0")

    cols = []
    for col in columns:
        if len(col) != 3:
            raise ValueError("each column must have length three")
        c = tuple(v if isinstance(v, Fraction) else Fraction(v) for v in col)
        if any(v < 0 for v in c) or not any(c):
            raise ValueError("columns must be nonnegative and nonzero")
        cols.append(c)

    # A x = b consists of the tail-normalization equation and both
    # proportional-response equations.  This formulation remains exact when
    # one or both response equations are identically zero.
    rows = [
        [Fraction(i >= nfirst) for i in range(len(cols))],
        [Fraction(y[0]) * c[1] - Fraction(y[1]) * c[0] for c in cols],
        [Fraction(y[0]) * c[2] - Fraction(y[2]) * c[0] for c in cols],
    ]
    rhs = [Fraction(1), Fraction(0), Fraction(0)]

    values = []
    for size in range(1, 4):
        for support in combinations(range(len(cols)), size):
            sub = [[row[i] for i in support] for row in rows]
            # A basic feasible point needs linearly independent support
            # columns.  If they are dependent, a bounded feasible point on
            # that face has a smaller-support vertex, which is enumerated too.
            rank = _rank_and_pivot_rows(sub)[0]
            if rank != size:
                continue
            chosen = []
            trial = []
            for r in range(3):
                candidate = trial + [r]
                if _rank_and_pivot_rows([sub[j] for j in candidate])[0] > len(trial):
                    trial = candidate
                    chosen.append(r)
                if len(chosen) == size:
                    break
            sol = _solve_square([sub[r] for r in chosen], [rhs[r] for r in chosen])
            if sol is None or any(v < 0 for v in sol):
                continue
            if any(sum(sub[r][k] * sol[k] for k in range(size)) != rhs[r] for r in range(3)):
                continue
            values.append(2 * sum(sol[k] for k, i in enumerate(support) if i < nfirst))

    if not values:
        return None
    return min(values), max(values)


def _self_test():
    F = Fraction
    identity = [(F(1), F(0), F(0)), (F(0), F(1), F(0)), (F(0), F(0), F(1))]
    assert extrema(identity, (1, 1, 1), 1) == (F(1), F(1))
    duplicate = [(F(1), F(0), F(0)), (F(0), F(1), F(0)), (F(0), F(1), F(0))]
    assert extrema(duplicate, (1, 1, 0), 1) == (F(2), F(2))
    assert extrema(duplicate, (1, 0, 1), 1) is None
    mixture = [(F(1), F(0), F(0)), (F(0), F(1), F(1)), (F(0), F(0), F(1))]
    assert extrema(mixture, (2, 1, 4), 1) == (F(1), F(1))
    print("fl75_vertices: self-tests passed")


if __name__ == "__main__":
    _self_test()
