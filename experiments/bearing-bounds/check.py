"""Verify exact daily bounds with subset DP and exhaustive toy orderings."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fractions import Fraction as Q
from itertools import permutations
from random import Random

import bounds
import dp
from edges import graph, greedy


def order_oracle(edges, costs):
    sets = set()
    for order in permutations(edges):
        left, right, picked = set(), set(), set()
        for rank, u, v in order:
            if u not in left and v not in right:
                left.add(u)
                right.add(v)
                picked.add((rank, u, v))
        sets.add(frozenset(picked))
    fixed = greedy(edges)
    result = {}

    def ids(m):
        return ({e[1] for e in m}, {e[2] for e in m})

    def lines(m):
        return ({e[0][2] for e in m}, {e[0][3] for e in m})

    for f, allowed in (("all", lambda m: True), ("size", lambda m: len(m) == len(fixed)),
                       ("keys", lambda m: ids(m) == ids(fixed)), ("rows", lambda m: lines(m) == lines(fixed))):
        vals = [sum(costs[e[0]] for e in s) / len(s) for s in sets if allowed(s)]
        result[f] = (len(vals), min(vals), max(vals))
    return result


def toy():
    # Parallel row choices, alternative pairings, unequal maximal sizes and disconnected parts.
    pool = [(1, 11), (2, 11), (1, 12), (3, 11), (3, 12), (4, 13), (3, 14), (5, 15)]
    left = {1: "p", 2: "p", 3: "q", 4: "r", 5: "s"}
    right = {11: 101, 12: 102, 13: 103, 14: 103, 15: 104}
    rng = Random(4668)
    for i in range(32):
        n = 1 + i % 7
        vals = {k: Q(rng.randrange(-20, 21), 7) for k in [*left, *right]}
        edges = [((t, 0, a, b), left[a], right[b]) for t, (a, b) in enumerate(rng.sample(pool, n))]
        scores = {r: vals[r[2]] - vals[r[3]] for r, _, _ in edges}
        assert order_oracle(edges, scores) == dp.verify(edges, scores, greedy(edges)) == bounds.day_bounds(edges, scores)
    print("32 toy graphs through seven edges: every edge permutation agrees.")


def check():
    table, dates = graph()
    total = 0
    for d, edges in dates.items():
        cost = {}
        for rank, u, v in edges:
            a, b = table[rank[2]], table[rank[3]]
            cost[rank] = Q(a["after"]) - Q(b["after"]) - Q(a["before"]) + Q(b["before"])
            assert cost[rank] == bounds.contrast(table, rank)
        x = dp.verify(edges, cost, greedy(edges))
        assert x == bounds.day_bounds(edges, cost), d
        total += len(x)
    assert total == 60
    print("15 dates x 4 families: DP agrees on 60 set counts and 120 exact bounds.")


if __name__ == "__main__":
    toy()
    check()
