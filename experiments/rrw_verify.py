"""Independent conservative rank-correlation verifier."""

from fractions import Fraction
from itertools import combinations, product
from math import sqrt


def _ranks(values):
    n = len(values)
    return [
        Fraction(2 * sum(other < value for other in values)
                 + sum(other == value for other in values) + 1, 2 * (n + 1))
        - Fraction(1, 2)
        for value in values
    ]


def check(rows):
    groups = {}
    for recorder, lo, hi, observed, reference in rows:
        if not all(isinstance(value, Fraction) for value in (lo, hi, observed, reference)):
            raise TypeError("intervals and values must be Fraction instances")
        if not lo <= observed <= hi:
            raise ValueError("observed value must lie in its interval")
        groups.setdefault(recorder, []).append((lo, hi, observed, reference))

    covariance = xnorm = ynorm = floor = max_xnorm = Fraction(0)
    for group in groups.values():
        n = len(group)
        x = _ranks([row[2] for row in group])
        y = _ranks([row[3] for row in group])
        covariance += sum((a * b for a, b in zip(x, y)), Fraction(0))
        xnorm += sum((a * a for a in x), Fraction(0))
        ynorm += sum((b * b for b in y), Fraction(0))
        max_xnorm += Fraction(n * (n - 1), 12 * (n + 1))
        for i, j in combinations(range(n), 2):
            term = (y[i] - y[j]) / (2 * (n + 1))
            if group[i][0] > group[j][1]:
                floor += term
            elif group[i][1] < group[j][0]:
                floor -= term
            else:
                floor -= abs(term)

    observed = float(covariance) / sqrt(float(xnorm * ynorm)) if xnorm and ynorm else 0.0
    lower = float(floor) / sqrt(float(max_xnorm * ynorm)) if floor > 0 and max_xnorm and ynorm else -1.0
    return observed, lower


if __name__ == "__main__":
    f = Fraction
    intervals = [(f(a), f(b)) for a in range(3) for b in range(a, 3)]
    for n in range(1, 4):
        for windows in product(intervals, repeat=n):
            allocations = list(product(*(range(int(lo), int(hi) + 1) for lo, hi in windows)))
            for refs in product(range(3), repeat=n):
                values = []
                floors = set()
                for allocation in allocations:
                    rows = [(0, lo, hi, f(value), f(ref))
                            for (lo, hi), value, ref in zip(windows, allocation, refs)]
                    observed, lower = check(rows)
                    values.append(observed)
                    floors.add(lower)
                assert len(floors) == 1
                assert next(iter(floors)) <= min(values) + 1e-12
    assert check([]) == (0.0, -1.0)
    duplicate = [("a", f(0), f(0), f(0), f(1))] * 2
    assert check(duplicate) == (0.0, -1.0)
    rows = [("a", f(0), f(0), f(0), f(0)),
            ("a", f(1), f(1), f(1), f(1)),
            ("b", f(0), f(1), f(0), f(1)),
            ("b", f(0), f(1), f(1), f(0))]
    assert abs(check(rows)[0]) < 1e-12 and check(rows)[1] <= 0
    for bad in [("a", f(1), f(0), f(0), f(0)),
                ("a", f(0), f(1), f(2), f(0))]:
        try:
            check([bad])
        except ValueError:
            pass
        else:
            raise AssertionError("invalid interval accepted")
    print("rrw_verify: exhaustive checks passed")
