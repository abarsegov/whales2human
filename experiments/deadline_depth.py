"""DPL-01. Release a pressure forecast when the observed first interval repeats."""
import csv
import hashlib
import json
import math
import runpy
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

import dpl_check

LINKS = ((61,), (78, 85, 90), (91, 97, 119), (100, 114, 133, 134), (103,), (106,))
GROUP = {i: min(part) for part in LINKS for i in part}
SKIPS = {"sw15_091a": 6432, "sw15_078c": 16346}
SHIFTS = (F(0), F(-1, 2), F(1, 2))
PINS = {
    "experiments/heard-call.sha256": "04588b69b4dbf1d97138bc87ae0659b9fa3cd0aaf76a6f2285dad32ffb6f58e3",
    "experiments/behaviour-labels/deployments.csv": "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
    "tools/s06.py": "092ecc707559ce7471744e7e39e3f0cae945d99e6a143a38789cec0ae9a5b225",
}


class Row(NamedTuple):
    tag: str
    day: int
    group: int
    line: int
    gap: F
    issue: F
    bit: int
    early: int
    features: tuple
    targets: tuple


def sources(base, folder):
    base, folder = Path(base), Path(folder)
    cache = json.loads(folder.read_text()) if folder.is_file() else None
    for name, digest in PINS.items():
        assert hashlib.sha256((base/name).read_bytes()).hexdigest() == digest
    config = runpy.run_path(str(base/"tools/s06.py"))
    files = {}
    for line in (base/"experiments/heard-call.sha256").read_text().splitlines():
        digest, name = line.split()
        if name.startswith("S19A/"):
            name = "s.csv"
        path = Path(cache[name]) if cache is not None else folder/name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
        files[name] = path
    assert len(files) == 23
    with (base/"experiments/behaviour-labels/deployments.csv").open() as f:
        spans = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"])) for r in csv.DictReader(f)}
    calls = defaultdict(list)
    with files.pop("s.csv").open() as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            calls[r["Tag"][2:]].append((i, r["TsTo"], r["Focal"], r["ICI1"], r["ICI2"]))
    for name, path in sorted(files.items()):
        tag = Path(name).name.split("prh")[0]
        if tag.endswith("115b"):
            continue
        on, off = spans[tag]
        bad = [(F(str(a))-1, F(str(b))+1) for a, b in config["FAULTS"].get(tag, ())]
        end = min(off, config["END"].get(tag, off))
        rec = loadmat(path, variable_names=["p", "fs"])
        fs = str(rec["fs"].item())
        yield (tag, calls[tag[-4:]], rec["p"].ravel().astype(float), fs,
               (on, end, SKIPS.get(tag, end+1), bad))


def gap(s):
    try:
        v = F(s)
        return v if v > 0 else None
    except (ValueError, ZeroDivisionError):
        return None


def events(calls):
    # Recording playback. Downstream sees each event only at its recorded time.
    for line, stamp, who, g1, g2 in calls:
        u = F(stamp)
        if who not in ("0.0", "1.0"):
            continue
        yield (u, 0, line, int(who == "1.0"))
        if who == "0.0" and (g := gap(g1)) is not None and g <= F(3, 5):
            yield (u+g, 1, line, (u, g))
            if (j := gap(g2)) is not None:
                yield (u+g+j, 2, line, None)


def release(calls):
    import heapq
    memory = [[], []]
    thirds, queue = {}, list(events(calls))
    heapq.heapify(queue)
    while queue:
        t, event, line, item = heapq.heappop(queue)
        if event == 0:
            memory[item].append(t)
        elif event == 1:
            u, g = item
            heapq.heappush(queue, (t+g, 3, line, (u, g)))
        elif event == 2:
            thirds[line] = t
        else:
            u, g = item
            counts = tuple(len(seq)-bisect_right(seq, t-width)-int(role == 0)
                           for role, seq in enumerate(memory) for width in (2, 10, 60))
            assert min(counts) >= 0
            yield (t, line, u, g, int(line in thirds),
                   int(line in thirds and thirds[line] <= t-F(1, 100)), counts)


def independent(calls, rate):
    # Separate decimal clocks, direct prefix counts and ordering. No heap.
    starts = {i: (F(s), role) for i, s, role, _, _ in calls}
    out = []
    for i, stamp, role, first, second in calls:
        g = gap(first)
        if role != "0.0" or g is None or g > F(3, 5):
            continue
        d, yes, early, index = dpl_check.clock(stamp, first, second, rate)
        t = F(d)
        assert index == int(t*F(rate))
        prefix = [(s, r) for k, (s, r) in starts.items() if k != i and t-60 < s <= t]
        counts = tuple(sum(s > t-width and r == name for s, r in prefix)
                       for name in ("0.0", "1.0") for width in (2, 10, 60))
        out.append((t, i, F(stamp), g, int(yes), int(early), counts))
    return sorted(out)


def curve(p, fs):
    t = (np.arange(len(p)) - (len(p)-1)/2)/float(fs)
    design = np.column_stack((np.ones(len(t)), t, .5*t*t))
    v, a = np.linalg.lstsq(design, p-p.mean(), rcond=None)[0][1:]
    v2, a2 = dpl_check.curve(p, float(fs))
    assert max(abs(v-v2), abs(a-a2)) < 1e-9
    return float(v), float(abs(v)), float(a), math.log1p(abs(a)/.01)


