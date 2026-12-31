"""FL268. Intersect non-transition endings with prior motion and beat matching."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
import csv
from hashlib import file_digest
import io
from pathlib import Path
import sys
import zipfile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls as co
import duration as dur

ZIP = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"


def starts(archive, supplement, audit):
    names, when, _, _, labels, _ = audit.audit_columns(archive)
    u = defaultdict(list)
    for tag, t, label in zip(names, when, labels):
        if label == b"BUZZ" and np.isfinite(t):
            u[tag.decode()[5:], "main"].append(round(1000*t))
    with open(supplement, "rb") as f:
        assert file_digest(f, "sha256").hexdigest() == ZIP
    with zipfile.ZipFile(supplement) as z:
        data = z.read("IsojunnoMiller_2018_btab.csv").decode()
    for row in csv.DictReader(io.StringIO(data)):
        tag = row["ind"]
        if tag.startswith(("sw05_199", "sw17_182")):
            u[tag[5:], "second"].append(round(float(row["sfromtot"])*1000))
    return {key:sorted(vals) for key, vals in u.items()}


def classify(audio, depths, u, tag, number, time, expected):
    first, end = audio[tag][3][number-1]
    assert first < time < end and int(end-time <= 15000) == expected
    if not expected:
        return (0, 0, 0)
    near = []
    for kind in ("main", "second"):
        marks = u.get((tag, kind), [])
        t = end-depths[tag][2]
        match = bisect_left(marks, t-1000) < bisect_right(marks, t+1000)
        assert match == any(abs(y+depths[tag][2]-end) <= 1000 for y in marks)
        near.append(match)
    return 1, int(any(near)), int(not any(near))


def load(archive, listing, supplement):
    reader, audit, audio, depths = co.load(archive, listing)
    u = starts(archive, supplement, audit)
    movement = co.build(audio, depths, audit)
    history = co.histories(audio, depths, movement, reader, listing)
    assert history["prior"] == history["parent"]
    full = movement["parent"]
    hist = history["parent"]
    assert sum(map(len, full.values())) == 83
    assert sum(map(len, hist.values())) == 31
    got = {}
    for group, graph in full.items():
        if not graph:
            continue
        got[group] = {}
        for key, (t, c, y, z, future) in graph.items():
            case, ctrl = key
            assert not future and case[1] == ctrl[0]
            b = case[1]
            a = classify(audio, depths, u, b, case[3], t, y)
            v = classify(audio, depths, u, b, ctrl[1], c, z)
            assert a[0] == a[1]+a[2] and v[0] == v[1]+v[2]
            got[group][key] = a, v
    assert set(got) == {"182", "199", "255"}
    return audio, depths, full, hist, got


def recode(values, history=None, cap=False, label=2):
    out = {}
    for g, entries in values.items():
        graph = {}
        for k, (y, z) in entries.items():
            if history is None:
                cost, allowed = 0, True
            else:
                if k not in history[g]:
                    continue
                cost, cy, cz, future, allowed = history[g][k]
                assert not future and (cy, cz) == (y[0], z[0])
            if not cap or allowed:
                graph[k] = (int(cost), y[label], z[label], 0, allowed)
        if graph:
            out[g] = graph
    return out


def solve(graph, enumerate_all):
    n, curve = co.frontier(graph)
    p = min(curve.values())
    vals = [y-z for y, z, _ in curve]
    closest = [y-z for (y, z, _), cost in curve.items() if cost == p]
    result = (n, int(p), min(vals), max(vals), min(closest), max(closest))
    other = {k:(cost, y-z, y, z, cap) for k, (cost, y, z, _, cap) in graph.items()}
    if enumerate_all:
        assert dur.solve(other)[:6] == result
    else:
        for s in (1, -1):
            assert dur.bound(other, False, s) == (-n, 0, min(s*x for x in vals))
    return result


def total(parts):
    return tuple(map(sum, zip(*parts)))


def describe(label, graphs, enumerate_all=True, detail=False):
    results = {g:solve(graph, enumerate_all) for g, graph in graphs.items()}
    pool = total(list(results.values()))
    if detail:
        for g in sorted(results):
            print(label, g, *results[g])
    print(label, "pooled", *pool)
    if detail:
        for k in sorted(results):
            print(label, "without", k, *total([v for g, v in results.items() if k != g]))
        dropped = [{e:v for e, v in g.items() if e[0] != co.PIVOT} for g in graphs.values()]
        print(label, "without pivot", *total([solve(g, enumerate_all) for g in dropped if g]))
    return pool


def main(archive, listing, supplement):
    assert __debug__
    _, _, _, h, values = load(archive, listing, supplement)
    print("columns n total-cost-us unrestricted min/max closest min/max")
    for j, expected in enumerate(((0, 4), (-2, -1), (1, 5))):
        out = describe(("all", "adjacent", "remaining")[j], recode(values, label=j), False)
        assert out == (22, 0, *expected, *expected)
    for cap in (False, True):
        name = "cap" if cap else "history"
        panel = recode(values, h, cap, 0)
        out = describe(name+"-all", panel)
        assert out == ((14, 14488918, 0, 3, 3, 3) if cap else (15, 19042826, 1, 4, 4, 4))
        opt = co.summary([co.frontier(x) for x in panel.values()])[-1]
        assert opt == ([(5, 2, 0)] if cap else [(6, 2, 0)])
        describe(name+"-adjacent", recode(values, h, cap, 1))
        describe(name+"-remaining", recode(values, h, cap), True, True)
    print("two time joins, both DP orientations and assignment checks passed")


if __name__ == "__main__":
    main(*sys.argv[1:])
