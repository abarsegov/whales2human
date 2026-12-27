from fractions import Fraction
from itertools import product


def _gains(rows):
    hard_oracle = sum(min(abs(x - z), abs(y - z)) for x, y, z in rows)
    hard = min(sum(abs(rule(x, y) - z) for x, y, z in rows) for rule in (
        lambda x, y: x, lambda x, y: y, max, min,
    )) - hard_oracle
    blend = Fraction(0)
    for sign in (-1, 1):
        group = [(x, y, z) for x, y, z in rows if (1 if x > y else -1) == sign]
        weights = {Fraction(0), Fraction(1)}
        for x, y, z in group:
            w = Fraction(z - y, x - y)
            if 0 <= w <= 1:
                weights.add(w)
        fixed = min(sum(abs(w * x + (1 - w) * y - z) for x, y, z in group)
                    for w in weights)
        oracle = sum(max(min(x, y) - z, 0, z - max(x, y)) for x, y, z in group)
        blend += fixed - oracle
    return hard, blend


def check(rows):
    rows = [(x, y, z) for x, y, z in rows if x != y]
    measured = [(x, y, z) for x, y, z in rows if z is not None]
    missing = [(x, y) for x, y, z in rows if z is None]
    hard_lower, blend_lower = _gains(measured)
    gains = (_gains(measured + [(x, y, z) for (x, y), z in zip(missing, choices)])
             for choices in product(*[(x, y) for x, y in missing]))
    upper = list(gains)
    return hard_lower, max(g[0] for g in upper), blend_lower, max(g[1] for g in upper)


def selfcheck():
    assert check([]) == (0, 0, 0, 0)
    assert check([(0, 10, None), (0, 10, None)]) == (0, 10, 0, 10)
    assert check([(0, 10, 5), (0, 10, 0)]) == (0, 0, 5, 5)
    assert check([(0, 10, 0), (10, 0, 0)]) == (0, 0, 0, 0)
    assert check([(7, 7, None)]) == (0, 0, 0, 0)


if __name__ == '__main__':
    selfcheck()
    print('selfcheck passed')
