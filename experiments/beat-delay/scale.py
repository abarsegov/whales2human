"""FL211. Exact game over common monotone delay scores and complete assignments."""

from bisect import bisect_right
from fractions import Fraction as F
from functools import cache
from itertools import accumulate
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import delay


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def solve(matrix):
    # Row player minimizes, column player maximizes. Shift to positive entries.
    # Max sum of row weights subject to (A+3)^T w <= 1, w >= 0.
    m, n = len(matrix), len(matrix[0])
    basis = [m+j for j in range(n)]
    tab = [[F(3+r[j]) for r in matrix]+[F(i == j) for i in range(n)]+[F(1)]
           for j in range(n)]
    tab.append([F(-1)]*m+[F(0)]*(n+1))
    for _ in range(5000):
        j = next((k for k, v in enumerate(tab[-1][:-1]) if v < 0), None)
        if j is None:
            break
        _, _, i = min((r[-1]/r[j], basis[k], k) for k, r in enumerate(tab[:-1]) if r[j] > 0)
        pivot = [x/tab[i][j] for x in tab[i]]
        for k, r in enumerate(tab):
            if k != i and r[j]:
                tab[k] = [x-r[j]*y for x, y in zip(r, pivot)]
        tab[i] = pivot
        basis[i] = j
    else:
        raise RuntimeError("pivot cap")
    scale = tab[-1][-1]
    values = {j: tab[i][-1]/scale for i, j in enumerate(basis)}
    row = tuple(values.get(i, F(0)) for i in range(m))
    col = tuple(x/scale for x in tab[-1][m:m+n])
    v = 1/scale - 3
    assert min(row+col) >= 0 and sum(row) == sum(col) == 1
    assert max(dot(row, c) for c in zip(*matrix)) == v
    assert min(dot(col, r) for r in matrix) == v
    return v, col, row


def matching(graph, score, sense, check):
    # Keep the whole assignment attaining the worst mixture, never per-step minima.
    keys = sorted(graph, key=lambda k: len(graph[k]))
    costs = {k: {c: score[x]-score[y] for c, (x, y) in graph[k].items()} for k in keys}
    suffix = [frozenset().union(*(graph[k] for k in keys[i:])) for i in range(len(keys)+1)]

    @cache
    def best(i, used):
        if i == len(keys):
            return 0, F(0), ()
        k = keys[i]
        remain = suffix[i+1]
        opts = [best(i+1, used & remain)]
        for c in sorted(graph[k]):
            if c not in used:
                n, value, links = best(i+1, (used | {c}) & remain)
                opts.append((n+1, value+costs[k][c], ((k, c),)+links))
        return max(opts, key=lambda o: (o[0], sense*o[1]))

    n, value, links = best(0, frozenset())
    best.cache_clear()
    assert len({k for k, c in links}) == len({c for k, c in links}) == n
    if check:
        count, lo, hi = delay.bounds(costs)
        assert n == count and value == (lo if sense == -1 else hi)
    return [graph[k][c] for k, c in links]


def vector(pairs, levels):
    assert pairs
    return (F(0),)+tuple(F(sum((x >= d)-(y >= d) for x, y in pairs), len(pairs))
                         for d in levels)


def minus(a, b):
    return tuple(x-y for x, y in zip(a, b, strict=True))


def oracle(panels, levels, weights, stage, adj, check=False):
    cdf = list(accumulate(weights))
    score = {v: cdf[bisect_right(levels, v)]-weights[0] for v in panels["values"]}

    def slate(shift, high=False):
        return {g: matching(graph, score, 1 if high else -1, check)
                for g, graph in panels[shift].items()}

    def flat(batch):
        return vector([pair for matches in batch.values() for pair in matches], levels)

    nominal = slate(0)
    full = flat(nominal)
    outside = {g: p for g, p in nominal.items() if g != "199"}
    base = dict(nominal)
    base["199"] = matching(panels["reduced"], score, -1, check)
    rows = {"full": tuple(v-adj for v in full), "outside": flat(outside),
            "no-pivot": flat(base)}
    if stage >= 2:
        rows["vs-earlier"] = minus(full, flat(slate(-5000, True)))
    if stage == 3:
        for ms in (-500, 500):
            rows[str(ms)] = flat(slate(ms))
    return rows


def nonzero(v):
    return [(i, str(x)) for i, x in enumerate(v) if x]


def game(panels, levels, stage, adj=F(0)):
    print("stage", stage, "nominal offset", adj)
    weights = (F(1),)+(F(0),)*len(levels)
    names, matrix = [], []
    lower, upper = F(-3), F(3)
    for i in range(300):
        worst = oracle(panels, levels, weights, stage, adj)
        achieved = min(dot(r, weights) for r in worst.values())
        lower = max(lower, achieved)
        if matrix and achieved == upper:
            break
        assert achieved <= upper
        for name, r in worst.items():
            if r not in matrix:
                matrix.append(r)
                names.append(name)
        try:
            upper, weights, dual = solve(matrix)
        except RuntimeError:
            print("pivot cap, bounds", lower, upper)
            return
    else:
        print("separation cap, bounds", lower, upper)
        return
    # Tight feasible strategy independently scored and finite upper certificate.
    rows = oracle(panels, levels, weights, stage, adj, check=True)
    rates = {k: dot(r, weights) for k, r in rows.items()}
    assert min(rates.values()) == upper == lower
    ceiling = tuple(dot(dual, c) for c in zip(*matrix))
    assert max(ceiling) == upper
    print("exact maximin", upper, "rounds", i+1, "rows", len(matrix))
    print("step ranks (zero is abstain), weights", nonzero(weights))
    print("rates", *(f"{k}={v}" for k, v in rates.items()))
    print("dual", [(names[j], value) for j, value in nonzero(dual)])
    print("checked", len(ceiling), "pure scores, tight", ceiling.count(upper))
    if upper > 0 and adj == 0 and rates["full"] < F(1, 20):
        game(panels, levels, stage, F(1, 20))


def main():
    v, p, q = solve([(0, 1, 0), (0, 0, 1)])
    assert v == F(1, 2) and p == (0, v, v) and q == (v, v)
    assert solve([(0, 1, -1), (0, -1, 1)])[0] == 0
    assert solve([(-1, -1, 0), (0, 1, -2)])[0] == F(-1, 2)
    data = delay.load(*sys.argv[1:])
    panels = {s: {g: delay.graph_for(data, g, s) for g in data[2] if data[2][g]}
              for s in [0, -5000, -500, 500]}
    values = {v for p in panels.values() for g in p.values() for r in g.values()
              for pair in r.values() for v in pair}
    panels["values"] = values
    panels["reduced"] = {k: row for k, row in panels[0]["199"].items() if k != delay.PIVOT}
    levels = sorted(v for v in values if v > 2)
    for func in (delay.hard, delay.grade):
        scores = [F(0)]+[F(func(x)) for x in levels]
        weights = [1-scores[-1]]+[b-a for a, b in zip(scores, scores[1:])]
        rows = oracle(panels, levels, weights, 3, F(0), True)
        rates = [dot(row, weights) for row in rows.values()]
        if func == delay.hard:
            assert rates == [0, F(-1, 11), F(-1, 14), F(-2, 15), 0, F(-1, 14)]
        else:
            assert [round(float(v), 6) for v in rates[:3]] == [0.018710, -0.065969, -0.048330]
    print("fixture, hard and graded checks passed")
    for stage in [1, 2, 3]:
        game(panels, levels, stage)


if __name__ == "__main__":
    main()
