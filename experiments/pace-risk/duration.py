"""FL223. Restricted remaining regular time in the 15 s follow-up."""

from collections import defaultdict
from functools import cache
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls as co

LIMIT = 15000


def table(audio, motion, history):
    assert history["prior"] == history["parent"]
    graphs = {}
    for group, items in history["prior"].items():
        if not items:
            continue
        graphs[group] = graph = {}
        for (case, ctrl), (cost, y, z, f, cap) in items.items():
            t, c, _, _, _ = motion["prior"][group][case, ctrl]
            b, j = case[1], case[3]
            assert b == ctrl[0] and not f
            runs = audio[b][3]
            s, u = runs[j-1]
            a, v = runs[ctrl[1]-1]
            assert s < t < u and a < c < v and t-s == c-a
            x, h = int(u-t), int(v-c)
            assert (int(x <= LIMIT), int(h <= LIMIT)) == (y, z)
            d = min(h, LIMIT) - min(x, LIMIT)
            assert d == sum((x <= k)-(h <= k) for k in range(LIMIT))
            graph[case, ctrl] = (cost, d, y, z, cap)
    return graphs


def enumerate_rows(graph):
    n = co.cardinality(graph)
    options = defaultdict(list)
    for (a, b), value in graph.items():
        options[a].append((b, value))
    rows = sorted(options.values(), key=len)

    def visit(i, left, taken, cost, score, y, z):
        if not left:
            yield cost, score, y, z
            return
        if len(rows)-i < left:
            return
        for b, (p, d, r, s, _) in rows[i]:
            if b not in taken:
                yield from visit(i+1, left-1, taken | {b}, cost+p, score+d, y+r, z+s)
        yield from visit(i+1, left, taken, cost, score, y, z)

    return n, list(visit(0, n, set(), 0, 0, 0, 0))


def bound(graph, use_cost, direction):
    # Process controls, retain cases still available for the remaining rows.
    menu = defaultdict(list)
    for (a, b), (p, d, *_) in graph.items():
        menu[b].append((a, p, d))
    rows = list(menu.values())

    @cache
    def solve(i, pool):
        if i == len(rows):
            return 0, 0, 0
        best = solve(i+1, pool)
        for a, p, d in rows[i]:
            if a in pool:
                n, cost, value = solve(i+1, pool-{a})
                best = min(best, (n-1, cost+p*use_cost, value+d*direction))
        return best

    return solve(0, frozenset(a for a, _ in graph))


def solve(graph):
    n, rows = enumerate_rows(graph)
    p = min(x[0] for x in rows)
    opts = [r for r in rows if r[0] == p]
    ranges = []
    for focus, subset in enumerate((rows, opts)):
        for sign in (1, -1):
            value = sign*min(sign*r[1] for r in subset)
            assert bound(graph, focus, sign) == (-n, p*focus, value*sign)
            ranges.append(value)
    return (n, p, *ranges, len(rows), len(opts),
            min(r[2] for r in opts), max(r[2] for r in opts),
            min(r[3] for r in opts), max(r[3] for r in opts))


def line(label, results):
    out = [sum(col) for col in zip(*results)]
    for k in (6, 7):
        out[k] = 1
        for r in results:
            out[k] *= r[k]
    n, cost, lo, hi, x, h, count, ties, a, b, c, d = out
    assert n > 0
    print(label, n, cost, (lo, hi), (x, h), (count, ties), (a, b), (c, d),
          f"{x/n/1000:+.4f}")
    return out


def report(graphs, tight):
    chosen = {g: {e: v for e, v in r.items() if not tight or v[-1]}
              for g, r in graphs.items()}
    results = {g: solve(r) for g, r in chosen.items() if r}
    print("cap" if tight else "all")
    for g, row in sorted(results.items()):
        line(g, [row])
    full = line("pooled", list(results.values()))
    expected = (14, 14488918, 5) if tight else (15, 19042826, 6)
    n, p, ends = expected
    assert full[:2] == [n, p] and full[8:] == [ends, ends, 2, 2]
    drops = [line("without-"+k, [v for g, v in results.items() if g != k])
             for k in sorted(results)]
    other = [solve({e: v for e, v in r.items() if e[0] != co.PIVOT})
             for r in chosen.values() if r]
    drops.append(line("without-pivot", other))
    return full, len(results), min(r[4] for r in drops)


def main():
    toy = {(1, 2): (4, 9, 1, 0, True), (3, 2): (4, -4, 0, 1, True),
           (4, 2): (8, -9, 0, 1, True)}
    assert solve(toy)[:8] == (1, 4, -9, 9, -4, 9, 3, 2)
    reader, audit, audio, depths = co.load(*sys.argv[1:])
    motion = co.build(audio, depths, audit)
    history = co.histories(audio, depths, motion, reader, sys.argv[2])
    graphs = table(audio, motion, history)
    print("sample N cost-us any-ms best-ms assignments-(all,best) best-case best-control low-mean-s")
    full, groups, dropped = report(graphs, False)
    cap, _, _ = report(graphs, True)
    gate = (full[0] >= 12 and groups >= 3 and full[4] >= full[0]*1000
            and dropped > 0 and cap[4] > 0)
    print("practical", gate, "full-size sign all/cap", full[2] > 0, cap[2] > 0)
    print("clock, integral, binary optima, enumeration and reverse recursion checked")


if __name__ == "__main__":
    main()
