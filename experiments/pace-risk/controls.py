"""FL222. Which control exclusions need knowledge after the forecast?"""

from bisect import bisect_left, bisect_right
from collections import defaultdict
from contextlib import redirect_stdout
from itertools import product
from functools import cache
from hashlib import sha1
import io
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
    return score, audit, audio, depths


def any_in(seq, t, end):
    return bisect_right(seq, t+end) > bisect_left(seq, t-60000)


def later(seq, t):
    return bisect_right(seq, t+15000) > bisect_right(seq, t)


def build(audio, depths, audit):
    # Reconstruct the first eligible mark before filtering on control availability.
    @cache
    def prior(tag, t):
        if tag not in depths:
            return None
        seq, z, _ = depths[tag]
        stop = int(np.searchsorted(seq, t, side="left"))
        if stop < 6 or t-seq[stop-1] > 60100:
            return None
        times = seq[stop-6:stop]
        if max(abs(np.diff(times)-60000)) > 100:
            return None
        d = z[stop-6:stop]
        if not np.isfinite(d).all():
            return None
        return np.array([d[-1], d[-1]-d[-2], d[-1]-d[-3], d[-1]-d[0]])

    def near(tag, t, c):
        a, b = prior(tag, t), prior(tag, c)
        return a is not None and b is not None and np.all(
            abs(a-b) <= np.array([200, 30, 60, 120]))

    modes = ("parent", "prior", "symmetric", "A-only")
    movement = {name: {} for name in modes}
    age_count = 0
    for group in audit.GROUPS:
        tags = group.split()
        parent = audit.graph(audio, depths, group)
        original = {(key[:4], ctrl) for key, row in parent.items()
                    for ctrl, _, a, b in row if max(a, b) <= 1}
        age_count += len(parent)
        for tag in modes:
            movement[tag][group[:3]] = {}
        for b in tags:
            left, right, slow_b, runs = audio[b]
            for j, (start, end) in enumerate(runs, 1):
                occurrences = []
                for a in tags:
                    if a == b:
                        continue
                    lo, hi, slow_a, _ = audio[a]
                    for rank, t in enumerate(slow_a, 1):
                        if t < start+15000 or t >= end:
                            continue
                        if not max(left, lo)+60000 <= t <= min(right, hi)-15000:
                            continue
                        if rank == 1 or t-slow_a[rank-2] > 60000:
                            occurrences.append((t, a, rank))
                occurs = sorted(occurrences)
                if not occurs or len(occurs) > 1 and occurs[0][0] == occurs[1][0]:
                    continue
                t, a, rank = occurs[0]
                lo, _, slow_a, _ = audio[a]
                case = (a, b, rank, j)
                for k, (u, v) in enumerate(runs[:j-1], 1):
                    c = u+(t-start)
                    if c < max(left, lo)+60000 or c >= v or c+15000 >= t:
                        continue
                    if any_in(slow_a, c, 0) or not near(b, t, c) or not near(a, t, c):
                        continue
                    future = later(slow_a, c) or later(slow_b, c)
                    clear = not any_in(slow_b, c, 0)
                    flags = [clear and not future, clear, clear and not any_in(slow_b, t, 0), True]
                    for mode, take in zip(modes, flags):
                        if take:
                            movement[mode][group[:3]][case, (b, k)] = (
                                t, c, int(end-t <= 15000), int(v-c <= 15000), int(future))
        assert set(movement["parent"][group[:3]]) == original
    assert age_count == 54
    return movement


def histories(data, depths, movement, reader, listing):
    tags = {k[1] for g in movement["A-only"].values() for k, _ in g}
    names = {n for n in reader.SONAR if n[5:] in tags}
    assert len(names) == len(tags)
    with redirect_stdout(io.StringIO()):
        clocks = {n[5:]: np.unique(np.rint(rows[:, 0]*1e6).astype(np.int64)).tolist()
                  for n, rows in reader.clicks(listing, names)}

    @cache
    def prefix(b, j, time):
        zero = depths[b][2]
        t = (time-zero)*1000
        marks = clocks[b]
        i = bisect_left(marks, t)
        if i < 6 or marks[i-6] < (data[b][3][j-1][0]-zero)*1000:
            return None
        d = tuple(marks[k]-marks[k-1] for k in range(i-5, i))
        if not 300000 <= min(d) <= max(d) <= 2000000 or t-marks[i-1] > sorted(d)[2]:
            return None
        return d+(t-marks[i-1],)

    out = {mode: {} for mode in movement}
    for mode, groups in movement.items():
        for label, graph in groups.items():
            out[mode][label] = usable = {}
            for (key, control), (t, c, y, z, later_mark) in graph.items():
                x = prefix(key[1], key[3], t)
                h = prefix(*control, c)
                if x and h:
                    delta = [abs(a-b) for a, b in zip(x, h)]
                    usable[key, control] = (sum(delta), y, z, later_mark,
                                            max(delta) <= sorted(x[:5])[2])
    return out


