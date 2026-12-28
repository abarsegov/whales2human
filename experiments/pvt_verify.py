"""Verifier for the unordered third-click bridge.

For each candidate ordering of the two second clicks, ``check`` enumerates the
two bijections of the unordered third clicks.  A pairing is admissible when
each first-to-third and second-to-third edge is strictly below the given
limit for both rows.
"""

import itertools
import math


def _matrix(value, name):
    """Return a validated 2-by-2 tuple of finite, non-negative numbers."""
    try:
        rows = value.tolist() if hasattr(value, "tolist") else value
        rows = tuple(tuple(row) for row in rows)
    except (TypeError, ValueError):
        raise TypeError(f"{name} must be a 2x2 sequence") from None
    if len(rows) != 2 or any(len(row) != 2 for row in rows):
        raise ValueError(f"{name} must be a 2x2 sequence")
    for row in rows:
        for cost in row:
            if isinstance(cost, bool):
                raise TypeError(f"{name} costs must be numeric")
            try:
                finite = math.isfinite(cost)
                nonnegative = cost >= 0
            except (TypeError, ValueError):
                raise TypeError(f"{name} costs must be numeric") from None
            if not finite or not nonnegative:
                raise ValueError(f"{name} costs must be finite and non-negative")
    return rows


def check(start, second, limit):
    """Return allowed second-click permutations as ``(0,)``, ``(1,)``, etc.

    ``start[i][k]`` and ``second[j][k]`` are costs from first row ``i`` and
    second row ``j`` to third click ``k``.  Code ``0`` is the identity second
    ordering and code ``1`` swaps its rows.  A code is returned iff some
    bijection of third clicks makes each edge cost strictly less than
    ``limit``.  Thus equality at the threshold is rejected.
    """
    start = _matrix(start, "start")
    second = _matrix(second, "second")
    if isinstance(limit, bool):
        raise TypeError("limit must be a finite scalar")
    try:
        valid_limit = math.isfinite(limit) and limit > 0
    except (TypeError, ValueError):
        raise TypeError("limit must be a finite scalar") from None
    if not valid_limit:
        raise ValueError("limit must be finite and greater than zero")

    allowed = []
    for code, order in enumerate(((0, 1), (1, 0))):
        for third_assignment in ((0, 1), (1, 0)):
            if all(
                start[first][third] < limit
                and second[order[first]][third] < limit
                for first, third in enumerate(third_assignment)
            ):
                allowed.append(code)
                break
    return tuple(allowed)


def _run_fixtures():
    # Exhaustive binary matrices: independently enumerate the same finite
    # search space with a direct reference implementation.
    all_matrices = []
    for bits in range(16):
        all_matrices.append(tuple(tuple((bits >> (2 * r + c)) & 1 for c in range(2)) for r in range(2)))
    for start, second, limit in itertools.product(all_matrices, all_matrices, (1, 2, 3)):
        expected = []
        for code, order in enumerate(((0, 1), (1, 0))):
            if any(
                all(
                    start[i][k] < limit and second[order[i]][k] < limit
                    for i, k in enumerate(assign)
                )
                for assign in ((0, 1), (1, 0))
            ):
                expected.append(code)
        assert check(start, second, limit) == tuple(expected)

    # Exact ties are not accepted; a strict sub-threshold bridge is accepted.
    assert check([[2, 9], [9, 2]], [[2, 9], [9, 2]], 2) == ()
    assert check([[1, 9], [9, 1]], [[1, 9], [9, 1]], 2) == (0,)
    assert check([[0.6, 9], [9, 0.6]], [[0.6, 9], [9, 0.6]], 1) == (0,)

    # Relabeling the unordered third clicks in both matrices preserves results.
    a = [[0.2, 4.0], [4.0, 0.2]]
    b = [[0.3, 4.0], [4.0, 0.3]]
    assert check(a, b, 1.0) == check([[4.0, 0.2], [0.2, 4.0]], [[4.0, 0.3], [0.3, 4.0]], 1.0)

    for bad in (0, -1, math.inf, math.nan):
        try:
            check([[0, 0], [0, 0]], [[0, 0], [0, 0]], bad)
        except (TypeError, ValueError):
            pass
        else:
            raise AssertionError("invalid threshold accepted")
    print("pvt_verify: exhaustive binary, tie, symmetry, and validation fixtures passed")


if __name__ == "__main__":
    _run_fixtures()
