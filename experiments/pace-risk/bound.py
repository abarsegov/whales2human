"""FL225. Exact best-case transfer under a continuum of gap tolerances."""

from bisect import bisect_left
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls as co
import duration as dur
import coverage as cv


def gaps(windows, seq, depths):
    traces = {}
    knots = {F(1), F(2)}
    for b, t in sorted(windows):
        times = seq[b]
        ref = int(t-depths[b][2])*1000
        i = bisect_left(times, ref)
        j = bisect_left(times, ref+cv.H)
        beat = sorted(y-x for x, y in zip(times[i-6:i-1], times[i-5:i]))[2]
        a = [z-ref for z in times[i-1:j]] + [cv.H]
        assert -beat <= a[0] < 0 and i >= 6 and j < len(times)
        d = [y-x for x, y in zip(a, a[1:])]
        traces[b, t] = (beat, d)
        knots.update(F(v, beat) for v in d if v >= beat)
        for k in (F(1), F(3, 2), F(2)):
            assert sum(max(0, v-k*beat) for v in d) == cv.uncovered(a[0], a[1:-1], k*beat)
    return traces, sorted(knots)


def curves(graph, scores):
    # Enumeration order depends only on the graph. Check it again at each knot.
    table = {e: (p, scores[x]-scores[y], 0, 0, True) for e, (p, x, y) in graph.items()}
    size, rows = dur.enumerate_rows(table)
    opt = min(r[0] for r in rows)
    for focus in (False, True):
        top = max(r[1] for r in rows if not focus or r[0] == opt)
        assert dur.bound(table, focus, -1) == (-size, focus*opt, -top)
    return size, [(p, d) for p, d, _, _ in rows]


def limit(knots, values, n, start):
    value, where = max((max(row), -k) for k, row in zip(knots, values) if k >= start)
    assert value >= 0 and max(map(abs, values[-1])) == 0
    last = None
    for a, b, v, w in zip(knots, knots[1:], values, values[1:]):
        if a < start:
            continue
        for y, z in zip(v, w):
            if y > 0 and z <= 0:
                root = a+(b-a)*y/(y-z)
                assert a < root <= b and y*(b-root)+z*(root-a) == 0
                if last is None or root > last:
                    last = root
    assert (last is not None) == (value > 0)
    print("floor", start, "max-mean-us", str(value/n), "s", f"{float(value/n/10**6):.6f}",
          "first-max", str(-where), "last-positive-bound", str(last),
          "-" if last is None else f"{float(last):.6f}", "reaches-1s", value >= n*10**6)


def audit(graphs, traces, knots):
    sizes, order, values = None, None, []
    for k in knots:
        p, q = k.numerator, k.denominator
        scores = {w: sum(max(0, q*x-p*beat) for x in d)
                  for w, (beat, d) in traces.items()}
        rows = [curves(graphs[g], scores) for g in sorted(graphs)]
        all_rows = list(product(*(m for _, m in rows)))
        cost = [sum(p for p, _ in r) for r in all_rows]
        sizes_now = [n for n, _ in rows]
        if order is None:
            sizes, order = sizes_now, cost
        assert order == cost and sizes == sizes_now
        values.append([F(sum(d for _, d in r), q) for r in all_rows])
    best = [i for i, c in enumerate(order) if c == min(order)]
    assert len(best) == 1
    for label, rows in [("all", values), ("closest", [[v[best[0]]] for v in values])]:
        print(label, "group-sizes", sizes, "assignments", len(rows[0]),
              "two-period total-us", max(rows[knots.index(2)]))
        if sum(sizes) == 11:
            assert max(rows[knots.index(2)]) == -850994
        for start in (1, 2):
            limit(knots, rows, sum(sizes), start)


def main():
    reader, checker, audio, depths = co.load(*sys.argv[1:])
    motion = co.build(audio, depths, checker)
    history = co.histories(audio, depths, motion, reader, sys.argv[2])
    eligible = dur.table(audio, motion, history)
    del eligible["199"]
    assert sorted(eligible) == ["182", "255"]
    tags = {b[0] for r in eligible.values() for _, b in r}
    names = {f'"{k}"'.encode(): k[5:] for k in reader.SONAR if k[5:] in tags}
    seq, _ = cv.streams(sys.argv[2], names)
    for cap in (False, True):
        graphs = {}
        windows = set()
        for g, r in eligible.items():
            graphs[g] = {}
            for e, (p, _, _, _, ok) in r.items():
                if cap and not ok:
                    continue
                t, c, *_ = motion["prior"][g][e]
                b = e[1][0]
                graphs[g][e] = (p, (b, t), (b, c))
                windows.update([(b, t), (b, c)])
        traces, knots = gaps(windows, seq, depths)
        print("cap", cap, "windows", len(windows), "knots", len(knots))
        audit(graphs, traces, knots)
    print("exact knot optima, reverse matching, interval unions and roots checked")


if __name__ == "__main__":
    main()
