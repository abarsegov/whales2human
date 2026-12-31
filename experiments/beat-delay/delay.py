"""FL210. Bounded delay on the T-3652 graph with independent exact matchers."""

from bisect import bisect_left
from collections import defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as F
from functools import cache
from hashlib import sha1
import io
from pathlib import Path
import subprocess
import sys
from types import ModuleType

import numpy as np

SCORE = "104911eb256d5ca165a8c11d74cd7ec66de1dd76"
AUDIT = "3c89fcf838525df5c8727e78613c266757d17f6b"
PIVOT = ("199b", "199c", 7, 153)


def source(oid):
    b = subprocess.check_output(["git", "cat-file", "blob", oid])
    assert sha1(b"blob %d\0" % len(b) + b).hexdigest() == oid
    return b.decode()


def load(archive, listing):
    score = ModuleType("score")
    score.__file__ = "score.py"
    exec(compile(source(SCORE), score.__file__, "exec"), vars(score))
    # Retain the parent reader and graph. Replace the SciPy matching stage below.
    raw = source(AUDIT).split("def solve(")[0]
    raw = raw[:raw.index("from scipy.optimize")] + raw[raw.index("GROUPS ="):]
    audit = ModuleType("audit")
    audit.tables = score.tables
    exec(compile(raw, "audit.py", "exec"), vars(audit))
    with redirect_stdout(io.StringIO()):
        audio, depths = audit.read(archive)
    graphs = {}
    for name in audit.GROUPS:
        graph = audit.graph(audio, depths, name)
        kept = {key[:4]: [ctrl for ctrl, _, d1, d2 in entries if max(d1, d2) <= 1]
                for key, entries in graph.items()}
        graphs[name[:3]] = {k: v for k, v in kept.items() if v}
    assert len(graphs) == 7
    tags = {k[1] for g in graphs.values() for k in g}
    names = {n for n in score.SONAR if n[5:] in tags}
    assert len(names) == len(tags)
    with redirect_stdout(io.StringIO()):
        clocks = {name[5:]: np.unique(np.fromiter((round(t*1e6) for t in a[:, 0]),
                                                 dtype=np.int64)).tolist()
                  for name, a in score.clicks(listing, names)}
    return audio, depths, graphs, clocks


def inspect(marks, run, zero, issue, lead):
    lo, hi = run
    if not lo <= issue < hi:
        return None
    t = int(issue-zero)*1000
    i = bisect_left(marks, t)
    if i < 6 or i+1 >= len(marks) or marks[i-6] < (lo-zero)*1000:
        return None
    gaps = sorted(marks[j]-marks[j-1] for j in range(i-5, i))
    if not 300000 <= gaps[0] <= gaps[-1] <= 2000000:
        return None
    p, last = gaps[2], marks[i-1]
    deadline = 2*last+5*p
    if t-last > p or 2*marks[-1] <= deadline or (lead and deadline >= 2*(t+5000000)):
        return None
    if 2*(marks[i]-last) > 3*p:
        return F(0)
    return F(marks[i+1]-last, p)


def graph_for(data, group, shift=0):
    audio, depths, graphs, clocks = data
    edges = {}
    for key, candidates in graphs[group].items():
        a, b, rank, j = key
        runs = audio[b][3]
        age = audio[a][2][rank-1] + shift - runs[j-1][0]

        def measure(m):
            run = runs[m-1]
            return inspect(clocks[b], run, depths[b][2], run[0]+age, shift == -5000)

        x = measure(j)
        if x is None:
            continue
        row = {}
        for tag, k in candidates:
            assert tag == b
            y = measure(k)
            if y is not None:
                row[tag, k] = (x, y)
        if row:
            edges[key] = row
    return edges


def combine(bands):
    return tuple(map(sum, zip(*bands)))


def merge(store, key, lower, upper):
    if key in store:
        left, right = store[key]
        lower, upper = min(left, lower), max(right, upper)
    store[key] = lower, upper


def bounds(graph):
    # Process controls. A state records which cases are covered.
    columns = defaultdict(list)
    for i, row in enumerate(graph.values()):
        for c, value in row.items():
            columns[c].append((1 << i, value))
    dp = {0: (0, 0)}
    for col in columns.values():
        nxt = dp.copy()
        for mask, (lo, hi) in dp.items():
            for bit, value in col:
                if not mask & bit:
                    merge(nxt, mask | bit, lo+value, hi+value)
        dp = nxt
    count = max(map(int.bit_count, dp))
    feasible = [dp[m] for m in dp if m.bit_count() == count]
    result = count, min(x for x, _ in feasible), max(y for _, y in feasible)
    assert result == recursive(graph)
    return result


