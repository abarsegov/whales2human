"""PAIR29. Exact envelopes of complete greedy edge orders, by date."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from collections import defaultdict
from fractions import Fraction as Q
from math import prod
from random import Random

from edges import graph, greedy, components

FAMILIES = ("all", "size", "keys", "rows")


def contrast(records, rank):
    def change(i):
        row = records[i]
        return Q(row["after"]) - Q(row["before"])
    return change(rank[2]) - change(rank[3])


def identities(match):
    keys = frozenset(k for _, u, v in match for k in (u, v))
    rows = frozenset(i for rank, _, _ in match for i in rank[2:])
    return keys, rows


def maximal(edges, m):
    keys, _ = identities(m)
    return len(keys) == 2 * len(m) and all(u in keys or v in keys for _, u, v in edges)


def enumerate_group(edges):
    """Choose at most one row edge per buzz. Verify every omitted buzz is blocked."""
    incident = defaultdict(list)
    for e in edges:
        incident[e[1]].append(e)
    left = sorted(incident, key=lambda k: len(incident[k]))

    def visit(k, picked, used):
        if k == len(left):
            if maximal(edges, picked):
                yield picked
            return
        yield from visit(k + 1, picked, used)
        for e in incident[left[k]]:
            if e[2] not in used:
                yield from visit(k + 1, picked + (e,), used | {e[2]})

    yield from visit(0, (), set())


def add(store, n, count, low, high):
    # An extremum keeps one witness (sum, tuple of row edges).
    if n in store:
        old, lo, hi = store[n]
        count += old
        low, high = min(lo, low), max(hi, high)
    store[n] = count, low, high


def combine(a, b):
    out = {}
    for i, (n, x, y) in a.items():
        for j, (m, s, t) in b.items():
            add(out, i+j, n*m, (x[0]+s[0], x[1]+s[1]), (y[0]+t[0], y[1]+t[1]))
    return out


def day_bounds(edges, costs):
    chosen = greedy(edges)
    full = {f: {0: (1, (Q(0), ()), (Q(0), ()))} for f in ("all", "keys", "rows")}
    for group in components(edges):
        fixed, lines = identities(greedy(group))
        part = {f: {} for f in full}
        for match in enumerate_group(group):
            state = (sum(costs[e[0]] for e in match), match)
            keys, rows = identities(match)
            add(part["all"], len(match), 1, state, state)
            if keys == fixed:
                add(part["keys"], len(match), 1, state, state)
            if rows == lines:
                assert keys == fixed
                add(part["rows"], len(match), 1, state, state)
        for f in full:
            full[f] = combine(full[f], part[f])
    n = len(chosen)
    full["size"] = {n: full["all"][n]}
    summary = {}
    fixed, lines = identities(chosen)
    for f in FAMILIES:
        data = full[f]
        lo = min((a[0] / k, a[1]) for k, (_, a, _) in data.items())
        hi = max((b[0] / k, b[1]) for k, (_, _, b) in data.items())
        for score, match in (lo, hi):
            assert maximal(edges, match)
            first = list(match) + [e for e in edges if e not in match]
            assert greedy(first) == list(match)
            assert sum(costs[r] for r, _, _ in match) / len(match) == score
            keys, rows = identities(match)
            if f != "all":
                assert len(match) == n
            if f in ("keys", "rows"):
                assert keys == fixed
            if f == "rows":
                assert rows == lines
        summary[f] = (sum(v[0] for v in data.values()), lo[0], hi[0])
    parent = sum(costs[e[0]] for e in chosen) / n
    assert summary["rows"][1:] == (parent, parent)
    for a, b in zip(FAMILIES, FAMILIES[1:]):
        x, y = summary[a], summary[b]
        assert x[0] >= y[0] and x[1] <= y[1] <= y[2] <= x[2]
    return summary


def draws(n):
    rng = Random(4258)
    return [tuple(rng.randrange(n) for _ in range(n)) for _ in range(10000)]


def summarize(vals, panel):
    n = len(vals)
    mean = sum(vals) / n
    # Each resample and its order statistics are nondecreasing in every daily value.
    f = [float(q) for q in vals]
    dist = sorted(sum(f[i] for i in row) / n for row in panel)

    def pct(p):
        k, rem = divmod((len(panel) - 1) * p, 1000)
        return dist[k] + (dist[k+1] - dist[k]) * rem / 1000
    omit = [(sum(vals) - q) / (n - 1) for q in vals]
    return mean, pct(25), pct(975), min(omit), max(omit)


def fmt(vals):
    return " ".join(f"{float(x):+.7f}" for x in vals)


def report():
    records, days = graph()
    assert sum(len(greedy(e)) for e in days.values()) == 57
    costs = {r: contrast(records, r) for edges in days.values() for r, _, _ in edges}
    base = [sum(costs[e[0]] for e in greedy(edges)) / len(greedy(edges))
            for edges in days.values()]
    panel = draws(len(days))
    orig = summarize(base, panel)
    assert [round(float(q), 3) for q in orig[:3]] == [-.309, -.915, .364]
    print("Equal-date mean, descriptive p025 p975, minimum and maximum date omission")
    print("original", fmt(orig))
    table = {d: day_bounds(e, costs) for d, e in days.items()}
    for f in FAMILIES:
        n, low, high = zip(*(t[f] for t in table.values()))
        a, b = summarize(low, panel), summarize(high, panel)
        print(f, "matching sets", prod(n), "days spanning both signs",
              sum(x < 0 < y for x, y in zip(low, high)))
        print("  minimum", fmt(a))
        print("  maximum", fmt(b))
        print("  positive possible", b[0] > 0, "reaches +0.33", b[0] >= Q(33, 100))
    print("day greedy N score; sets, minimum and maximum for all, size, keys, rows")
    for (d, edges), value in zip(days.items(), base):
        print(d, len(greedy(edges)), fmt([value]),
              *(str(n) + " " + fmt([x, y]) for n, x, y in (table[d][f] for f in FAMILIES)))
    print("All witness orders, nesting and fixed-row checks passed.")


if __name__ == "__main__":
    report()
