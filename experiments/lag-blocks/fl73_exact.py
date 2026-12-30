"""Exact verifier for a matched randomized detector experiment.

The null distribution reassigns each block's fixed number of successes among
its five positions uniformly.  All probabilities are retained as integers.
"""

from itertools import combinations, product
from math import comb


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _validate_triplet(block):
    try:
        values = tuple(block)
    except TypeError as exc:
        raise ValueError("each block must be an iterable triple") from exc
    if len(values) != 3:
        raise ValueError("each block must contain exactly three values")
    n, m, t = values
    if not all(_is_int(value) for value in values):
        raise ValueError("block values must be integers and not booleans")
    if not 1 <= n <= 4:
        raise ValueError("n must be in 1..4")
    if not 0 <= m <= 5:
        raise ValueError("m must be in 0..5")
    if not 0 <= t <= n or not 0 <= m - t <= 5 - n:
        raise ValueError("t is infeasible for n and m")
    return n, m, t


def _statistic(n, m, t):
    numerator = 12 * ((m - t) * n - t * (5 - n))
    denominator = n * (5 - n)
    if numerator % denominator:
        raise AssertionError("the specified statistic was not integral")
    return numerator // denominator


_DISTRIBUTION_CACHE = {}


def _block_distribution(n, m):
    """Enumerate all success assignments for one block and count statistics."""
    key = (n, m)
    cached = _DISTRIBUTION_CACHE.get(key)
    if cached is not None:
        return cached
    counts = {}
    early = set(range(n))
    for assignment in combinations(range(5), m):
        t = sum(position in early for position in assignment)
        statistic = _statistic(n, m, t)
        counts[statistic] = counts.get(statistic, 0) + 1
    result = tuple(sorted(counts.items()))
    if sum(count for _, count in result) != comb(5, m):
        raise AssertionError("invalid block distribution")
    _DISTRIBUTION_CACHE[key] = result
    return result


def exact(blocks):
    """Return observed statistic and its exact inclusive upper-tail P value.

    The result is `(stat_int, tail_numerator_int, denominator_int)`.
    """
    distribution = {0: 1}
    observed = 0
    denominator = 1
    try:
        iterator = iter(blocks)
    except TypeError as exc:
        raise ValueError("blocks must be iterable") from exc
    for block in iterator:
        n, m, t = _validate_triplet(block)
        observed += _statistic(n, m, t)
        block_distribution = _block_distribution(n, m)
        denominator *= comb(5, m)
        if len(block_distribution) == 1:
            continue
        next_distribution = {}
        for left, left_count in distribution.items():
            for right, right_count in block_distribution:
                total = left + right
                next_distribution[total] = (
                    next_distribution.get(total, 0) + left_count * right_count
                )
        distribution = next_distribution
    tail = sum(count for statistic, count in distribution.items() if statistic >= observed)
    return observed, tail, denominator


def _self_test():
    assert exact([]) == (0, 1, 1)
    assert exact([(1, 1, 1)]) == (-12, 5, 5)
    assert exact([(1, 1, 0)]) == (3, 4, 5)
    assert exact([(2, 1, 1)]) == (-6, 5, 5)
    assert exact([(2, 1, 0)]) == (4, 3, 5)

    small_cases = [
        [(1, 1, 0), (2, 2, 1)],
        [(3, 2, 1), (4, 3, 2), (1, 0, 0)],
        [(1, 2, 1), (2, 3, 2), (4, 4, 3)],
    ]
    for blocks in small_cases:
        result = exact(blocks)
        expected_denominator = 1
        for n, m, t in blocks:
            expected_denominator *= comb(5, m)
        assert result[2] == expected_denominator
        assert 0 <= result[1] <= result[2]
        assignments = []
        for n, m, t in blocks:
            early = set(range(n))
            assignments.append(
                tuple(
                    _statistic(n, m, sum(position in early for position in item))
                    for item in combinations(range(5), m)
                )
            )
        all_statistics = tuple(sum(values) for values in product(*assignments))
        assert result[0] == sum(_statistic(n, m, t) for n, m, t in blocks)
        assert result[1] == sum(value >= result[0] for value in all_statistics)

    invalid = [
        None,
        [(True, 1, 0)],
        [(0, 1, 0)],
        [(5, 1, 0)],
        [(1, 6, 0)],
        [(1, 1, 2)],
        [(2, 4, 0)],
        [(1, 1)],
        [(1, 1, 0, 0)],
    ]
    for blocks in invalid:
        try:
            exact(blocks)
        except (TypeError, ValueError):
            pass
        else:
            raise AssertionError("invalid input was accepted")

    assert exact([(1, 0, 0)] * 1500) == (0, 1, 1)
    print("fl73_exact: self-test passed")


if __name__ == "__main__":
    _self_test()
