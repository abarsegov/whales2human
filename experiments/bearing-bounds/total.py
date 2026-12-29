"""Exact daily-cardinality allocations, after the unrestricted bounds were known."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fractions import Fraction as Q
from itertools import product
from math import prod

import bounds
import dp
from edges import graph, components, greedy


def per_size(edges, costs):
    states = {0: (1, (Q(0), ()), (Q(0), ()))}
    for group in components(edges):
        options = {}
        for match in bounds.enumerate_group(group):
            record = (sum(costs[e[0]] for e in match), match)
            bounds.add(options, len(match), 1, record, record)
        states = bounds.combine(states, options)
    out = {}
    for k, (n, lo, hi) in states.items():
        out[k] = n, lo[0]/k, hi[0]/k
        # The independent size check uses only the cardinality of the witness.
        assert dp.verify(edges, costs, lo[1])["size"] == out[k]
    assert sum(x[0] for x in out.values()) == dp.verify(edges, costs, greedy(edges))["all"][0]
    return out


def across_days(tables):
    # Each daily option is already divided by its own number of pairs.
    curr = {0: (1, Q(0), Q(0))}
    for options in tables:
        nxt = {}
        for k, (n, x, y) in curr.items():
            for i, (m, a, b) in options.items():
                if k+i in nxt:
                    num, low, high = nxt[k+i]
                    nxt[k+i] = num+n*m, min(low, x+a), max(high, y+b)
                else:
                    nxt[k+i] = n*m, x+a, y+b
        curr = nxt
    return curr


def changes(pattern, orig, base, tables, threshold):
    """All dates whose counts change are mandatory. Other dates enter by decreasing gain."""
    fixed = [i for i, k in enumerate(pattern) if k != orig[i]]
    values = base.copy()
    for i in fixed:
        values[i] = tables[i][pattern[i]][2]
    choices = sorted(((tables[i][k][2]-base[i], i) for i, k in enumerate(pattern)
                      if k == orig[i]), reverse=True)
    need = len(fixed)
    total = sum(values)
    while not threshold(total / len(base)):
        if not choices:
            return len(base)+1
        extra, _ = choices.pop(0)
        assert extra >= 0
        total += extra
        need += 1
    return need


def run():
    rows, days = graph()
    costs = {r: bounds.contrast(rows, r) for edges in days.values() for r, _, _ in edges}
    tables = [per_size(e, costs) for e in days.values()]
    orig = [len(greedy(e)) for e in days.values()]
    base = [sum(costs[r] for r, _, _ in greedy(e))/len(greedy(e)) for e in days.values()]
    assert sum(orig) == 57
    n = len(days)
    dynamic = across_days(tables)
    check, best = {}, None
    limits = [n+1, n+1]
    predicates = [lambda x: x > 0, lambda x: x >= Q(33, 100)]
    for pattern in product(*(sorted(t) for t in tables)):
        k = sum(pattern)
        counts, lower, upper = zip(*(t[i] for t, i in zip(tables, pattern)))
        a, b = sum(lower), sum(upper)
        c, u, v = check.get(k, (0, a, b))
        check[k] = (c + prod(counts), min(u, a), max(v, b))
        if k == 57:
            if best is None or b > best[0]:
                best = (b, pattern)
            for j, pred in enumerate(predicates):
                limits[j] = min(limits[j], changes(pattern, orig, base, tables, pred))
    assert dynamic == check and best[0] == dynamic[57][2]
    print("total, number of distinct complete sets, min and max equal-day contrast")
    for k, (count, low, high) in sorted(check.items()):
        print(k, count, bounds.fmt((low/n, high/n)))
    print("57 pairs: point can reach +0.33", best[0]/n >= Q(33, 100))
    for label, count in zip(("positive", "at least +0.33"), limits):
        print("minimum changed dates for", label, count if count <= n else "impossible")
    print("One maximizing count allocation at 57, changed dates only")
    for day, k, j in zip(days, orig, best[1]):
        if k != j:
            print(day, k, "to", j)
    print("Count vectors checked", prod(map(len, tables)))
    print("Daily subset DP and exhaustive count vectors agree.")


if __name__ == "__main__":
    run()