def recursive(graph):
    # Process cases. Discard occupied controls absent from all later choices.
    rows = sorted(graph.values(), key=len)
    remaining = [frozenset().union(*rows[i:]) for i in range(len(rows)+1)]

    @cache
    def visit(i, used):
        if i == len(rows):
            return 0, 0, 0
        suffix = remaining[i+1]
        options = [visit(i+1, used & suffix)]
        for ctrl, cost in rows[i].items():
            if ctrl not in used:
                size, lo, hi = visit(i+1, (used | {ctrl}) & suffix)
                options.append((size+1, lo+cost, hi+cost))
        n = max(o[0] for o in options)
        return n, min(o[1] for o in options if o[0] == n), max(o[2] for o in options if o[0] == n)

    return visit(0, frozenset())


def apply(graph, score):
    return bounds({key: {c: score(x)-score(y) for c, (x, y) in row.items()}
                   for key, row in graph.items()})


def hard(d):
    return int(d > F(5, 2))


def grade(d):
    return min(1, max(0, d-2))


def show(label, band):
    n, lo, hi = band
    if n:
        print(label, n, *(f"{float(v):+.6f}" for v in (lo, hi, lo/n, hi/n)))
    else:
        print(label, 0)


def selftests():
    prefix = [1000000*j for j in range(6)]
    def test(one, two):
        return inspect(prefix+[one, two, 12000000], (0, 15000), 0, 6000, False)
    assert test(6500000, 7500000) == F(5, 2)
    assert not hard(test(6500000, 7500000)) and hard(test(6500000, 7500001))
    assert test(6500001, 8000000) == 0
    assert grade(test(6000000, 7000000)) == 0 and grade(test(6500000, 9000000)) == 1
    assert grade(test(6200000, 7500000)) == F(1, 2)
    assert bounds({1: {2: 5, 3: -2}, 2: {2: -7, 3: 4}}) == (2, -9, 9)
    assert bounds({1: {2: 1}, 2: {2: -1}}) == (1, -1, 1)


def main():
    selftests()
    data = load(*sys.argv[1:])
    motion = {g: bounds({k: dict.fromkeys(v, 0) for k, v in rows.items()})[0]
              for g, rows in data[2].items()}
    print("motion", motion)
    assert sum(motion.values()) == 22
    expected = {0: (15, 0, 0), -5000: (15, 1, 2), -500: (15, 0, 0), 500: (14, -1, -1)}
    panels = {}
    for shift, anchor in expected.items():
        groups = {name: graph_for(data, name, shift) for name in motion if motion[name]}
        original = {k: apply(graph, hard) for k, graph in groups.items()}
        assert combine(original.values()) == anchor
        if shift == 0:
            assert original == {"199": (4, 1, 1), "182": (9, -1, -1), "255": (2, 0, 0)}
        print("hard", shift, original)
        panels[shift] = groups
    print("shift/group n sum-min sum-max per-min per-max")
    all_bands = {}
    for shift, groups in panels.items():
        parts = {name: apply(g, grade) for name, g in groups.items()}
        for name, part in parts.items():
            show(f"{shift}/{name}", part)
        full = combine(parts.values())
        show(f"{shift}/all", full)
        all_bands[shift] = full
        no_pivot = combine(apply({k: v for k, v in g.items() if k != PIVOT}, grade)
                           for g in groups.values())
        show(f"{shift}/no-pivot", no_pivot)
        if shift == 0:
            for name in parts:
                others = combine(v for k, v in parts.items() if k != name)
                show("omit-"+name, others)
            outside = combine(v for k, v in parts.items() if k != "199")
            assert PIVOT in groups["199"]
            pivot_check = no_pivot[1] > 0 and outside[1] > 0
    n, lo, hi = all_bands[0]
    m, _, before = all_bands[-5000]
    print("transfer gate", lo >= F(n, 20) and pivot_check and lo*m > before*n
          and min(all_bands[s][1] for s in (-500, 500)) > 0)


if __name__ == "__main__":
    main()
