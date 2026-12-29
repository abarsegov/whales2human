from fractions import Fraction
from itertools import permutations
from math import isfinite, lcm


def worst(x, r, w):
    """Maximum transport cost with the same positive masses on both sides.

    Weights must be representable within 1e-12 relative error by rationals
    with denominators at most one million. The total integer scale is capped.
    """
    x, r, w = list(x), list(r), list(w)
    if not x or len(x) != len(r) or len(x) != len(w):
        raise ValueError("x, r and w must be nonempty and equally sized")
    try:
        if any(not isfinite(v) for v in x + r + w) or any(v <= 0 for v in w):
            raise ValueError("values must be finite and weights positive")
        masses = [Fraction(v).limit_denominator(1_000_000) for v in w]
        if any(q <= 0 or abs(float(q) - v) > 1e-12 * abs(v)
               for q, v in zip(masses, w)):
            raise ValueError("weights cannot be reconstructed reliably")
        scale = 1
        for q in masses:
            scale = lcm(scale, q.denominator)
            if scale > 10**12:
                raise ValueError("integer mass scale exceeds limit")
        counts = [q.numerator * (scale // q.denominator) for q in masses]
        left = sorted(zip(x, counts))
        right = sorted(zip(r, counts), reverse=True)
        i = j = 0
        a, b = left[0][1], right[0][1]
        total = 0.0
        while i < len(left) and j < len(right):
            k = min(a, b)
            total += (k / scale) * (left[i][0] - right[j][0]) ** 2
            a -= k
            b -= k
            if not a:
                i += 1
                if i < len(left):
                    a = left[i][1]
            if not b:
                j += 1
                if j < len(right):
                    b = right[j][1]
        return total
    except (TypeError, OverflowError, ZeroDivisionError) as exc:
        raise ValueError("invalid input") from exc


def _check():
    cases = [([0, 2, 5], [3, -1, 4], [1, 2, 1]),
             ([2, 2, -3], [-2, 4, 0], [2, 1, 2]),
             ([1, -2], [7, 3], [1, 3])]
    for x, r, counts in cases:
        xx = [v for v, n in zip(x, counts) for _ in range(n)]
        rr = [v for v, n in zip(r, counts) for _ in range(n)]
        expected = max(sum((a - b) ** 2 for a, b in zip(xx, perm))
                       for perm in permutations(rr))
        for divisor in (1, 3, 10):
            actual = worst(x, r, [n / divisor for n in counts])
            assert abs(actual - expected / divisor) < 1e-10
    for args in (([], [], []), ([1], [1, 2], [1]),
                 ([1], [1], [0]), ([1], [float('nan')], [1])):
        try:
            worst(*args)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid input accepted")
    print("weighted transport: brute-force and validation checks passed")


if __name__ == "__main__":
    _check()
