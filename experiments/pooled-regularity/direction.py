"""FL208. Adjacent changes within recurring matched cells, with joint randomization."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import pairwise, permutations
from math import factorial
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pool


def ratio(r):
    return F(max(r.gaps)) / F(min(r.gaps))


def sign(x):
    return int(x > 0) - int(x < 0)


def reference(xs, signs):
    # signs[i] is the change in the destination on edge i -> i+1,
    # or zero on a missing edge. Permute distinct row indices.
    n = len(xs)
    assert n == len(signs)+1

    @lru_cache(None)
    def extend(last, mask):
        if not mask:
            return Counter({0: 1})
        t = n - mask.bit_count()
        out = Counter()
        for j, x in enumerate(xs):
            if mask & (1 << j):
                delta = 0 if t == 0 else signs[t-1]*sign(x-xs[last])
                for z, w in extend(j, mask ^ (1 << j)).items():
                    out[z+delta] += w
        return out

    law = extend(-1, (1 << n)-1)
    extend.cache_clear()
    assert sum(law.values()) == factorial(n)
    if len(set(xs)) == n:
        assert all(law[t] == law[-t] for t in law)
    if n <= 7:
        brute = Counter(sum(d*sign(b-a) for (a, b), d in zip(pairwise(p), signs))
                        for p in permutations(xs))
        assert brute == law
    return law


def calibration(law, observed):
    assert law[observed]
    total = sum(law.values())
    tail = F(sum(w for t, w in law.items() if t >= observed), total)
    budget = F(total, 20)
    mass = admitted = 0
    for t in sorted(law, reverse=True):
        ratio_weight = 2**(t - min(law))
        use = min(budget, law[t])
        admitted += use * ratio_weight
        budget -= use
        mass += law[t] * ratio_weight
    assert not budget
    return tail, F(admitted, mass)


def cases_to_edges(cases, mode="base", null=False):
    edges = []
    joint = Counter({0: 1})
    for cell in pool.partition(cases, mode):
        g = sorted(cell, key=lambda c: c.z.s)
        signs = []
        for a, b in pairwise(g):
            assert a.cluster == b.cluster and a.z.tag == b.z.tag
            if a.z.e >= b.z.s:
                signs.append(0)
                continue
            actual = sign(ratio(b.z)-ratio(a.z))
            signs.append(actual)
            x = sign(ratio(b.x)-ratio(a.x))
            y = sign(ratio(b.y)-ratio(a.y))
            carry = sign(ratio(b.y)-ratio(a.z))
            edges.append((b.cluster, b.panel, actual*x, actual*y, actual*carry))
        if null and signs:
            joint = pool.combine(joint, reference(tuple(ratio(c.x) for c in g), tuple(signs)))
    return edges, joint


def accuracy(edges, index=2):
    return (1 + F(sum(e[index] for e in edges), len(edges))) / 2


def report(name, edges):
    if not edges:
        print(name, "empty")
        return [F(0)]*3
    scores = [accuracy(edges, i) for i in range(2, 5)]
    counts = Counter(e[2] for e in edges)
    decisions = []
    for i in [3, 4]:
        decisions += [sum(e[2] == j and e[i] == -j for e in edges) for j in [1, -1]]
    print(name, len(edges), len({e[0] for e in edges}), counts[1], counts[-1], counts[0],
          *(f"{float(x):.6f}" for x in scores), *decisions)
    return scores


def main():
    assert reference((1, 2, 3), (1, 1)) == {-2: 1, 0: 4, 2: 1}
    assert reference((1, 1, 2), (0, -1)) == {-1: 2, 0: 2, 1: 2}
    assert calibration(Counter({-1: 1, 1: 1}), 1) == (F(1, 2), F(2, 25))
    cases, liberal = pool.roster()
    pool.verify(cases, liberal)
    edges, law = cases_to_edges(cases, null=True)
    print("sample n linked W L tie accX accY carry X>Y Y>X X>carry carry>X (opposite only)")
    x, y, carry = report("both", edges)
    observed = sum(e[2] for e in edges)
    tail, power = calibration(law, observed)
    print("T, right tail, randomized power", observed, f"{float(tail):.7f}", f"{float(power):.7f}")
    print("exact tail and power", tail, power)
    blocks = defaultdict(list)
    for e in edges:
        blocks[e[0]].append(e)
    balanced = sum(map(accuracy, blocks.values()))/len(blocks)
    print("linked equal weight", f"{float(balanced):.6f}")
    checks = [balanced]
    for panel in ["S19A", "S04"]:
        checks.append(report(panel, [e for e in edges if e[1] == panel])[0])
    clean = [c for c in cases if c.panel == "S04" or not any(
        r.multiple or r.shared for r in (c.x, c.y, c.z))]
    for label, roster, mode in [("disjoint", list(pool.disjoint(cases)), "base"),
                                ("clean", clean, "base"),
                                ("timing", cases, "timing"), ("count", cases, "count")]:
        checks.append(report(label, cases_to_edges(roster, mode)[0])[0])
    for i, key in enumerate(sorted({c.cluster for c in cases}), 1):
        checks.append(report(f"omit{i:02}", [e for e in edges if e[0] != key])[0])
    print("replication gate", x >= F(3, 5) and x-max(y, carry) >= F(1, 20)
          and tail <= F(1, 20) and power >= F(4, 5) and min(checks) > F(1, 2))


if __name__ == "__main__":
    main()
