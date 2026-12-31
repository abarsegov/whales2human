"""FL212. Robustness on the archive millisecond grid across deployments."""

from bisect import bisect_right
from fractions import Fraction as F
from itertools import accumulate, product
from math import prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import delay
import scale


def key(graph):
    return tuple((k, tuple(sorted(row.items()))) for k, row in sorted(graph.items()))


def values(graph):
    return {v for row in graph.values() for pair in row.values() for v in pair}


def build(data):
    names = tuple(k for k, g in data[2].items() if g)
    panels = {s: {g: delay.graph_for(data, g, s) for g in names}
              for s in [0, -5000, -500, 500]}
    panels["values"] = set().union(*(values(g) for p in panels.values() for g in p.values()))
    panels["reduced"] = {k: r for k, r in panels[0]["199"].items() if k != delay.PIVOT}
    original = sorted(d for d in panels["values"] if d > 2)
    menus = {g: [] for g in names}
    index = {g: {} for g in names}
    patterns = {}
    for s in range(-500, 501):
        items = []
        for g in names:
            graph = delay.graph_for(data, g, s)
            signature = key(graph)
            if signature not in index[g]:
                index[g][signature] = len(menus[g])
                menus[g].append(graph)
                panels["values"].update(values(graph))
            items.append(index[g][signature])
        patterns.setdefault(tuple(items), s)
    print("group graph counts", [(g, len(m)) for g, m in menus.items()])
    print("distinct common, independent", len(patterns), prod(map(len, menus.values())))
    return panels, original, menus, patterns


def clock_row(menus, patterns, score, levels, separate, check):
    # Keep the matching itself alongside every minimal sum.
    results = []
    for graphs in menus.values():
        group = []
        for graph in graphs:
            pairs = scale.matching(graph, score, -1, check)
            group.append((len(pairs), sum(score[x]-score[y] for x, y in pairs), pairs))
        results.append(group)

    def loss(pattern):
        parts = [group[i] for group, i in zip(results, pattern, strict=True)]
        return F(sum(v for _, v, _ in parts), sum(n for n, _, _ in parts))

    if separate:
        choices = []
        for group in results:
            smallest = {}
            for i, (n, v, _) in enumerate(group):
                if n not in smallest or v < group[smallest[n]][1]:
                    smallest[n] = i
            choices.append(list(smallest.values()))
        candidates = product(*choices)
    else:
        candidates = iter(patterns)
    best = min(candidates, key=loss)
    pairs = [pair for group, i in zip(results, best, strict=True) for pair in group[i][2]]
    rate = loss(best)
    if check:
        if separate and prod(map(len, results)) <= 500000:
            direct = min(F(sum(v for _, v, _ in batch), sum(n for n, _, _ in batch))
                         for batch in product(*results))
            assert direct == rate
        if not separate:
            assert rate == min(map(loss, patterns))
        assert rate == F(sum(score[x]-score[y] for x, y in pairs), len(pairs))
    return scale.vector(pairs, levels), rate


def separation(data, levels, w, mode, adj, check=False):
    panels, _, menus, patterns = data
    rows = scale.oracle(panels, levels, w, 3 if mode == "ends" else 2, adj, check)
    if mode != "ends":
        cdf = list(accumulate(w))
        score = {d: cdf[bisect_right(levels, d)]-w[0] for d in panels["values"]}
        row, rate = clock_row(menus, patterns, score, levels, mode == "independent", check)
        assert rate == scale.dot(w, row)
        rows["clock"] = row
    return rows


def certify(data, levels, mode, adj=F(0)):
    w = (F(1),)+(F(0),)*len(levels)
    rows, names = [], []
    lower, upper = F(-3), F(3)
    for i in range(300):
        new = separation(data, levels, w, mode, adj)
        achieved = min(scale.dot(w, r) for r in new.values())
        lower = max(lower, achieved)
        if rows and achieved == upper:
            break
        for name, r in new.items():
            if r not in rows:
                names.append(name)
                rows.append(r)
        try:
            upper, w, dual = scale.solve(rows)
        except RuntimeError:
            print("pivot cap", mode, lower, upper)
            return
    else:
        print("round cap", mode, lower, upper)
        return
    final = separation(data, levels, w, mode, adj, True)
    rates = {k: scale.dot(w, r) for k, r in final.items()}
    assert min(rates.values()) == upper == lower
    assert max(scale.dot(dual, c) for c in zip(*rows)) == upper
    print(mode, "adj", adj, "value", upper, "rounds", i+1, "pure", len(w),
          "opt", scale.nonzero(w))
    print("rates", *(f"{k}={v}" for k, v in rates.items()))
    print("dual", [(names[j], value) for j, value in scale.nonzero(dual)])
    if not adj and upper > 0 and rates["full"] < F(1, 20):
        certify(data, levels, mode, F(1, 20))
    return upper


def main():
    data = build(delay.load(*sys.argv[1:]))
    original = data[1]
    assert len(original) == 78
    fixed = [F(0)]*79
    fixed[14], fixed[78] = F(14, 71), F(57, 71)
    modes = ["ends", "common", "independent"]
    for mode in modes:
        rows = separation(data, original, fixed, mode, F(0), True)
        print("fixed", mode, *(f"{k}={scale.dot(fixed, r)}" for k, r in rows.items()))
        if mode == "ends":
            assert min(scale.dot(fixed, r) for r in rows.values()) == F(1, 71)
    full = sorted(d for d in data[0]["values"] if d > 2)
    capped = sorted({min(F(3), d) for d in full})
    results = []
    for name, levels in [("unrestricted", full), ("capped", capped)]:
        print(name)
        values_out = [certify(data, levels, m) for m in modes]
        results.append(values_out)
        if None not in values_out:
            assert values_out[0] >= values_out[1] >= values_out[2]
    if results[0][0] is not None:
        assert results[0][0] == F(1, 71)
    assert all(a is None or b is None or a >= b for a, b in zip(*results))


if __name__ == "__main__":
    main()