def cardinality(graph):
    out = defaultdict(list)
    for case, ctrl in graph:
        out[case].append(ctrl)
    held = {}

    def offer(case, seen):
        for k in out[case]:
            if k in seen:
                continue
            seen.add(k)
            if k not in held or offer(held[k], seen):
                held[k] = case
                return True
        return False

    return sum(offer(case, set()) for case in out)


def frontier(graph):
    # Optimize the control assignment. Track minimum cost for each
    # triple of totals (case ends, control ends, used controls with later SC).
    def solve(reverse):
        obj = defaultdict(list)
        for (a, b), (cost, y, z, f, _) in graph.items():
            if reverse:
                a, b = b, a
            obj[a].append((b, cost, y, z, f))
        rows = sorted(obj.values(), key=len)
        relevant = [{e[0] for r in rows[i:] for e in r} for i in range(len(rows)+1)]
        best = {(frozenset(), 0, 0, 0, 0): 0}
        for i, row in enumerate(rows):
            new = {}
            for (used, n, c, d, v), total in best.items():
                for k, cost, y, z, f in row+[(None, 0, 0, 0, 0)]:
                    if k in used:
                        continue
                    key = ((used | {k}) & relevant[i+1], n+int(k is not None), c+y, d+z, v+f)
                    new[key] = min(new.get(key, total+cost), total+cost)
            best = new
        size = max(key[1] for key in best)
        return size, {(c, d, f): value for (_, n, c, d, f), value in best.items() if n == size}

    n, curve = solve(False)
    assert (n, curve) == solve(True)
    assert cardinality(graph) == n
    return n, curve


def summary(parts):
    n = sum(k for k, _ in parts)
    cost = sum(min(curve.values()) for _, curve in parts)
    lo = sum(min(y-z for y, z, f in curve) for _, curve in parts)
    hi = sum(max(y-z for y, z, f in curve) for _, curve in parts)
    sets = [[k for k, c in curve.items() if c == min(curve.values())] for _, curve in parts]
    opts = {tuple(map(sum, zip(*v))) for v in product(*sets)} if sets else {(0, 0, 0)}
    return n, cost, lo, hi, sorted(opts)


def report(label, graphs, cap):
    subset = {g: {e: d for e, d in graph.items() if not cap or d[-1]}
              for g, graph in graphs.items()}
    parts = {g: frontier(r) for g, r in subset.items() if r}
    n, cost, lo, hi, opts = summary(list(parts.values()))
    omitted = {g: summary([p for k, p in parts.items() if k != g]) for g in parts}
    without = summary([frontier({e: v for e, v in r.items() if e[0] != PIVOT})
                       for r in subset.values() if r])
    drops = {g: min(a-b for a, b, _ in result[-1]) for g, result in omitted.items()}
    drops["pivot"] = min(a-b for a, b, _ in without[-1])
    gate = (n >= 12 and len(parts) >= 3 and min(y-z for y, z, _ in opts) > 0
            and min(drops.values()) > 0)
    print(label, "cap" if cap else "all", n, cost, (lo, hi), opts, drops, gate)
    return n, cost, lo, hi, opts


def keys(groups):
    return set().union(*(set(v) for v in groups.values()))


def main():
    marks = [0, 75000]
    assert any_in(marks, 60000, 0) and not any_in(marks, 60001, 0)
    assert later(marks, 60000) and not later(marks, 59999)
    assert any_in(marks, 75000, 0) and not later(marks, 75000)
    assert frontier({(1, 2): (4, 1, 1, 0, True), (3, 2): (2, 0, 1, 0, True)}) == (
        1, {(1, 1, 0): 4, (0, 1, 0): 2})
    reader, audit, audio, depths = load(*sys.argv[1:])
    motion = build(audio, depths, audit)
    history = histories(audio, depths, motion, reader, sys.argv[2])
    assert sum(cardinality(g) for g in motion["parent"].values()) == 22
    print("54 age opportunities, 22 original motion matches, movement identity checked")
    for stage, groups in [("motion", motion), ("history", history)]:
        parent = keys(groups["parent"])
        for mode, menus in groups.items():
            selected = keys(menus)
            later_count = sum(x[4 if stage == "motion" else 3]
                              for g in menus.values() for x in g.values())
            print(stage, mode, "links added lost later", len(selected), len(selected-parent),
                  len(parent-selected), later_count)
            if mode == "prior":
                assert not parent-selected and later_count == len(selected-parent)
    print("mode rule N cost-us excess-range best-(case,control,later) deletion-minima gate")
    for mode, graphs in history.items():
        actual = report(mode, graphs, False)
        tighter = report(mode, graphs, True)
        if mode == "parent":
            assert actual == (15, 19042826, 1, 4, [(6, 2, 0)])
            assert tighter[0] == 14 and tighter[2] == 0
    print("matching orientations, independent cardinalities and prior boundaries checked")


if __name__ == "__main__":
    main()
