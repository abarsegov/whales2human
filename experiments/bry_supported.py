"""Independent exact support test for four stations (BRY-04)."""
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations, product
from math import lcm


@lru_cache(maxsize=None)
def _assignments(k):
    pairs = tuple(combinations_with_replacement(range(k), 2))
    out = []
    for assignment in product(pairs, repeat=4):
        if all(sum(a == i or b == i for a, b in assignment) >= 2
               for i in range(k)):
            out.append(assignment)
    return tuple(out)


@lru_cache(maxsize=None)
def _cycles(k):
    # Each cycle appears once, starting at its smallest vertex.
    result = []
    for size in range(2, k + 1):
        for subset in combinations(range(k), size):
            for tail in permutations(subset[1:]):
                vertices = (subset[0],) + tail
                result.append(tuple(zip(vertices, vertices[1:] + vertices[:1])))
    return tuple(result)


def possible(bounds, floor_ms):
    """Return the smallest supported pulse count, or 0 if none is feasible.

    bounds contains four inclusive (lower, upper) local gap intervals in ms.
    Each pulse must occur at two distinct stations. A repeated index at a
    station is permitted precisely when its interval includes zero.
    """
    bounds = tuple((Fraction(lo), Fraction(hi)) for lo, hi in bounds)
    if len(bounds) != 4 or any(lo > hi for lo, hi in bounds):
        raise ValueError("expected four ordered intervals")
    if not isinstance(floor_ms, int) or isinstance(floor_ms, bool) or floor_ms <= 0:
        raise ValueError("floor_ms must be a positive integer")
    scale = lcm(*(x.denominator for pair in bounds for x in pair))
    intervals = tuple((int(lo * scale), int(hi * scale)) for lo, hi in bounds)
    floor = floor_ms * scale
    for k in range(1, 5):
        for assignment in _assignments(k):
            edges = [[None] * k for _ in range(k)]
            valid = True
            for (a, b), (lo, hi) in zip(assignment, intervals):
                if a == b:
                    if not lo <= 0 <= hi:
                        valid = False
                        break
                else:
                    if hi < (b - a) * floor:
                        valid = False
                        break
                    if edges[a][b] is None or hi < edges[a][b]:
                        edges[a][b] = hi
                    if edges[b][a] is None or -lo < edges[b][a]:
                        edges[b][a] = -lo
            if not valid:
                continue
            for i in range(k - 1):
                if edges[i + 1][i] is None or -floor < edges[i + 1][i]:
                    edges[i + 1][i] = -floor
            for cycle in _cycles(k):
                weights = [edges[a][b] for a, b in cycle]
                if all(w is not None for w in weights) and sum(weights) < 0:
                    valid = False
                    break
            if valid:
                return k
    return 0


def _test():
    def exact(*values):
        return tuple((Fraction(v), Fraction(v)) for v in values)
    assert possible(exact(0, 0, 0, 0), 10) == 1
    assert possible(exact(10, 10, 10, 10), 10) == 2
    assert possible(exact(10, 10, 20, 20), 10) == 3
    assert possible(exact(10, 20, 30, 60), 10) == 4
    assert possible(exact(1, 1, 1, 1), 10) == 0
    assert possible(exact(Fraction(19, 2), 10, 10, 10), 10) == 0
    assert possible(((Fraction(0), Fraction(1)),) * 4, 10) == 1
    print("bry_supported: synthetic tests passed")


if __name__ == "__main__":
    _test()
