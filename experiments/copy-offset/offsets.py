"""FL252. Maximum three-click support over all real clock translations."""
from bisect import bisect_left
from collections import defaultdict
import csv
from decimal import Decimal as D, getcontext
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import independent

getcontext().prec = 60
S = 10**18
MS = S//1000
ROSTER = "465b05d4f589f8396d5e8f25c052b5d1aa86963d"


def tick(x):
    t = D(x)*S
    assert int(t) == t
    return int(t)


def read(table, raw):
    assert sha256(table.read_bytes()).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    with table.open(encoding="utf-8-sig", newline="") as handle:
        rows = dict(enumerate(csv.DictReader(handle), 2))
    digest, pair = sha256(), sha256()
    stream = {"a": set(), "b": set()}
    with raw.open("rb") as handle:
        for line in handle:
            digest.update(line)
            if b'"sw15_100a"' in line or b'"sw15_100b"' in line:
                pair.update(line)
                _, t, tag, _ = line.split()
                stream[chr(tag[-2])].add(tick(t.decode()))
    assert digest.hexdigest() == "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
    assert pair.hexdigest() == "8b254a42317c6517e977df828acb88cb8f25a11411685fd27f90df82408bb8b7"
    assert [len(stream[k]) for k in "ab"] == [11118, 28462]
    roster = subprocess.check_output(["git", "cat-file", "blob", ROSTER]).decode().splitlines()
    calls = []
    for line in roster[3:44]:
        num, bout, _, good, _, label, *_ = line.split()
        row = rows[int(num)]
        assert good == "1" and row["Tag"] == "sw100"+bout[0] and D(row["Focal"]) == 1
        gaps = [tick(row[f"ICI{i}"]) for i in range(1, int(D(row["nClicks"])))]
        assert len(gaps) >= 2 and min(gaps) > 0
        clicks = list(accumulate(gaps, initial=tick(row["TsTo"])))
        calls.append((bout, label == "all", clicks))
    assert len(calls) == 41 and sum(v for _, v, _ in calls) == 25
    assert sum(len(c) for _, _, c in calls) == 205
    return calls, {k: sorted(v) for k, v in stream.items()}


def union(intervals):
    out = []
    for a, b in sorted(intervals):
        assert a <= b
        if out and a <= out[-1][1]:
            out[-1] = out[-1][0], max(b, out[-1][1])
        else:
            out.append((a, b))
    return out


def all_shifts(x, y, e):
    # A necessary range on the second mark follows from the first.
    # Intersect those shift intervals before finding the third mark.
    pieces = []
    for i, p in enumerate(x[:-2]):
        for j in range(i+1, len(x)-1):
            q = x[j]
            start = 0
            for a, u in enumerate(y):
                left, right = u-p-e, u-p+e
                start = max(start, a+1)
                while start < len(y) and y[start] < q+left-e:
                    start += 1
                if start == len(y):
                    break
                b = start
                while b < len(y) and y[b] <= q+right+e:
                    lo, hi = max(left, y[b]-q-e), min(right, y[b]-q+e)
                    for r in x[j+1:]:
                        k = bisect_left(y, r+lo-e, b+1)
                        while k < len(y) and y[k] <= r+hi+e:
                            pieces.append((max(lo, y[k]-r-e), min(hi, y[k]-r+e)))
                            k += 1
                    b += 1
    return union(pieces)


def peak(groups):
    # Start before finish at a tie, including singleton intersections.
    changes = [(t, a) for intervals in groups for lo, hi in intervals
               for t, a in ((lo, -1), (hi, 1))]
    active = best = 0
    for _, sign in sorted(changes):
        active -= sign
        best = max(best, active)
    assert active == 0
    return best


def fixtures():
    assert all_shifts([0, 10, 25], [100, 110, 127], 1) == [(101, 101)]
    assert peak([[(0, 2)], [(2, 2)], [(2, 3)]]) == 3
    assert not all_shifts([0, 10, 20], [0, 1, 2], 1)
    calls = [[0, 10, 25, 70], [100, 104, 115, 122], [300, 330, 345]]
    marks = [137, 148, 150, 207, 237, 252, 260, 437, 467, 482]
    fixture = [all_shifts(xs, marks, 1) for xs in calls]
    assert all(any(a <= 137 <= b for a, b in ranges) for ranges in fixture)
    assert peak(fixture) == independent.peak(fixture) == 3


def ceilings(items, check):
    # Do not pool clock origins across tags.
    def grouped(key):
        groups = defaultdict(list)
        for bout, _, intervals in items:
            groups[key(bout)].append(intervals)
        if check:
            assert all(peak(g) == independent.peak(g) for g in groups.values())
        return sum(peak(g) for g in groups.values())
    free = sum(bool(iv) for _, _, iv in items)
    tag = grouped(lambda b: b[0])
    bout = grouped(lambda b: b)
    assert tag <= bout <= free <= len(items)
    return len(items), tag, bout, free


def main(args):
    independent._self_test()
    fixtures()
    cases, streams = read(*map(Path, args))
    print("ms list subset rows per_tag per_bout per_row")
    for ms in (1, 5, 20):
        e = ms*MS
        for own in (True, False):
            label = "own" if own else "other"
            results = []
            for bout, robust, x in cases:
                a = bout[0]
                b, origin = ("b", -2751*S) if a == "a" else ("a", 2751*S)
                if own:
                    b, origin = a, 0
                y = streams[b]
                iv = all_shifts(x, y, e)
                if ms == 1:
                    assert iv == independent.intervals(x, y, e)
                for shift in ([0] if own else [0, -60*S, 60*S]):
                    assert not any(lo <= origin+shift+6*S and hi >= origin+shift-6*S
                                   for lo, hi in iv)
                results.append((bout, robust, iv))
            for group in ["all", "robust", *sorted({r[0] for r in results})]:
                items = [r for r in results if group == "all" or group == r[0]
                         or (group == "robust" and r[1])]
                print(ms, label, group, *ceilings(items, ms == 1))
            if not own and ms in (1, 20):
                counts = tuple(sum(bool(iv) for b, _, iv in results if b[0] == a) for a in "ab")
                assert counts == ((10, 0) if ms == 1 else (23, 11))
    print("passed strict interval and endpoint checks, local shifts, totals and fixtures")


if __name__ == "__main__":
    main(sys.argv[1:])
