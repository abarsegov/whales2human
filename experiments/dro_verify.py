"""Independent integer-interval checks for possible neighbour rosters."""

from fractions import Fraction
from itertools import combinations


def _subsets(items):
    items = tuple(items)
    for size in range(len(items) + 1):
        for group in combinations(items, size):
            yield frozenset(group)


def verify_options(candidates, present, depth, rate):
    """Return rosters compatible with mandatory entries and rounded means."""
    required = frozenset(present)
    if not required <= candidates:
        return set()
    result = set()
    for group in _subsets(sorted(candidates)):
        if not group or not required <= group:
            continue
        n = len(group)
        missing = n - len(required)
        sum_depth = sum(present[i][0] for i in required)
        sum_rate = sum(present[i][1] for i in required)
        dr = abs(n * depth - sum_depth)
        rr = abs(n * rate - sum_rate)
        if missing:
            # Multiply both sides by two to preserve inclusive half units.
            valid = 2 * rr <= 50000 * missing + n + len(required)
        else:
            valid = dr <= n and rr <= n
        if valid:
            result.add(group)
    return result


def verify_bounds(values, optional):
    """Return sharp minimum and maximum means across optional subsets."""
    if not values:
        raise ValueError("at least one compulsory value is required")
    base = sum(values, Fraction())
    # At the minimum precisely the values below it should enter.
    # Starting from the compulsory mean and applying this test can
    # only lower that mean, removing at least one entry on each change.
    def extreme(sign):
        x = base / len(values)
        for _ in range(len(optional) + 2):
            picked = [y for y in optional if sign*y < sign*x]
            update = (base + sum(picked, Fraction())) / (len(values) + len(picked))
            if update == x:
                return x
            assert sign*update < sign*x
            x = update
        raise AssertionError("fixed point not reached")

    answer = (extreme(1), extreme(-1))
    if len(optional) <= 12:
        means = [Fraction(base + sum(group, Fraction()), len(values) + len(group))
                 for group in _subsets_indexed(optional)]
        assert answer == (min(means), max(means))
    return answer


def _subsets_indexed(values):
    """Preserve repeated values while enumerating optional entries."""
    for size in range(len(values) + 1):
        yield from combinations(values, size)


def _test():
    # Enumerate small rosters against a separate direct rational-interval test.
    for count in range(4):
        candidates = set(range(count))
        for required in _subsets(sorted(candidates)):
            present = {i: (i - 1, 2 * i - 2) for i in required}
            for depth in range(-3, 4):
                for rate in (-25002, -25001, -2, -1, 0, 1, 2, 25001, 25002):
                    expected = set()
                    for mask in range(1, 1 << count):
                        group = frozenset(i for i in range(count) if mask & (1 << i))
                        if not required <= group:
                            continue
                        n, k = len(group), len(required)
                        missing = n - k
                        rd = abs(Fraction(n * depth - sum(present[i][0] for i in required)))
                        rr = abs(Fraction(n * rate - sum(present[i][1] for i in required)))
                        if missing:
                            ok = rr <= 25000 * missing + Fraction(n + k, 2)
                        else:
                            ok = rd <= n and rr <= n
                        if ok:
                            expected.add(group)
                    assert verify_options(candidates, present, depth, rate) == expected
    assert verify_options({1}, {2: (0, 0)}, 0, 0) == set()
    assert verify_options({1}, {1: (0, 0)}, 1, -1) == {frozenset({1})}
    assert verify_options({1}, {1: (0, 0)}, 2, 0) == set()
    assert verify_options({1}, {}, 999999, 25000) == {frozenset({1})}
    assert verify_options({1}, {}, 0, 25001) == set()
    pool = [Fraction(-3, 2), Fraction(0), Fraction(2, 3)]
    for a in pool:
        for b in pool:
            for c in pool:
                for d in pool:
                    mandatory, optional = [a, b], [c, d]
                    outcomes = [sum(mandatory + [optional[i] for i in range(2) if mask & (1 << i)], Fraction()) /
                                (2 + mask.bit_count()) for mask in range(4)]
                    assert verify_bounds(mandatory, optional) == (min(outcomes), max(outcomes))
    assert verify_bounds([Fraction(-2)], []) == (Fraction(-2), Fraction(-2))
    try:
        verify_bounds([], [])
    except ValueError:
        pass
    else:
        raise AssertionError("empty compulsory values accepted")


if __name__ == "__main__":
    _test()
    print("dro_verify: synthetic exhaustive checks passed")
