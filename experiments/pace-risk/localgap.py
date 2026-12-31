"""FL268 stage two. A local detection gap at the same non-transition ending."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nonfeed as nf
import coverage as cv

SECOND = 1000000


def support(seq, time, end, p):
    assert 0 < end-time <= 15*SECOND and 300000 <= p <= 2*SECOND
    left, right = max(time, end-SECOND//2), end+SECOND//2
    lo, hi = bisect_left(seq, left), bisect_right(seq, right)
    status = set()
    for k in range(lo, hi):
        expiry = seq[k]+2*p
        assert expiry <= time+20*SECOND
        if k+1 == len(seq):
            status.update((0, 1))
        else:
            status.add(int(seq[k+1] > expiry))
    # Check by testing every subsequent event in the relevant closed window.
    # The next outside point certifies a positive has a right bracket.
    region = seq[max(0, lo-2):bisect_right(seq, right+2*p)+2]
    direct = set()
    for t in region:
        if time <= t and abs(t-end) <= SECOND//2:
            if any(t < u <= t+2*p for u in region):
                direct.add(0)
            elif any(u > t+2*p for u in region):
                direct.add(1)
            else:
                direct.update((0, 1))
    assert status == direct
    if not status:
        return 0, 1, "absent"
    return min(status), max(status), "multiple" if hi-lo > 1 else "single"


def fixture():
    # One follower exactly two periods later fails. Later by one tick passes.
    assert support([0, 1000000, 2000000], 0, SECOND, 500000)[:2] == (0, 0)
    assert support([0, 1000000, 2000001], 0, SECOND, 500000)[:2] == (1, 1)
    assert support([500000, 1500000, 3000000], 0, SECOND, 500000) == (0, 1, "multiple")
    assert support([SECOND], 0, SECOND, 500000)[:2] == (0, 1)
    assert support([], 0, SECOND, 500000) == (0, 1, "absent")


def attach(audio, depths, motion, dots, history, labels):
    tagged = {}
    observed = {}
    @cache
    def prefix(tag, clock):
        seq = dots[tag]
        t = int(clock-depths[tag][2])*1000
        i = bisect_left(seq, t)
        assert i >= 6
        gaps = [seq[k]-seq[k-1] for k in range(i-5, i)]
        return t, gaps+[t-seq[i-1]], sorted(gaps)[2]

    def read(tag, run, t, median, eligible, side):
        if not eligible:
            return (0, 0)
        end = int(audio[tag][3][run-1][1]-depths[tag][2])*1000
        a, b, kind = support(dots[tag], t, end, median)
        observed[side, tag, run, t] = (kind, a, b)
        return a, b

    for g, edges in nf.recode(labels, history).items():
        tagged[g] = dst = {}
        for (case, ctrl), (cost, y, z, _, cap) in edges.items():
            b, j = ctrl
            time, other, *_ = motion[g][case, ctrl]
            t, x, p = prefix(b, time)
            u, h, q = prefix(b, other)
            change = [abs(i-k) for i, k in zip(x, h)]
            assert sum(change) == cost and (max(change) <= p) == cap
            c, d = read(b, case[3], t, p, y, "case")
            e, f = read(b, j, u, q, z, "control")
            dst[case, ctrl] = (cost, y-z, c, d, e, f, cap)
    print("distinct non-transition windows by role candidates lower upper")
    print(sorted(Counter((key[0], *value) for key, value in observed.items()).items()))
    return tagged


def alternatives(graph):
    m = nf.co.cardinality(graph)
    menu = defaultdict(list)
    for (case, ctrl), value in graph.items():
        menu[case].append((ctrl, value))
    rows = sorted(menu.values(), key=len)

    def walk(i, chosen, acc):
        if len(chosen) == m:
            yield acc
            return
        if len(rows)-i < m-len(chosen):
            return
        for ctrl, values in rows[i]:
            if ctrl not in chosen:
                yield from walk(i+1, chosen | {ctrl},
                                tuple(a+b for a, b in zip(acc, values[:6])))
        yield from walk(i+1, chosen, acc)
    result = set(walk(0, set(), (0,)*6))
    # Confirm both adversarial gap recodings by a separate exact optimizer.
    for i, j in ((2, 5), (3, 4)):
        edges = {k:(v[0], v[i], v[j], 0, v[-1]) for k, v in graph.items()}
        n, cost, lo, hi, bestlo, besthi = nf.solve(edges, True)
        assert m == n and min(r[0] for r in result) == cost
        for pool, a, b in ((result, lo, hi), ([r for r in result if r[0] == cost], bestlo, besthi)):
            assert min(r[i]-r[j] for r in pool) == a and max(r[i]-r[j] for r in pool) == b
    return m, result


def pool(parts):
    data = {(0,)*6}
    n = 0
    for m, options in parts:
        n += m
        data = {tuple(a+b for a, b in zip(x, y)) for x in data for y in options}
    best = min(v[0] for v in data)
    low = min(v[2]-v[5] for v in data)
    high = max(v[3]-v[4] for v in data)
    attached = sorted({(y, a-d, b-c, (a, b), (c, d))
                       for cost, y, a, b, c, d in data if cost == best})
    by_label = {}
    for _, y, a, b, c, d in sorted(data):
        prev = by_label.get(y, (n, -n))
        by_label[y] = (min(prev[0], a-d), max(prev[1], b-c))
    return n, best, (low, high), attached, sorted(by_label.items())


def print_pool(name, parts, show=True):
    n, best, bounds, attached, curve = pool(parts)
    print(name, n, best, bounds, attached)
    if show:
        print("annotation excess -> joint bounds", curve)
    return n, bounds[0], min(r[1] for r in attached)


def report(tagged, tight):
    rows = {g:{e:v for e, v in graph.items() if not tight or v[-1]}
            for g, graph in tagged.items()}
    parts = {g:alternatives(graph) for g, graph in rows.items() if graph}
    print("cap" if tight else "history")
    for g in sorted(parts):
        print_pool(g, [parts[g]], False)
    n, lo, best = print_pool("all", list(parts.values()))
    drops = []
    for key in sorted(parts):
        drops.append(print_pool("without-"+key, [p for g, p in parts.items() if g != key], False)[2])
    removed = [{e:v for e, v in graph.items() if e[0] != nf.co.PIVOT} for graph in rows.values()]
    drops.append(print_pool("without-pivot", [alternatives(g) for g in removed if g], False)[2])
    assert n == (14 if tight else 15)
    return len(parts) >= 3 and n >= 12 and best > 0 and min(drops) > 0 and (not tight or lo > 0)


def main(archive, listing, supp):
    assert __debug__
    fixture()
    audio, depths, motion, hist, labels = nf.load(archive, listing, supp)
    tags = {b[0] for graph in hist.values() for _, b in graph}
    reader, _, _, _ = nf.co.load(archive, listing)
    names = {f'"{k}"'.encode():k[5:] for k in reader.SONAR if k[5:] in tags}
    dots, _ = cv.streams(listing, names)
    graph = attach(audio, depths, motion, dots, hist, labels)
    print("n cost (any lo hi) closest [(annotated lo hi (case lo hi) (control lo hi))]")
    gates = [report(graph, tight) for tight in (False, True)]
    print("history cap gates", *gates, "joint", all(gates))


if __name__ == "__main__":
    main(*sys.argv[1:])