def allowed(p, fs, left, right, limits):
    on, stop, skip, bad = limits
    return (0 <= left <= right < len(p) and left/fs >= on and right/fs <= stop and right/fs < skip
            and not any(a <= right/fs and b >= left/fs for a, b in bad)
            and np.isfinite(p[left:right+1]).all())


def features(p, fs, u, d, counts, g):
    # p ends at the last sample elapsed at d.
    j = int(d*fs)
    assert j == len(p)-1
    x = [float(p[-1])]
    for a, b in ((u-4, u-2), (u-2, u), (d-2, d)):
        x.extend(curve(p[int(a*fs):int(b*fs)+1], fs))
    x.extend((math.log(g), math.log(g)**2))
    x.extend(map(math.log1p, counts))
    return tuple(x)


def roster(candidates, p, fs, limits, stats, check=False):
    reserved = -1
    out = []
    for row in candidates:
        d, i, u, g, yes, early, counts = row
        left, now, through = (math.floor(x*fs) for x in (u-4, d, u+F(9, 2)))
        prefix = p[:now+1]
        if (d < limits[0]+30 or d > limits[1] or d >= limits[2]
                or not allowed(prefix, fs, left, now, limits)):
            stats["bad past"] += 1
            continue
        if left <= reserved:
            stats["overlap"] += 1
            continue
        reserved = through
        if check:
            out.append(row)
        else:
            out.append((row, features(prefix, fs, u, d, counts, g)))
    return out


def outcome(p, fs, u, d, limits, shift):
    left, right = [math.floor((u+shift+offset)*fs) for offset in (2, 4)]
    assert left/fs > d
    if not allowed(p, fs, left, right, limits):
        return np.nan
    return curve(p[left:right+1], fs)[-1]


def load(base, folder):
    rows, stats = [], Counter()
    for tag, marks, p, rate, limits in sources(base, folder):
        fs = F(rate)
        candidates = list(release(marks))
        direct = independent(marks, rate)
        assert candidates == direct
        stats["views"] += 1
        stats["outsider starts"] += sum(r[2] == "0.0" for r in marks)
        stats["scheduled"] += len(candidates)
        issued = roster(candidates, p, fs, limits, stats)
        assert [r for r, _ in issued] == roster(direct, p, fs, limits, Counter(), True)
        day = int(tag[2:4])*1000+int(tag[-4:-1])
        for (d, line, u, g, bit, early, counts), x in issued:
            ys = tuple(outcome(p, fs, u, d, limits, s) for s in SHIFTS)
            rows.append(Row(tag, day, GROUP[day % 1000], line, g, d, bit, early, x, ys))
    assert stats["views"] == 21
    assert stats["scheduled"] == stats["bad past"] + stats["overlap"] + len(rows)
    return rows, stats


def folds(rows, ok):
    for day in sorted(set(r.day for r in rows)):
        group = GROUP[day % 1000]
        train = [r for r, yes in zip(rows, ok) if r.day < day and r.group != group and yes]
        if (len(train) >= 50 and len(set(r.day for r in train)) >= 3
                and len(set(r.group for r in train)) >= 2
                and min(sum(r.bit == j for r in train) for j in (0, 1)) >= 10):
            yield day


def synthetic():
    toy = [(1, "10", "0.0", ".2", ".2"), (2, "11", "0.0", ".2", ""),
           (3, "12", "0.0", ".2", ".201"), (4, "20", "0.0", ".1", ".09")]
    a = list(release(toy))
    assert a == independent(toy, "13.5")
    assert [(r[4], r[5]) for r in a] == [(1, 0), (0, 0), (0, 0), (1, 1)]
    assert list(release(toy[:2])) == a[:2]
    p = np.zeros(350)
    limits = (-30, 40, 41, [])
    issued = roster(a, p, F(10), limits, Counter())
    p[105:150] = np.nan
    assert issued == roster(a, p, F(10), limits, Counter()) and len(issued) == 2
    assert not np.isfinite(outcome(p, F(10), a[0][2], a[0][0], limits, F(0)))


def report(rows, stats):
    print("counts", sorted(stats.items()))
    ok = np.array([np.isfinite(r.targets[0]) for r in rows])
    eligible = set(folds(rows, ok))
    print("issued", len(rows), "by bit", sorted(Counter(r.bit for r in rows).items()),
          "10ms changes", sum(r.bit != r.early for r in rows))
    for j, shift in enumerate(SHIFTS):
        print("lag", float(shift), "missing by bit",
              [sum(not np.isfinite(r.targets[j]) and r.bit == bit for r in rows) for bit in (0, 1)])
    print("day group issued missing test bit0 bit1")
    for day in sorted({r.day for r in rows}):
        cases = [r for r in rows if r.day == day]
        counts = [sum(r.bit == bit and np.isfinite(r.targets[0]) for r in cases) for bit in (0, 1)]
        print(day, cases[0].group, len(cases), len(cases)-sum(counts), int(day in eligible), *counts)
    test = [r for r, yes in zip(rows, ok) if yes and r.day in eligible]
    n = (len(test), len(set(r.group for r in test)), len(set(r.day for r in test)),
         sum(r.bit == 0 for r in test), sum(r.bit == 1 for r in test))
    print("chronological support n groups dates bit0 bit1", *n)
    print("adequate", all(x >= y for x, y in zip(n, (200, 4, 7, 30, 30))))
    print("PASS 23 digests, prefix versus decimal schedule, pressure fits and late/missing fixture")


if __name__ == "__main__":
    assert __debug__
    synthetic()
    report(*load(*sys.argv[1:]))
