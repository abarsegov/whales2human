"""PCG. Rebuild the pair list and test both orientations on the released timestamps."""
from collections import defaultdict
import csv
from datetime import datetime
from decimal import Decimal
import gzip
from pathlib import Path
import sys

import numpy as np


def read(path):
    with gzip.open(path, "rt", newline="") as f:
        yield from csv.DictReader(f)


def candidates(src):
    # tracks-2024 renumbers survivors in original order.
    angles = defaultdict(lambda: defaultdict(list))
    for row in read(src/"tracks-2024.csv.gz"):
        rec = row["recording"]
        assert row["day"] == rec.split(".")[0]+rec.split(".")[1][:8]
        angles[rec][int(row["whale"])].append((int(row["second"]), float(row["bearing"])))
    trains, labels = defaultdict(lambda: defaultdict(list)), {}
    for file in sorted((src/"gate").glob("clicks-*.csv.gz")):
        place = file.name.split("-")[1]
        for row in read(file):
            rec = place+"."+row["stretch"][:15]+"Z"
            index = int(row["track"])
            assert labels.setdefault((rec, index), row["what"]) == row["what"]
            value = Decimal(row["second"])*1000
            assert int(value) == value
            trains[rec][index].append(int(value))

    def once(values):
        ticks = np.sort(np.array(values, dtype=np.int64))
        return ticks[np.r_[True, np.diff(ticks) > 120]]

    def score(w):
        t, az = w.T
        t = (t-t.mean())/60
        line = np.column_stack((np.ones(len(t)), t))
        fit = np.linalg.lstsq(line, az, rcond=None)[0]
        residual = az-line @ fit
        sd = max(np.dot(residual, residual)/(len(t)-2), .05**2)**.5
        return np.clip(fit[1]*np.linalg.norm(t)/(np.sqrt(2)*sd), -3, 3)

    dropped, rows = [], []
    for rec, by_id in sorted(trains.items()):
        assert list(by_id) == list(range(len(by_id)))
        old = [i for i in by_id if labels[rec, i] == "kept"]
        assert len(angles.get(rec, {})) == len(old)
        times = {i:once(v) for i, v in by_id.items()}
        for i in by_id:
            why = labels[rec, i]
            if why.startswith("repeats "):
                j = int(why.split()[1])
                dropped.append((rec, i, j, times[max(i,j)], times[min(i,j)]))
        for i in range(len(old)):
            w = np.array(angles[rec][i])
            for j in range(i):
                z = np.array(angles[rec][j])
                start, end = max(w[0,0], z[0,0]), min(w[-1,0], z[-1,0])
                if end-start < 120:
                    continue
                p, q = (v[(v[:,0] >= start) & (v[:,0] <= end)] for v in (w,z))
                if min(len(p),len(q)) < 4:
                    continue
                delta = p[:,1].mean()-q[:,1].mean()
                if abs((delta+180)%360-180) < 12:
                    continue
                effect = score(p)*score(q)*np.cos(np.deg2rad(delta))
                rows.append((rec, i, j, times[old[i]], times[old[j]], effect))
    assert all(len(items) < 2 or key in trains for key,items in angles.items())
    return rows, dropped


def gate(a, b):
    # Released millisecond times, exact open upper edge on the 20 ms window.
    # Integer ticks below are 0.1 microseconds. For each possible right endpoint
    # count corrected delays strictly greater than right minus the window.
    fractions = []
    for start in range(max(a[0],b[0]), min(a[-1],b[-1]), 60000):
        end = start+60000
        p = a[(a >= start) & (a < end)]
        denominator = min(len(p), np.count_nonzero((b >= start) & (b < end)))
        if denominator < 12:
            continue
        q = b[(b >= start-8000) & (b < end+8000)]
        delay = np.subtract.outer(q, p)
        u, v = np.where(np.abs(delay) < 8000)
        d0 = delay[u,v]*10000
        age = p[v]-start
        best = 0
        if len(d0):
            ranks = np.arange(1, len(d0)+1)
            for k in range(-5,6):
                d = np.sort(d0-3*k*age)
                best = max(best, int(np.max(ranks-d.searchsorted(d-200000, side="right"))))
        fractions.append(best/denominator)
    hits = sum(s >= .4 for s in fractions)
    return bool(fractions) and 2*hits >= len(fractions), len(fractions), hits, np.median(fractions) if fractions else None


def run(src):
    ref = np.arange(0, 180000, 700, dtype=np.int64)
    assert gate(ref, ref+500)[0] and not gate(ref[:8], ref[:8])[0]
    rows, dropped = candidates(src)
    groups, latest, stats = {}, None, []
    run_id = -1
    for rec, i, j, a, b, effect in rows:
        site, stamp = rec.split(".")
        d = datetime.strptime(stamp[:8], "%Y%m%d")
        if latest is None or site != latest[0] or (d-latest[1]).days > 1:
            run_id += 1
        latest = site, d
        groups.setdefault(run_id, []).append(rec)
        stats.append((run_id,effect,gate(a,b),gate(b,a)))
    total = sum(abs(r[1]) for r in stats)
    weights = {k:sum(abs(r[1]) for r in stats if r[0]==k) for k in groups}
    heavy = max(weights, key=weights.get)
    print("Pairs, date runs, agreement", len(rows), len(groups), f"{sum(r[1] for r in stats)/total:.8f}")
    print("Heaviest run, absolute weight share", groups[heavy][0], groups[heavy][-1], f"{weights[heavy]/total:.6f}")
    print("Subset order n windows over-threshold flagged no-window median-of-medians max-of-medians")
    for label, panel in (("all",stats), ("heavy",[r for r in stats if r[0] == heavy])):
        for col, order in ((2,"original"),(3,"reverse")):
            vals = [r[col] for r in panel]
            mids = [v[3] for v in vals if v[1]]
            print(label, order, len(vals), sum(v[1] for v in vals), sum(v[2] for v in vals),
                  sum(v[0] for v in vals), len(vals)-len(mids), f"{np.median(mids):.6f}", f"{max(mids):.6f}")
    print("Pair exclusions changed on reversal", sum(r[2][0] != r[3][0] for r in stats))
    print("Excluded track, partner, original and reversed: flag minutes hits")
    for rec, i, j, a, b in dropped:
        print(rec, i, j, *gate(a,b)[:3], *gate(b,a)[:3])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(Path(sys.argv[1]))
