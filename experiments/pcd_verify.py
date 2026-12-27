"""Independent exact synthetic audit of the coverage-and-review rule."""

from fractions import Fraction
from functools import lru_cache
from math import comb


@lru_cache(maxsize=None)
def _choose(n, r):
    return comb(n, r) if 0 <= r <= n else 0


@lru_cache(maxsize=None)
def _tail(u, successes, a, observed):
    return Fraction(sum(_choose(successes, j) * _choose(u - successes, a - j)
                        for j in range(observed, a + 1)), _choose(u, a))


def review_vector(n, k, budget=10, allowance=1):
    """Return worst-case pass probabilities by total number of positives."""
    if not all(isinstance(v, int) and not isinstance(v, bool)
               for v in (n, k, budget, allowance)):
        raise ValueError("arguments must be integers")
    if n < 0 or k < 1 or budget < 0 or allowance < 0:
        raise ValueError("invalid argument")
    result = []
    for t in range(n + 1):
        worst = Fraction(0)
        for s in range(t + 1):
            if s >= k:
                worst = Fraction(1)
                break
            h = t - s
            for z in range(n - t + 1):
                u = h + z
                a = min(u, budget)
                null_successes = min(u, k - 1 - s)
                denominator = _choose(u, a)
                passing = 0
                for x in range(a + 1):
                    ways = _choose(h, x) * _choose(z, a - x)
                    if not ways:
                        continue
                    recorded = min(a, x + 1)
                    adjusted = max(0, recorded - allowance)
                    if _tail(u, null_successes, a, adjusted) <= Fraction(1, 40):
                        passing += ways
                worst = max(worst, Fraction(passing, denominator))
        result.append(worst)
    return tuple(result)


if __name__ == "__main__":
    assert review_vector(0, 1) == (Fraction(0),)
    assert review_vector(3, 1) == (Fraction(0), Fraction(1), Fraction(1), Fraction(1))
    assert review_vector(8, 9) == (Fraction(0),) * 9
    assert review_vector(8, 4, budget=0) == (Fraction(0),) * 4 + (Fraction(1),) * 5
    assert review_vector(8, 4, allowance=8) == (Fraction(0),) * 4 + (Fraction(1),) * 5
    for n in range(9):
        for k in range(1, n + 2):
            v = review_vector(n, k)
            assert len(v) == n + 1 and all(Fraction(0) <= p <= 1 for p in v)
            assert all(v[t] == 1 for t in range(k, n + 1))
    print("pcd_verify: small synthetic tests passed")
