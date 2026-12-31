"""FL214. Retain only nominal links when recomputing the decision histories."""

from bisect import bisect_left
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import delay
import clock
import order


def intersection(later, original):
    out = {}
    for k in original.keys() & later.keys():
        row = {c: later[k][c] for c in later[k] if c in original[k]}
        if row:
            out[k] = row
    return dict(sorted(out.items()))


def location(data):
    audio, depths, _, marks = data
    a, b, rank, j = delay.PIVOT
    time = audio[a][2][rank-1]
    local = (time-depths[b][2])*1000
    before = bisect_left(marks[b], local)
    first = (marks[b][before]-local)//1000+1
    end = audio[b][3][j-1][1]-time
    print("pivot first grid ms after detection and first outside", first, end)
    assert first == 482 and end == 500


def form(groups):
    return {k: r for g in groups.values() for k, r in g.items()}


def show(groups, label, witnesses):
    subsets = list(groups.values())
    print(label, "order witness", bool(witnesses))
    for func in (delay.hard, delay.grade):
        n, lo, hi = delay.combine(delay.apply(g, func) for g in subsets)
        print(label, func.__name__, n, f"{float(lo/n):+.6f}", f"{float(hi/n):+.6f}")


def main():
    data = delay.load(*sys.argv[1:])
    location(data)
    names = tuple(g for g, graph in data[2].items() if graph)
    panels = {s: {g: delay.graph_for(data, g, s) for g in names}
              for s in [0, -5000, -500, 500]}
    panels["values"] = set().union(*(clock.values(g) for p in panels.values() for g in p.values()))
    panels["reduced"] = {k: r for k, r in panels[0]["199"].items() if k != delay.PIVOT}
    base = panels[0]
    links = order.edge_set(form(base))
    menus = {g: [] for g in names}
    lookup = {g: {} for g in names}
    fronts, found = {}, {}
    windows = {"482": {}, "all-links": {}, "same-size": {}, "whole": {}}
    counts = dict.fromkeys(windows, 0)
    direct = []
    target_sizes = [delay.bounds({k: dict.fromkeys(r, 0) for k, r in g.items()})[0]
                    for g in base.values()]
    print("nominal cardinalities", target_sizes)
    for s in range(-500, 501):
        raw = {g: delay.graph_for(data, g, s) for g in names}
        graphs = {g: intersection(raw[g], base[g]) for g in names}
        ids = []
        for g in names:
            sig = order.index(graphs[g])
            if sig not in lookup[g]:
                i = len(menus[g])
                menus[g].append(graphs[g])
                lookup[g][sig] = i
                fronts[g, i] = order.frontier(graphs[g])
            panels["values"].update(clock.values(raw[g]))
            ids.append(lookup[g][sig])
        pattern = tuple(ids)
        front = [fronts[g, i] for g, i in zip(names, ids)]
        sizes = [len(x[0]) for x in front]
        assert sum(sizes)
        if pattern not in found:
            found[pattern] = order.candidates(form(graphs), front)
        if found[pattern]:
            direct.append(s)
        tests = (s == 482, order.edge_set(form(graphs)) == links, sizes == target_sizes, True)
        for mode, take in zip(windows, tests):
            if take:
                windows[mode].setdefault(pattern, s)
                counts[mode] += 1
        if s == 482:
            shifted = order.edge_set(form(raw))
            assert links <= shifted and len(shifted-links) == 1
            ((new, _),) = shifted-links
            print("gained group, pivot involvement", new[1][:3], new == delay.PIVOT)
            for name, graph in [("nominal", base), ("shifted", raw)]:
                scores = {pair[0] for pair in graph["199"][delay.PIVOT].values()}
                (d,) = scores
                print(name, "first timely", d > 0, "success", delay.hard(d))
            show(raw, "allow", order.candidates(form(raw), [order.frontier(g) for g in raw.values()]))
            show(graphs, "retain", found[pattern])
    print("direct witness on common links", order.intervals(direct))
    levels = sorted(d for d in panels["values"] if d > 2)
    for mode, grid in windows.items():
        print("scenario", mode, "shifts", counts[mode], "patterns", len(grid))
        clock.certify((panels, None, menus, grid), levels, "common")


if __name__ == "__main__":
    main()
