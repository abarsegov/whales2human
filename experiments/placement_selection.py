"""PL-02. python -I placement_selection.py /path/to/S06 [more input directories]"""
from collections import Counter
from dataclasses import replace
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import placement_lag as pl

R = F(5, 2)


def bracket(e, data):
    p = data[e.tag][0]
    start, stop = e.lower, e.deep
    z = p[start:stop+1]
    early = np.flatnonzero(z < 7.5)
    late = np.flatnonzero(z < 12.5)
    if not len(early):
        return None, "no 7.5 m crossing"
    lo, hi = (start + int(x[-1]) + 1 for x in (early, late))
    assert lo <= e.index <= hi <= stop
    if not np.isfinite(p[lo-1:stop+1]).all():
        return None, "pressure gap"
    if e.tag == "sw15_091a" and lo-1 <= 64320 < stop:
        return None, "091a gap"
    if e.tag == "sw15_078c" and lo <= 163160 < hi:
        return None, "078c cut"
    return (lo, hi), "ok"


def possible_pairs(data, matched):
    selected = {ab for group in matched.values() for ab in group}
    degree = Counter()
    intervals = {}
    failures = Counter()
    # Include dives just beyond the 078c cut in the boundary check.
    for tag, (p, _) in data.items():
        all_starts = pl.starts("uncut", p, 10)
        for uncut in all_starts:
            e = replace(uncut, tag=tag)
            edges, flag = bracket(e, data)
            if tag == "sw15_078c" and e.index > 163160:
                if e.lower > 163160 or (edges and edges[0] > 163160):
                    continue
                failures["possible new 078c"] += 1
                continue
            if edges is None:
                failures[flag] += 1
                continue
            intervals[e] = tuple(replace(e, index=i).clock() for i in edges)
    print("bounded starts", len(intervals), "by date",
          dict(sorted(Counter(e.tag[5:8] for e in intervals).items())), "unbounded", dict(failures))
    possible, inside, excluded = {}, set(), []
    for d, group in pl.TAGS.items():
        for a, b in combinations(group, 2):
            for x, y in product([e for e in intervals if e.tag == a],
                                [e for e in intervals if e.tag == b]):
                lo = intervals[y][0] - intervals[x][1]
                hi = intervals[y][1] - intervals[x][0]
                if lo >= 6000 or hi <= -6000:
                    excluded.append(min(abs(lo), abs(hi)))
                    continue
                possible[x, y] = lo, hi
                degree.update([x, y])
                if max(abs(lo), abs(hi)) < 6000:
                    inside.add((x, y))
    forced = {(x, y) for x, y in inside if degree[x] == degree[y] == 1}
    bounded = {xy for xy in selected if all(e in intervals for e in xy)}
    both = selected.intersection(possible)
    assert bounded == both
    print("comparisons", len(possible)+len(excluded), "excluded", len(excluded),
          "closest excluded bound (s)", min(excluded)/100 if excluded else None)
    print("inside", len(inside), "uncertain cutoff", len(possible)-len(inside),
          "multiple candidates", sum(k > 1 for k in degree.values()))
    print("selected forced", len(forced & selected), "potential losses", len(bounded-forced),
          "potential additions", len(possible.keys()-selected), "unknown selected", len(selected-bounded))
    print("certified unchanged", not failures and selected == forced == possible.keys())
    bounds = [possible[xy] for xy in both]
    print("selected with bounds", len(bounds), "max possible absolute lag (s)",
          max(max(abs(a), abs(b)) for a, b in bounds)/100)
    print("certified signs", sum(a > 0 or b < 0 for a, b in bounds),
          "certified <=3 decisions", sum(a > 300 or b < -300 or
                                       (-300 <= a <= b <= 300) for a, b in bounds))


