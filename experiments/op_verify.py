"""Exact weighted L1 isotonic loss using independent threshold cuts.

At each target threshold, a monotone fit induces a prefix/suffix cut, so
the sum of the least possible cut losses is a lower bound. As the threshold
increases, choosing the rightmost optimal cut produces nested prefixes:
positive labels can only disappear. These cuts therefore define one monotone
integer fit, attaining the bound simultaneously at every threshold.
"""


def loss(rows, increasing=True):
    """Return the exact minimum weighted absolute error; tied x share a fit."""
    rows = list(rows)
    if not rows:
        return 0
    for x, y, w in rows:
        if not all(isinstance(v, int) and not isinstance(v, bool) for v in (x, y, w)) or w <= 0:
            raise ValueError("rows must contain integer x, y and positive integer w")
    # Reversing x order turns nonincreasing fits into nondecreasing fits.
    xs = sorted({x for x, _, _ in rows}, reverse=not increasing)
    index = {x: i for i, x in enumerate(xs)}
    levels = sorted({y for _, y, _ in rows})
    totals = [0] * len(xs)
    positives = [0] * len(xs)
    by_y = {}
    for x, y, w in rows:
        i = index[x]
        totals[i] += w
        positives[i] += w
        by_y.setdefault(y, []).append((i, w))
    result = 0
    for level, next_level in zip(levels, levels[1:]):
        for i, w in by_y[level]:
            positives[i] -= w
        # Cut before group zero: every group predicted positive.
        cost = sum(totals) - sum(positives)
        best = cost
        for total, positive in zip(totals, positives):
            cost += positive - (total - positive)
            best = min(best, cost)
        result += best * (next_level - level)
    return result


if __name__ == "__main__":
    from itertools import combinations_with_replacement, permutations, product

    def brute(rows, increasing):
        xs = sorted({x for x, _, _ in rows})
        if not xs:
            return 0
        lo = min(y for _, y, _ in rows)
        hi = max(y for _, y, _ in rows)
        candidates = combinations_with_replacement(range(lo, hi + 1), len(xs))
        best = None
        for values in candidates:
            if not increasing:
                values = values[::-1]
            fits = dict(zip(xs, values))
            score = sum(w * abs(y - fits[x]) for x, y, w in rows)
            best = score if best is None else min(best, score)
        return best

    pool = list(product(range(2), range(-1, 2), (1, 2)))
    for n in range(1, 4):
        for rows in combinations_with_replacement(pool, n):
            for direction in (True, False):
                assert loss(rows, direction) == brute(rows, direction)
    sample = [(0, 3, 2), (0, -2, 1), (1, 0, 3), (2, -1, 1)]
    for perm in permutations(sample):
        for direction in (True, False):
            assert loss(perm, direction) == brute(sample, direction)
    assert loss([]) == 0
    assert loss([(0, -4, 3), (1, -4, 1)]) == 0
    assert loss([(0, -10**12, 1), (1, 10**12, 1)], False) == 2 * 10**12
    print("op_verify: synthetic exhaustive and permutation checks passed")
