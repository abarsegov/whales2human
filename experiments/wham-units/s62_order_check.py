"""Independent exact pooled rank-sum checks on already centered axes."""

from fractions import Fraction
from math import isfinite


def order(axis):
    """Return unreduced (2*wins + ties, 2*pairs), or (0, 0).

    An edge wins when its absolute magnitude is smaller than a nonedge's.
    The supplied axis is never centered or otherwise transformed.
    """
    values = list(axis)
    n = len(values)
    if n < 10 or not all(isfinite(value) for value in values):
        return (0, 0)
    if max(values) - min(values) <= 1e-10:
        return (0, 0)
    signs = [value >= 0 for value in values]
    edges = [
        (i > 0 and signs[i - 1] != signs[i])
        or (i + 1 < n and signs[i + 1] != signs[i])
        for i in range(n)
    ]
    numerator = denominator = 0
    for sign in (False, True):
        pool = [(abs(values[i]), edges[i]) for i in range(n) if signs[i] == sign]
        edge_count = sum(edge for _, edge in pool)
        nonedge_count = len(pool) - edge_count
        if len(pool) < (n + 3) // 4 or min(edge_count, nonedge_count) < 2:
            return (0, 0)
        pool.sort(key=lambda item: item[0])
        doubled_edge_rank_sum = 0
        start = 0
        while start < len(pool):
            stop = start + 1
            while stop < len(pool) and pool[stop][0] == pool[start][0]:
                stop += 1
            # One-based average rank, doubled, for this exact tie group.
            doubled_rank = start + 1 + stop
            doubled_edge_rank_sum += doubled_rank * sum(
                edge for _, edge in pool[start:stop]
            )
            start = stop
        pairs = edge_count * nonedge_count
        doubled_larger_u = doubled_edge_rank_sum - edge_count * (edge_count + 1)
        numerator += 2 * pairs - doubled_larger_u
        denominator += 2 * pairs
    return (numerator, denominator)


def veto(num, den):
    return int(den > 0 and 4 * num >= 3 * den)


def matched(sat, move, bits, twin):
    """Apply all three inclusive thresholds with exact rational arithmetic."""
    if any(den <= 0 for _, den in (sat, move, bits, twin)):
        return 0
    s, m, b, t = (Fraction(num, den) for num, den in (sat, move, bits, twin))
    return int(s >= Fraction(3, 4) and s - m >= Fraction(1, 10)
               and s - m - b + t >= Fraction(1, 10))


if __name__ == "__main__":
    # Fabricated four-run axis: three edges and five nonedges per sign.
    sign_pattern = [1] * 4 + [-1] * 4 + [1] * 4 + [-1] * 4
    edge_indices = {3, 4, 7, 8, 11, 12}
    perfect = [s * (1 if i in edge_indices else 2)
               for i, s in enumerate(sign_pattern)]
    reversed_order = [s * (2 if i in edge_indices else 1)
                      for i, s in enumerate(sign_pattern)]
    assert order(perfect) == (60, 60)
    assert order(reversed_order) == (0, 60)
    assert order(sign_pattern) == (30, 60)
    assert order([-x for x in perfect]) == (60, 60)
    assert order(perfect[::-1]) == (60, 60)
    assert order([0.0] * 16) == (0, 0)
    assert order(perfect[:9]) == (0, 0)
    assert order([1, -1] * 8) == (0, 0)
    assert order([float("nan")] + perfect[1:]) == (0, 0)
    assert veto(3, 4) == 1 and veto(74, 100) == 0 and veto(0, 0) == 0
    assert matched((3, 4), (13, 20), (1, 2), (1, 2)) == 1
    assert matched((3, 4), (651, 1000), (1, 2), (1, 2)) == 0
    assert matched((3, 4), (13, 20), (501, 1000), (1, 2)) == 0
    assert matched((749, 1000), (0, 1), (0, 1), (0, 1)) == 0
    assert matched((3, 4), (0, 0), (0, 1), (0, 1)) == 0
    print("Synthetic rank-sum and exact-threshold checks passed.")
