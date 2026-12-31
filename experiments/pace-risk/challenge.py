"""FL269. Find recorded gaps before looking up the end or feeding labels."""
from bisect import bisect_left, bisect_right
from collections import Counter
from functools import cache
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import localgap as lg
import nonfeed as nf
import coverage as cv

H = 15000000


def gaps(seq, t, p):
    """Onsets by +15 s, completions by +15 s, and completions incl. prior."""
    assert 300000 <= p <= 2000000
    a, b = bisect_left(seq, t), bisect_right(seq, t+H)
    assert a and seq[-1] > t+H+2*p
    starts = [seq[k] for k in range(a-1, b) if seq[k+1]-seq[k] > 2*p]
    hits = (int(any(d >= t for d in starts)),
            int(any(t <= d <= t+H-2*p for d in starts)),
            int(any(t < d+2*p <= t+H for d in starts)))
    region = seq[a-1:bisect_right(seq, t+H+2*p)]
    naive = [d for d in region if d <= t+H and not any(d < u <= d+2*p for u in region)]
    assert starts == naive
    assert hits == (int(bool([d for d in naive if d >= t])),
                    int(bool([d for d in naive if d >= t and d+2*p <= t+H])),
                    int(bool([d for d in naive if 0 < d+2*p-t <= H])))
    return hits


def fixture():
    m = 1000000
    def check(times, expected):
        assert gaps([m*x for x in times], 0, m) == expected
    check(range(-2, 21, 2), (0, 0, 0))
    check([-2, 0, 19], (1, 1, 1))
    check([*range(-1, 14), 19], (1, 1, 1))
    check([*range(-1, 16), 19], (1, 0, 0))
    check([-1, *range(2, 20)], (0, 0, 1))
    check([-2, *range(1, 20)], (0, 0, 0))


def blind(depths, motion, hist, dots, full):
    @cache
    def point(tag, clock):
        t = int(clock-depths[tag][2])*1000
        seq = dots[tag]
        k = bisect_left(seq, t)
        assert k >= 6
        prior = [seq[j]-seq[j-1] for j in range(k-5, k)]
        p = sorted(prior)[2]
        assert 0 < t-seq[k-1] <= p
        return tuple(prior+[t-seq[k-1]]), p, gaps(seq, t, p)+(gaps(full[tag], t, p)[0],)
    table = {}
    times = {}
    for g, links in hist.items():
        for edge, value in links.items():
            a, b = edge
            u, v = motion[g][edge][:2]
            x, p, y = point(b[0], u)
            z, _, w = point(b[0], v)
            cost, cap = int(value[0]), bool(value[-1])
            dif = [abs(i-j) for i, j in zip(x, z)]
            assert sum(dif) == cost and (max(dif) <= p) == cap
            table.setdefault(g, {})[edge] = (cost, y, w, cap)
            times[g, edge] = ((b[0], a[3], u, p), (b[0], b[1], v, point(b[0], v)[1]))
    return table, times


def unmask(audio, depths, dots, table, times, labels):
    windows = {}
    ends = set()
    final = set()
    for g, links in table.items():
        for edge, (_, y, z, _) in links.items():
            for side, (tag, j, when, p), mark, hit in zip(
                    ("case", "control"), times[g, edge], labels[g][edge], (y, z)):
                kind = ("none", "adjacent", "remaining")[mark[1]+2*mark[2]]
                key = (side, tag, j, when)
                assert windows.setdefault(key, (kind, *hit)) == (kind, *hit)
                if mark[2]:
                    ends.add((tag, j))
                    seq = dots[tag]
                    t = int(when-depths[tag][2])*1000
                    end = int(audio[tag][3][j-1][1]-depths[tag][2])*1000
                    assert lg.support(seq, t, end, p) == (1, 1, "single")
                    d = seq[bisect_left(seq, max(t, end-500000))]
                    final.add((tag, d))
                    assert hit[0] or d > t+H
    print("remaining distinct windows, printed ends, candidate detections",
          sum(v[0] == "remaining" for v in windows.values()), len(ends), len(final))
    print("distinct windows role label onset complete with-prior all-times n")
    for k, count in sorted(Counter((key[0], *val) for key, val in windows.items()).items()):
        print(*k, count)


def assign(graphs, key):
    parts = [nf.solve(graph, True) for graph in graphs.values() if graph]
    n, cost, lo, hi, bestlo, besthi = nf.total(parts)
    result = nf.co.summary([nf.co.frontier(gr) for gr in graphs.values() if gr])
    assert (n, cost, lo, hi) == result[:4]
    pairs = [(a, b) for a, b, _ in result[-1]]
    assert (bestlo, besthi) == (min(a-b for a, b in pairs), max(a-b for a, b in pairs))
    print(key, n, lo, hi, pairs)
    return n, lo, bestlo


def check(table, labels, cap):
    def graphs(idx, subset=None):
        out = {}
        for g, graph in table.items():
            for edge, (cost, y, z, flag) in graph.items():
                if cap and not flag:
                    continue
                a, b = y[idx], z[idx]
                if subset is not None:
                    y0, z0 = labels[g][edge]
                    a *= int(y0[1]+2*y0[2] == subset)
                    b *= int(z0[1]+2*z0[2] == subset)
                out.setdefault(g, {})[edge] = (cost, a, b, 0, flag)
        return out
    print("cap" if cap else "history", "n low high closest(case, control)")
    passed = []
    for i, name in enumerate(("onset", "complete", "with-prior", "all-times")):
        panel = graphs(i)
        n, lo, best = assign(panel, name)
        assert n == (14 if cap else 15)
        deletions = {}
        for g in sorted(panel):
            assign({g:panel[g]}, "  "+g)
            deletions[g] = assign({k:v for k, v in panel.items() if k != g}, "  without-"+g)[2]
        drop = {k:{e:v for e, v in graph.items() if e[0] != nf.co.PIVOT} for k, graph in panel.items()}
        pivot = assign(drop, "  without-pivot")[2]
        if i == 0:
            passed.extend([len(panel) == 3, best >= 2, min(deletions.values()) > 0,
                           pivot > 0, not cap or lo > 0])
        if i in (1, 3):
            passed.append(deletions["199"] > 0)
    for code, name in enumerate(("none", "adjacent", "remaining")):
        assign(graphs(0, code), "onset-"+name)
    print("decisions groups size omissions pivot bounds fixed-outside full-outside", *passed)
    return all(passed)


def main(archive, listing, supp):
    assert __debug__
    fixture()
    audio, depths, motion, hist, labels = nf.load(archive, listing, supp)
    tags = {b[0] for graph in hist.values() for _, b in graph}
    reader, _, _, _ = nf.co.load(archive, listing)
    names = {f'"{k}"'.encode():k[5:] for k in reader.SONAR if k[5:] in tags}
    dots, full = cv.streams(listing, names)
    table, times = blind(depths, motion, hist, dots, full)
    unmask(audio, depths, dots, table, times, labels)
    gates = [check(table, labels, cap) for cap in (False, True)]
    print("history cap joint", *gates, all(gates))


if __name__ == "__main__":
    main(*sys.argv[1:])
