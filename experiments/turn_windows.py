"""Exact interval-selection counts and signed-sum bounds."""

from bisect import bisect_left


def extrema(rows):
    """Return (n, count, min_difference, max_difference) for optimal subsets.

    Intervals are inclusive, so intervals sharing an endpoint overlap. Rows are
    distinct choices even when their values are identical.
    """
    ordered = sorted(list(rows), key=lambda row: row[1])
    ends = [row[1] for row in ordered]
    # Each prefix maps (true count, false count) to (number, min sum, max sum).
    prefixes = [{(0, 0): (1, 0.0, 0.0)}]
    for index, (lo, hi, flag, y) in enumerate(ordered):
        if lo > hi:
            raise ValueError("interval start must not exceed end")
        predecessor = bisect_left(ends, lo, 0, index)
        current = prefixes[-1].copy()
        for (trues, falses), (count, low, high) in prefixes[predecessor].items():
            key = (trues + bool(flag), falses + (not flag))
            delta = y if flag else -y
            candidate = (count, low + delta, high + delta)
            if key in current:
                old_count, old_low, old_high = current[key]
                current[key] = (old_count + count, min(old_low, candidate[1]),
                                max(old_high, candidate[2]))
            else:
                current[key] = candidate
        prefixes.append(current)
    final = prefixes[-1]
    n = max(t for t, f in final if t == f)
    if not n:
        return (0, 1, None, None)
    count, low, high = final[n, n]
    return (n, count, low / n, high / n)


def _self_test():
    from itertools import combinations
    from math import isclose
    from random import Random

    def brute(rows):
        solutions = []
        for size in range(0, len(rows) + 1, 2):
            for subset in combinations(rows, size):
                if sum(bool(row[2]) for row in subset) * 2 != size:
                    continue
                if any(not (a[1] < b[0] or b[1] < a[0])
                       for a, b in combinations(subset, 2)):
                    continue
                signed = sum(row[3] if row[2] else -row[3] for row in subset)
                solutions.append((size // 2, signed))
        n = max(item[0] for item in solutions)
        values = [value for size, value in solutions if size == n]
        return (n, len(values), min(values) / n, max(values) / n) if n else (0, 1, None, None)

    cases = [[], [(0, 1, True, 2.0), (1, 2, False, 1.0)],
             [(0, 0, True, 2.0), (1, 1, False, 1.0)],
             [(0, 0, True, 1.0), (0, 0, True, 1.0), (1, 1, False, 0.0)]]
    random = Random(321)
    for _ in range(200):
        rows = []
        for _ in range(random.randrange(9)):
            lo = random.randrange(6)
            rows.append((lo, lo + random.randrange(3), bool(random.randrange(2)),
                         random.randrange(-8, 9) / 2))
        cases.append(rows)
    for rows in cases:
        actual, expected = extrema(iter(rows)), brute(rows)
        assert actual[:2] == expected[:2], (rows, actual, expected)
        if actual[0]:
            assert all(isclose(a, b, abs_tol=1e-10) for a, b in zip(actual[2:], expected[2:])), (rows, actual, expected)
        else:
            assert actual[2:] == expected[2:]
    print(f"Passed {len(cases)} exhaustive comparisons")


if __name__ == "__main__":
    _self_test()
