from collections import defaultdict
from itertools import product
from math import comb, log


def _entropy(weights):
    total = sum(weights)
    return -sum((w / total) * log(w / total) for w in weights if w)


def verify_a(k, lag):
    if type(k) is not int or k < 2 or type(lag) is not int or lag not in (1, 2):
        raise ValueError('k must be an integer >= 2 and lag must be 1 or 2')
    states = defaultdict(int)
    for symbols in product(range(4), repeat=lag):
        counts = tuple(symbols.count(i) for i in range(4))
        states[counts, symbols] += 1
    for _ in range(lag, k):
        updated = defaultdict(int)
        for (counts, tail), weight in states.items():
            for symbol in range(4):
                new_counts = list(counts)
                new_counts[symbol] += 1
                updated[tuple(new_counts), (tail + (symbol,))[-lag:]] += weight * (9 if symbol == tail[0] else 1)
        states = updated
    histogram = defaultdict(lambda: [0] * 4)
    fixed_latest = defaultdict(lambda: [0] * 4)
    survival_numerator = 0
    total_weight = sum(states.values())
    for (counts, tail), weight in states.items():
        survival_numerator += weight * counts[tail[-1]]
        for symbol in range(4):
            joint_weight = weight * (9 if symbol == tail[0] else 1)
            histogram[counts][symbol] += joint_weight
            fixed_latest[counts, tail[-1]][symbol] += joint_weight
    def conditional(groups):
        total = sum(sum(weights) for weights in groups.values())
        return sum(sum(weights) * _entropy(weights) for weights in groups.values()) / total
    return (_entropy((9, 1, 1, 1)), conditional(histogram),
            conditional(fixed_latest), survival_numerator / (k * total_weight))


def verify_b(k):
    if type(k) is not int or k < 0:
        raise ValueError('k must be a nonnegative integer')
    result = 0.0
    for count in range(k + 1):
        low = comb(k, count) * (0.25 ** count) * (0.75 ** (k - count)) / 2
        high = comb(k, count) * (0.75 ** count) * (0.25 ** (k - count)) / 2
        p = (0.25 * low + 0.75 * high) / (low + high)
        result += (low + high) * _entropy((p, 1 - p))
    return result


def _test():
    a = verify_a(2, 1)
    assert abs(a[0] - a[2]) < 1e-12
    assert abs(a[3] - 0.875) < 1e-12
    assert a[1] > a[2]
    a = verify_a(2, 2)
    assert abs(a[3] - 0.625) < 1e-12
    assert a[1] > a[2] and abs(a[2] - a[0]) < 1e-12
    a = verify_a(3, 2)
    assert a[1] >= a[2] >= a[0]
    expected = (5 / 8) * _entropy((0.7, 0.3)) + (3 / 8) * log(2)
    assert abs(verify_b(2) - expected) < 1e-12
    for args in ((1, 1), (2, 0), (2, 3), (2.0, 1)):
        try:
            verify_a(*args)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')


if __name__ == '__main__':
    _test()
    print('wla_verify: synthetic checks passed')
