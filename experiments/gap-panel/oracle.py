"""Exact conflict-graph oracle for small two-tag cue panels."""

from functools import lru_cache


def oracle(rows, span):
    """Return size, count and extrema for all maximum compatible row sets."""
    n = len(rows)
    conflicts = [0] * n
    for i in range(n):
        for j in range(i):
            if (abs(rows[i][1] - rows[j][1]) <= span or
                    abs(rows[i][2] - rows[j][2]) <= span):
                conflicts[i] |= 1 << j
                conflicts[j] |= 1 << i

    empty = (0, 1, 0, 0, 0.0, 0.0)

    def combine(a, b):
        return (a[0] + b[0], a[1] * b[1], a[2] + b[2],
                a[3] + b[3], a[4] + b[4], a[5] + b[5])

    @lru_cache(maxsize=None)
    def solve(mask):
        if not mask:
            return empty
        # Factor disconnected conflict components into independent problems.
        component = mask & -mask
        frontier = component
        while frontier:
            bit = frontier & -frontier
            frontier ^= bit
            i = bit.bit_length() - 1
            new = conflicts[i] & mask & ~component
            component |= new
            frontier |= new
        if component != mask:
            return combine(solve(component), solve(mask ^ component))

        # Branch on the highest-degree vertex to shrink dense components.
        vertices = (i for i in range(n) if mask & (1 << i))
        i = max(vertices, key=lambda v: (conflicts[v] & mask).bit_count())
        bit = 1 << i
        excluded = solve(mask ^ bit)
        included = combine(solve(mask & ~bit & ~conflicts[i]),
                           (1, 1, int(rows[i][3]), int(rows[i][3]),
                            rows[i][4], rows[i][4]))
        if included[0] != excluded[0]:
            return max(included, excluded, key=lambda result: result[0])
        return (included[0], included[1] + excluded[1],
                min(included[2], excluded[2]), max(included[3], excluded[3]),
                min(included[4], excluded[4]), max(included[5], excluded[5]))

    return solve((1 << n) - 1)


if __name__ == '__main__':
    import math
    import random

    def brute(rows, span):
        winners = []
        for mask in range(1 << len(rows)):
            selected = [rows[i] for i in range(len(rows)) if mask & (1 << i)]
            if all(abs(a[1] - b[1]) > span and abs(a[2] - b[2]) > span
                   for i, a in enumerate(selected) for b in selected[:i]):
                winners.append((len(selected), sum(x[3] for x in selected),
                                sum(x[4] for x in selected)))
        size = max(x[0] for x in winners)
        winners = [x for x in winners if x[0] == size]
        return (size, len(winners), min(x[1] for x in winners),
                max(x[1] for x in winners), min(x[2] for x in winners),
                max(x[2] for x in winners))

    assert oracle([], 0) == (0, 1, 0, 0, 0.0, 0.0)
    boundary = [(1, 0, 0, True, -2.0), (2, 2, 3, False, 1.0)]
    assert oracle(boundary, 2) == (1, 2, 0, 1, -2.0, 1.0)
    assert oracle(boundary, 1) == (2, 1, 1, 1, -1.0, -1.0)
    rng = random.Random(81017)
    for _ in range(500):
        rows = [(i, rng.randrange(12), rng.randrange(12),
                 bool(rng.randrange(2)), rng.randrange(-8, 9) / 4)
                for i in range(rng.randrange(11))]
        span = rng.randrange(4)
        actual, expected = oracle(rows, span), brute(rows, span)
        assert actual[:4] == expected[:4] and all(
            math.isclose(a, b, abs_tol=1e-12)
            for a, b in zip(actual[4:], expected[4:]))
    print('oracle: boundary and 500 randomized brute-force checks passed')
