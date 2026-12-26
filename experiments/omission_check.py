from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import prod


def median3(a, b, c):
    return sorted((a, b, c))[1]


def score(a, b):
    return 1 + (a > b) - (a < b)


def joint(g):
    """Joint scores for uniform permutations of seven labeled gaps."""
    if len(g) != 7 or any(type(v) is not int or v <= 0 for v in g):
        raise ValueError("g must contain seven positive integers")
    out = Counter()
    ids = set(range(7))
    # Fix positions 0, 3 and 6, then partition the remaining labels into
    # unordered pairs for positions 1/2 and 4/5. Each pair has two orders.
    for a in ids:
        for d in ids - {a}:
            for h in ids - {a, d}:
                rest = ids - {a, d, h}
                for pair in combinations(sorted(rest), 2):
                    b, c = (g[i] for i in pair)
                    e, f = (g[i] for i in rest - set(pair))
                    clean = score(median3(e, f, g[h]), median3(b, c, g[d]))
                    merged = score(median3(g[d], e, f + g[h]), median3(g[a], b, c))
                    # The merged score distinguishes positions 4 and 5.
                    merged_swapped = score(median3(g[d], f, e + g[h]), median3(g[a], b, c))
                    out[clean, merged] += 2
                    out[clean, merged_swapped] += 2
    return out


def tails(counters):
    """Exact independent-permutation tails for merged and merged minus clean."""
    dist = Counter({(0, 0): 1})
    denominator = 1
    for counter in counters:
        if not counter or any(n <= 0 for n in counter.values()):
            raise ValueError("counters must have positive frequencies")
        denominator *= sum(counter.values())
        nxt = Counter()
        for (total, delta), weight in dist.items():
            for (clean, merged), n in counter.items():
                nxt[total + merged, delta + merged - clean] += weight * n
        dist = nxt
    return (Fraction(sum(n for (total, _), n in dist.items() if total >= 20), denominator),
            Fraction(sum(n for (_, delta), n in dist.items() if delta >= 8), denominator))


def _brute_joint(g):
    out = Counter()
    for x in permutations(g):
        clean = score(median3(*x[4:7]), median3(*x[1:4]))
        merged = score(median3(x[3], x[4], x[5] + x[6]), median3(*x[0:3]))
        out[clean, merged] += 1
    return out


if __name__ == "__main__":
    for g in ([1, 2, 3, 4, 5, 6, 7], [1, 1, 2, 2, 3, 3, 3], [1] * 7):
        actual = joint(g)
        assert sum(actual.values()) == 5040
        assert actual == _brute_joint(g)
    cs = [Counter({(0, 2): 2, (2, 0): 1}) for _ in range(10)]
    outcomes = list(product(*[list(c.items()) for c in cs]))
    denom = prod(sum(c.values()) for c in cs)
    expected = (Fraction(sum(prod(n for _, n in row) for row in outcomes
                             if sum(k[1] for k, _ in row) >= 20), denom),
                Fraction(sum(prod(n for _, n in row) for row in outcomes
                             if sum(k[1] - k[0] for k, _ in row) >= 8), denom))
    assert tails(cs) == expected
    print("synthetic tests passed")
