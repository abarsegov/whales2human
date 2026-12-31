"""FL213. Direct order witness, with independent grid eligibility checks."""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import pairwise, product
from math import prod
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import delay


def read_again(data, label, shift):
    audio, depths, graph, marks = data

    def observe(b, run, age):
        left, right = audio[b][3][run-1]
        zero = depths[b][2]
        if age < 0 or age >= right-left:
            return None
        t = 1000*(left+age-zero)
        trace = marks[b]
        end = bisect_right(trace, t-1)
        start = bisect_left(trace, (left-zero)*1000)
        if end-start < 6 or len(trace)-end < 2:
            return None
        history = trace[end-6:end]
        gaps = [v-u for u, v in pairwise(history)]
        if any(g < 300000 or g > 2000000 for g in gaps):
            return None
        p = median(gaps)
        if history[-1]+p < t or trace[-1] <= history[-1]+(5*p)//2:
            return None
        count = bisect_right(trace, history[-1]+(3*p)//2)-end
        if not count:
            return F(0)
        return (F(trace[end]-history[-1], p)
                + F(trace[end+1]-trace[end], p))

    out = defaultdict(dict)
    for key, candidates in graph[label].items():
        a, b, rank, j = key
        age = (audio[a][2][rank-1]-audio[b][3][j-1][0])+shift
        first = observe(b, j, age)
        for ctrl in candidates:
            second = observe(*ctrl, age)
            if first is not None and second is not None:
                out[key][ctrl] = (first, second)
    assert dict(out) == delay.graph_for(data, label, shift)
    return dict(out)


def severity(d):
    return max(F(0), d-2)


def le(a, b):
    return all(x <= y for x, y in zip(a, b, strict=True))


def retain(table, v, edges):
    if any(le(v, w) for w in table):
        return
    for w in list(table):
        if le(w, v):
            del table[w]
    table[v] = edges
    if len(table) > 100000:
        raise RuntimeError("frontier cap")


def frontier(g):
    # Given a case set, the sorted case list is fixed. A better control
    # list stays better under every common extension by unused controls.
    columns = defaultdict(list)
    for case, row in g.items():
        assert len({v[0] for v in row.values()}) <= 1  # fixtures include isolated cases
        for ctrl, (_, y) in row.items():
            columns[ctrl].append((case, severity(y)))
    states = {frozenset(): {(): ()}}
    for ctrl, choices in columns.items():
        nxt = {k: v.copy() for k, v in states.items()}
        for used, old in states.items():
            for case, value in choices:
                if case in used:
                    continue
                tab = nxt.setdefault(used | {case}, {})
                for v, edges in old.items():
                    retain(tab, tuple(sorted(v+(value,))), edges+((case, ctrl),))
        states = nxt
    n = max(map(len, states))
    assert delay.bounds({k: dict.fromkeys(row, 0) for k, row in g.items()})[0] == n
    return [links for k, v in states.items() if len(k) == n for links in v.values()]


def brute(g):
    possible = []
    for picks in product(*([None, *row] for row in g.values())):
        links = tuple((k, c) for k, c in zip(g, picks) if c is not None)
        if len(set(picks)-{None}) == len(links):
            possible.append(links)
    size = max(map(len, possible))
    return [z for z in possible if len(z) == size]


def lists(g, links):
    assert len({k for k, _ in links}) == len({c for _, c in links}) == len(links)
    return tuple(tuple(sorted(severity(g[k][c][j]) for k, c in links)) for j in (0, 1))


def fixtures():
    for mask in range(1 << 6):
        g = {k: {c: (3+k, 2+(c+2*k) % 4) for c in range(3)
                 if mask & (1 << (3*k+c))} for k in range(2)}
        full, kept = brute(g), frontier(g)
        for z in full:
            a, b = lists(g, z)
            assert any({k for k, _ in z} == {k for k, _ in candidate}
                       and le(b, lists(g, candidate)[1]) for candidate in kept)
        assert all(set(x) in [set(z) for z in full] for x in kept)


def intervals(s):
    out = []
    for i in sorted(s):
        if not out or i > out[-1][1]+1:
            out.append([i, i])
        else:
            out[-1][1] = i
    return out


def candidates(g, frontiers):
    if prod(map(len, frontiers)) > 2000000:
        raise RuntimeError("product cap")
    found = {}
    for match in product(*frontiers):
        links = sum(match, ())
        x, y = lists(g, links)
        if le(x, y):
            pivot = any(k == delay.PIVOT for k, _ in links)
            found.setdefault(pivot, links)
            if len(found) == 2:
                break
    return found


def index(g):
    return frozenset((k, c, x, y) for k, row in g.items() for c, (x, y) in row.items())


def edge_set(g):
    return {(k, c) for k, row in g.items() for c in row}


def main():
    fixtures()
    data = delay.load(*sys.argv[1:])
    groups = [g for g in data[2] if data[2][g]]
    graphs, cache, seen, good = {}, {}, {}, {}
    for shift in range(-500, 501):
        parts = [read_again(data, g, shift) for g in groups]
        graph = {k: r for part in parts for k, r in part.items()}
        graphs[shift] = graph
        identity = tuple(map(index, parts))
        if identity not in seen:
            for key, part in zip(identity, parts):
                if key not in cache:
                    cache[key] = frontier(part)
            seen[identity] = candidates(graph, [cache[key] for key in identity])
        if seen[identity]:
            good[shift] = seen[identity]
    print("grid, joint graphs, group graphs, witnesses", len(graphs), len(seen),
          len(cache), len(good))
    assert len(seen) == 91 and len(cache) == 96
    print("intervals inclusive ms", intervals(good))
    print("with pivot", intervals(s for s, d in good.items() if True in d))
    print("without pivot", intervals(s for s, d in good.items() if False in d))
    print("nominal edge set", intervals(s for s in good
                                        if edge_set(graphs[s]) == edge_set(graphs[0])))
    assert good
    nearest = min(good, key=lambda s: (abs(s), s))
    g = graphs[nearest]
    nominal = graphs[0]
    links = next(iter(good[nearest].values()))
    x, y = lists(g, links)
    count = sum(delay.bounds({k: dict.fromkeys(r, 0) for k, r in g.items() if k[1][:3] == name})[0]
                for name in data[2] if data[2][name])
    assert count == len(links)
    print("closest ms, cardinality, pivot", nearest, count, any(k == delay.PIVOT for k, _ in links))
    for name, old, new in [("cases", set(nominal), set(g)),
                           ("edges", edge_set(nominal), edge_set(g))]:
        print(name, "nominal, shifted, retained, lost, added", len(old), len(new),
              len(old & new), len(old-new), len(new-old))
    print("witness edges also present at nominal", len(set(links) & edge_set(nominal)))
    assert le(x, y)
    print("sorted case less, equal, greater", sum(a < b for a, b in zip(x, y)),
          sum(a == b for a, b in zip(x, y)), sum(a > b for a, b in zip(x, y)))
    # Merge common jump points. Aggregate numbers remaining in each tail.
    tails = [(sum(a >= t for a in x), sum(b >= t for b in y))
             for t in sorted(set(x+y)) if t > 0]
    assert all(u <= v for u, v in tails)
    print("case/control counts at ordered positive steps", tails)
    print("all 64 fixture graphs, eligibility, cardinality and order checks passed")


if __name__ == "__main__":
    main()