def critical(e, data):
    # Everything earlier than the last guaranteed shallow sample is irrelevant.
    p, pitch = data[e.tag]
    (lo, hi), _ = bracket(e, data)
    rows = []
    for k in reversed(range(lo, hi)):
        a = F(float(p[k])) - 10
        b = F(float(np.sin(pitch[k])))
        rows.append((k+1, a, b))
    return lo, rows


def attainable(events, data):
    rows = [critical(e, data) for e in events]
    roots = {-R, R}
    for _, samples in rows:
        for _, a, b in samples:
            if b and -R < -a/b < R:
                roots.add(-a/b)
    points = sorted(roots)
    tests = roots | {(x+y)/2 for x, y in zip(points, points[1:])}

    def vector(x):
        def shift(e, lo, samples):
            k = next((i for i, a, b in samples if a+b*x < 0), lo)
            return 10*(k-e.index)
        return tuple(shift(e, *r) for e, r in zip(events, rows, strict=True))

    states = {vector(x) for x in tests}
    grid = np.arange(-10, 11)/4
    old = np.stack([pl.changes(e, data, 10, grid, False) for e in events], axis=1)
    check = np.array([vector(F(float(x))) for x in grid])
    assert np.array_equal(check, old) and set(map(tuple, check)) <= states
    # Post-score check. Retain an interior witness per vector where possible.
    witness = {vector(x): float(x) for x in sorted(tests-roots)}
    return np.array(sorted(states)), witness


def exact(data, matched):
    totals = np.zeros(6, dtype=int)
    visited = set()
    for d, pairs in matched.items():
        by_tag = list(zip(*pairs))
        for seq in by_tag:
            assert len({e.tag for e in seq}) == 1 and seq[0].tag not in visited
            visited.add(seq[0].tag)
        (a, wa), (b, wb) = (attainable(seq, data) for seq in by_tag)
        obs = np.array([y.clock()-x.clock() for x, y in pairs])
        lag = (obs + b[None, :, :] - a[:, None, :]).reshape(-1, len(obs))
        s = int(np.all(np.sign(lag) == np.sign(obs), axis=0).sum())
        k = int(np.all((abs(lag) <= 300) == (abs(obs) <= 300), axis=0).sum())
        c3, c10 = [(abs(lag) <= t).sum(axis=1) for t in (300, 1000)]
        totals += [s, k, c3.min(), c3.max(), c10.min(), c10.max()]
        # Replay extrema on the full trace, without root or interval calculations.
        def replay(seq, x):
            out = []
            for e in seq:
                p, pitch = data[e.tag]
                z = p[:e.deep+1] + x*np.sin(pitch[:e.deep+1])
                last = int(np.flatnonzero(z < 10)[-1])
                assert e.lower <= last < e.deep
                out.append(replace(e, index=last+1).clock())
            return np.array(out)

        for label, score in [("3s", c3), ("10s", c10)]:
            for goal in sorted(set([score.min(), score.max()])):
                for index in np.flatnonzero(score == goal):
                    i, j = divmod(index, len(b))
                    x, y = wa.get(tuple(a[i])), wb.get(tuple(b[j]))
                    if x is None or y is None:
                        continue
                    check = replay(by_tag[1], y) - replay(by_tag[0], x)
                    if np.array_equal(check, lag[index]):
                        print("witness", d, label, goal, "x y (m)", repr(x), repr(y))
                        break
                else:
                    raise ValueError("no direct interior witness")
        print(d, "vectors", len(a), len(b), "same sign", s, "same <=3", k,
              "count <=3", c3.min(), c3.max(), "count <=10", c10.min(), c10.max())
        if len(obs) > 1:
            sd = np.std(lag, axis=1, ddof=1)/100
            print("SD range %.6f %.6f" % (sd.min(), sd.max()))
    print("totals: same sign, same <=3, <=3 range, <=10 range", *totals)


if __name__ == "__main__":
    data = pl.inputs(list(map(Path, sys.argv[1:])))
    pairs = pl.match(data, 10)
    possible_pairs(data, pairs)
    exact(data, pairs)
