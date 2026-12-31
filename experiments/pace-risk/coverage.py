"""FL224. Time without a recent mark anywhere in the next 15 seconds."""

from bisect import bisect_left
from collections import defaultdict
from functools import cache
from math import isfinite
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls as co
import duration as dur

H = 15000000


def streams(listing, names):
    full = {n: set() for n in names}
    main = {n: set() for n in names}
    with open(listing, "rb") as f:
        next(f)
        for line in f:
            _, t, k, z = line.split()
            if k not in names or t == b"NA" or not isfinite(float(t)):
                continue
            time = round(float(t)*1000000)
            full[k].add(time)
            if z != b"NA" and isfinite(float(z)):
                main[k].add(time)
    return [{names[n]: sorted(v) for n, v in seq.items()} for seq in (main, full)]


def uncovered(last, follow, span):
    # Relative microsecond clock. Length is independent of inclusion at a point.
    assert -span <= last < 0 and all(0 <= p < H for p in follow)
    points = [last] + follow
    gap = sum(max(0, b-a-span) for a, b in zip(points, follow+[H]))
    union, stop = 0, 0
    for a in points:
        u, v = max(0, a), min(H, a+span)
        union += max(0, v-max(stop, u))
        stop = max(stop, v)
    assert 0 <= gap <= H and H-union == gap
    return gap


def table(graphs, motion, depths, main, seq):
    @cache
    def window(tag, issue):
        marks = main[tag]
        t = int(issue-depths[tag][2])*1000
        i = bisect_left(marks, t)
        assert i >= 6
        intervals = [marks[j]-marks[j-1] for j in range(i-5, i)]
        period = sorted(intervals)[2]
        assert 300000 <= min(intervals) <= max(intervals) <= 2000000
        assert t-marks[i-1] <= period
        later = seq[tag]
        a, b = bisect_left(later, t), bisect_left(later, t+H)
        inside = [p-t for p in later[a:b]]
        return intervals+[t-marks[i-1]], uncovered(marks[i-1]-t, inside, 2*period), b-a

    windows = set()
    data = {}
    for g, graph in graphs.items():
        data[g] = dst = {}
        for (case, ctrl), (cost, dt, y, z, cap) in graph.items():
            t, c, *_ = motion["prior"][g][case, ctrl]
            b = case[1]
            x, lost, n = window(b, t)
            h, base, m = window(b, c)
            windows.update([(b, t), (b, c)])
            delta = [abs(u-v) for u, v in zip(x, h)]
            assert (sum(delta), max(delta) <= sorted(x[:5])[2]) == (cost, cap)
            dst[case, ctrl] = (cost, lost-base, m-n, dt, cap)
    missing = sum(seq[b][-1] < int(t-depths[b][2])*1000+H for b, t in windows)
    print("unique tag-issues", len(windows), "not bracketed", missing)
    return data


def summary(label, graphs):
    results = [dur.solve(r) for r in graphs if r]
    assert all(r[7] == 1 and r[4] == r[5] and r[8] == r[9] for r in results)
    n, _, lo, hi, score, _, _, _, count, _, dt, _ = map(sum, zip(*results))
    print(label, n, score, (lo, hi), f"{score/n/1e6:+.5f}", count, dt)
    return n, score, count, dt


def breakdown(graphs, target):
    out = defaultdict(lambda: [0]*4)
    for graph in graphs:
        n, pool = dur.enumerate_rows(graph)
        best = min(row[0] for row in pool)
        for (a, b), (cost, d, k, dt, _) in graph.items():
            sub = {e: v for e, v in graph.items() if e[0] != a and e[1] != b}
            size, rows = dur.enumerate_rows(sub)
            if size+1 == n and cost+min(x[0] for x in rows) == best:
                label = "case" if dt > 0 else ("control" if dt < 0 else "equal")
                out[label] = list(map(sum, zip(out[label], [1, d, k, dt])))
    assert tuple(map(sum, zip(*out.values()))) == target
    print("earlier-end N uncovered-us count-diff archived-ms", sorted(out.items()))


def report(graphs):
    print("sample N best-us any-us best-mean-s count-diff archived-ms")
    for g in sorted(graphs):
        summary(g, [graphs[g]])
    all_rows = list(graphs.values())
    pooled = summary("pooled", all_rows)
    assert pooled[0] == 15 and pooled[3] == 23750
    breakdown(all_rows, pooled)
    drops = [summary("without-"+k, [graph for g, graph in graphs.items() if g != k])
             for k in sorted(graphs)]
    drops.append(summary("without-pivot", [{e: v for e, v in r.items() if e[0] != co.PIVOT}
                                           for r in all_rows]))
    cap = summary("cap", [{e: v for e, v in r.items() if v[-1]} for r in all_rows])
    assert cap[0] == 14 and cap[3] == 22250
    n, score = pooled[:2]
    return n >= 12 and len(graphs) >= 3 and score >= n*1000000 and min(
        d[1] for d in drops+[cap]) > 0


def main():
    beat = 1000000
    assert uncovered(-beat, [], 2*beat) == 14*beat
    assert uncovered(-beat, list(range(0, H, beat)), 2*beat) == 0
    assert uncovered(-beat, list(range(beat, H, 2*beat)), 2*beat) == 0
    assert uncovered(-beat, [0, H-1], 2*beat) == H-2*beat-1
    reader, audit, audio, depths = co.load(*sys.argv[1:])
    motion = co.build(audio, depths, audit)
    history = co.histories(audio, depths, motion, reader, sys.argv[2])
    graphs = dur.table(audio, motion, history)
    tags = {b[0] for r in graphs.values() for _, b in r}
    names = {f'"{k}"'.encode(): k[5:] for k in reader.SONAR if k[5:] in tags}
    regular, every = streams(sys.argv[2], names)
    gates = []
    for label, seq in [("finite-depth", regular), ("finite-time", every)]:
        print(label)
        gates.append(report(table(graphs, motion, depths, regular, seq)))
    print("practical", gates, "gap tails and interval unions checked")


if __name__ == "__main__":
    main()
