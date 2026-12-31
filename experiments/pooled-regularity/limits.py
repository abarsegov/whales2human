"""FL207. Maximum design power with either X or Z labels freely defined."""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import gcd
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pool


def primitive(p):
    factor = gcd(*p.values())
    return tuple(p[i] // factor for i in range(min(p), max(p)+1))


def times(a, b):
    # Zero-based dense polynomial multiplication.
    out = [0] * (len(a) + len(b) - 1)
    for i, v in enumerate(a):
        for j, w in enumerate(b):
            out[i+j] += v * w
    return tuple(out)


def power(a):
    # Integer units of 1/(20*sum(a)) under the null.
    budget = sum(a)
    exact = whole = total = 0
    for i in reversed(range(len(a))):
        mass = a[i] * 20
        cost = min(budget, mass)
        budget -= cost
        exact += cost << (2*i)
        total += mass << (2*i)
        if cost == mass:
            whole += mass << (2*i)
    return F(exact, total), F(whole, total)


def ceiling(spec):
    laws = {(1,)}
    for n, k in sorted(spec):
        choices = {primitive(pool.law(n, k, m)) for m in range(n + 1)}
        more = set()
        for a, b in product(laws, choices):
            more.add(times(a, b))
            if len(more) > 100000:
                half = (1,)
                for size, hits in spec:
                    half = times(half, primitive(pool.law(size, hits, size // 2)))
                return "lower", *power(half)
        laws = more
    best = tuple(map(max, zip(*(power(a) for a in laws))))
    return len(laws), *best


def brute(spec):
    # No reduction or convolution. Generate the placements directly.
    scores = []
    for counts in product(*(range(n+1) for n, k in spec)):
        cells = [[sum(i < k for i in z) for z in combinations(range(n), m)]
                 for (n, k), m in zip(spec, counts)]
        p = Counter(map(sum, product(*cells)))
        scores.append(pool.stats(p, min(p))[-2:])
    return tuple(map(max, zip(*scores)))


def audit(name, cases, mode):
    cells = pool.partition(cases, mode)
    pairs = Counter()
    for g in cells:
        for a, b in combinations(g, 2):
            pairs[pool.reg(a.x) != pool.reg(b.x), pool.reg(a.z) != pool.reg(b.z)] += 1
    assert not pairs[True, True]
    print(name, "pairs total, only X, only Z, both", sum(pairs.values()),
          pairs[True, False], pairs[False, True], pairs[True, True])
    for fixed, side in [("Z", "z"), ("X", "x")]:
        retained = []
        spec = []
        for g in cells:
            k = sum(pool.reg(getattr(c, side)) for c in g)
            if 0 < k < len(g):
                spec.append((len(g), k))
                retained.append(g)
        assert sum(k*(n-k) for n, k in spec) == pairs[fixed == "X", fixed == "Z"]
        count, randomized, whole = ceiling(spec)
        print(name, "fixed", fixed, "cells, slots, dates, linked", len(spec),
              sum(map(len, retained)), len({g[0].date for g in retained}),
              len({g[0].cluster for g in retained}), "laws", count,
              "best", f"{float(randomized):.6f}", "whole", f"{float(whole):.6f}")
        print("size and fixed positives, multiplicity", sorted(Counter(spec).items()))
        if name == "primary":
            print("exact power", randomized, whole)


def main():
    for spec in [[(4, 1), (3, 2), (5, 3)], [(5, 1), (2, 1), (4, 1)], []]:
        assert ceiling(spec)[1:] == brute(spec)
    assert ceiling([(5, 1), (2, 1), (4, 1)])[1] == F(128, 385)
    print("independent enumeration and T-5358 ceiling checks passed")
    cases, overlap = pool.roster()
    pool.verify(cases, overlap)
    audit("primary", cases, "base")
    audit("timing", cases, "timing")
    audit("liberal", overlap, "base")


if __name__ == "__main__":
    main()
