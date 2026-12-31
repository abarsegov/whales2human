"""Upper support for a common live and later RC test. No movement or sonar data."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import csv
import gzip
import io
import subprocess

import numpy as np

BASE = "78a081996c67239df27178f3bed317eab64bed8d"
TABLE = "experiments/dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz"
HASH = "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"
T = 60000
DELTA = 3*T
INF = 10**17


def inputs():
    blob = subprocess.check_output(["git", "show", BASE+":"+TABLE],
                                   cwd=Path(__file__).resolve().parents[2])
    assert sha256(blob).hexdigest() == HASH
    tags = {"sw19_241a": [], "sw19_241b": []}
    for row in csv.DictReader(io.StringIO(gzip.decompress(blob).decode("utf-8-sig"))):
        if row["label"] != "RC" or row["ind"] not in tags:
            continue
        a, d = D(row["GMTtime"])*1000, D(row["duration"])*1000
        assert a.is_finite() and d.is_finite() and d >= 0
        tags[row["ind"]].append((a,d))
    assert all(tags.values())
    return tags


def union(ranges, adjacent=0):
    out = []
    for a,b in sorted(ranges):
        assert a <= b
        if not out or a > out[-1][1]+adjacent:
            out.append((a,b))
        else:
            out[-1] = out[-1][0], max(out[-1][1], b)
    return out


def spans(raw, mode):
    cuts = [(round(a), round(a+d) if mode == "sum" else round(a)+round(d)) for a,d in raw]
    merged = union(cuts)
    ends = [v for u,v in merged]
    starts = [u for u,v in merged[1:]]+[INF]
    print("rows merged points merged_points gaps20to120", len(cuts), len(merged),
          sum(x==y for x,y in cuts), sum(x==y for x,y in merged),
          sum(20000 <= s-e <= 120000 for e,s in zip(ends,starts)))
    return list(zip(ends,starts))


def windows(gaps, outer):
    # Outer rounds an arbitrary real grid down by <1 ms and grants
    # +/-1 ms independently to each endpoint in every comparison.
    u = 2 if outer else 0
    out = []
    for index, (e,s) in enumerate(gaps):
        if 20000-u <= s-e <= 120000+u:
            a = max(e-u, s-T+(1 if not outer else -u))
            b = min(e+T+u, s+u)
            if a <= b:
                out.append((a,b,index,True))
        a, b = e-u, min(e+T+u, s-T+u)
        if a <= b:
            out.append((a,b,index,False))
    return out


def residues(ranges):
    # Count distinct issues per phase. A full extra period adds
    # one issue at every phase, even across a minute boundary.
    step = np.zeros(T+1, dtype=np.int64)
    for low, high in union(ranges, 1):
        all_phases, size = divmod(high-low+1, T)
        step[0] += all_phases
        start = low % T
        step[start] += 1
        step[min(T, start+size)] -= 1
        if start+size > T:
            step[0] += 1
            step[start+size-T] -= 1
    return np.cumsum(step[:-1])


def sweep(gaps, outer):
    intervals = windows(gaps, outer)
    tasks = [[], [], []]
    distinct = [set(), set()]
    for a,b,i,live in intervals:
        for c,d,j,future in intervals:
            lo, hi = max(a,c-DELTA), min(b,d-DELTA)
            if lo > hi:
                continue
            tasks[0].append((lo,hi))
            if live:
                tasks[1].append((lo,hi))
                distinct[0].add(i)
            if future:
                tasks[2].append((lo,hi))
                distinct[1].add(j)
    return np.column_stack([residues(t) for t in tasks]), [len(s) for s in distinct]


def brute(gaps):
    # No interval-residue formulas. Try q at every millisecond after
    # each end for all pairs whose end times can possibly qualify.
    ends = [e for e,s in gaps]
    bins = defaultdict(lambda: np.zeros((T,3), dtype=np.bool_))

    def code(q, e, s):
        restart = (q <= s) & (s < q+T) & (20000 <= s-e <= 120000)
        eligible = (q-T <= e) & (e <= q) & (restart | (s >= q+T))
        return eligible, eligible & restart

    index = np.arange(T+1, dtype=np.int64)
    for e,s in gaps:
        for j in range(bisect_left(ends, e+DELTA-T), bisect_right(ends, e+DELTA+T)):
            q = e+index
            ok, live = code(q, e, s)
            ok2, later = code(q+DELTA, *gaps[j])
            selected = ok & ok2
            if not np.any(selected):
                continue
            for group in set((q[selected]//T).tolist()):
                mask = selected & (q//T == group)
                ix = q[mask] % T
                batch = bins[group]
                batch[ix,0] = True
                batch[ix,1] |= live[mask]
                batch[ix,2] |= later[mask]
    return sum(bins.values(), np.zeros((T,3), dtype=np.int64))


def fixtures():
    assert windows([(0,120000)], False) == [(0,T,0,False)]
    assert windows([(0,20000)], False) == [(0,20000,0,True)]
    assert windows([(0,19999)], False) == []
    assert windows([(0,60000)], False) == [(1,60000,0,True),(0,0,0,False)]
    pairs = [(0,60000),(180000,240000),(360000,INF)]
    result, _ = sweep(pairs,False)
    assert result[0].tolist() == [4,2,1] and result[1].tolist() == [2,2,1]
    assert np.array_equal(result, brute(pairs))
    assert np.all(sweep(pairs,True)[0] >= result)
    # Touching and embedded points, an isolated point and a repeated period.
    assert union([(0,1),(1,1),(1,3),(4,4)]) == [(0,3),(4,4)]
    assert np.all(residues([(-1, 2*T-2)]) == 2)


def main():
    fixtures()
    tags = inputs()
    print("fixtures passed, original extract verified")
    nominal = {}
    for mode in ("separate", "sum", "outer"):
        print("mode", mode)
        choices = []
        for tag, data in tags.items():
            print(tag)
            gaps = spans(data, mode)
            table, distinct = sweep(gaps, mode == "outer")
            if mode != "outer":
                assert np.array_equal(table, brute(gaps))
            if mode == "separate":
                nominal[tag] = table
            if mode == "outer":
                assert np.all(table >= nominal[tag])
            print("min panel live future", *table.min(axis=0))
            print("max panel live future", *table.max(axis=0))
            print("distinct eligible restarts live future", *distinct)
            choices.append(set(map(tuple, table[:,1:].tolist())))
        total = {(a+c,b+d) for a,b in choices[0] for c,d in choices[1]}
        print("separate maxima", max(x for x,y in total), max(y for x,y in total))
        best = max(map(min, total))
        print("best simultaneous floor", best, "five possible in relaxation", best >= 5)
        print("undominated counts", sorted((a,b) for a,b in total if not any(
            x >= a and y >= b and (a,b) != (x,y) for x,y in total)))
    print("direct phase scans agree on both clocks, outer contains nominal")


if __name__ == "__main__":
    main()
