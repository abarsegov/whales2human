"""FL275. Do the additional returns carry the witness timing deviation?"""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from itertools import combinations
import io
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import field
import transfer
from field import a, p, w


def projections(row):
    # Recompute from integer ticks rather than from rounded midpoints.
    x, m, y, first, last = (int(row[k]) for k in ("wA", "wM", "wB", "a", "b"))
    assert x < m < y and first < last
    q = first+(last-first)*F(m-x, y-x)
    t = (q, first+last-q, q-1920, q+1920)
    centers = tuple(map(round, t))
    assert centers == tuple(int(row["at_"+k]) for k in ("q", "mirror", "early", "late"))
    interior = first+2400+64 <= min(centers) and max(centers)+64 <= last-2400
    disjoint = min(abs(i-j) for i, j in combinations(centers, 2)) > 128
    return centers, interior, disjoint


def hit(marks, t, direction):
    dot = any(abs(k-t) <= 64 and v @ direction >= field.COS for k, v in marks)
    chord = any(t-64 <= k <= t+64 and np.linalg.norm(v-direction) <= field.CHORD
                for k, v in marks)
    assert dot == chord
    return int(dot)


def measure(directory):
    devices = {r["recorder"][-3:]:r for r in csv.DictReader(io.StringIO(p.src(p.GEOMETRY)))
               if r["recorder"] in ("BLE2018-384", "BLE2019-705")}
    m, links = p.imports()
    center = w.fitters(m, links)[1]
    rows = []
    counts = Counter()
    for name, (meta, gaps) in sorted(transfer.roster().items()):
        raw = a.decode(name, (directory/(name+".clip")).read_bytes())
        instrument = meta["target"]
        cal = links.calibration(devices[instrument])
        x = raw.T.astype("f4") / np.float32(2**31)
        origin = 0 if instrument == "384" else (325-int(meta["delta"]))*16000
        wanted = []
        for gap in gaps:
            centers, interior, disjoint = projections(gap)
            for t in centers if interior else centers[:1]:
                wanted.append(dict(a=gap["a"], at_q=t))
        ordinary, short, shift, aligned = field.readouts(x, cal, origin, wanted, m, links, center)
        for gap in gaps:
            direction, = [v for k, v in ordinary if k == int(gap["a"])]
            centers, interior, disjoint = projections(gap)
            q = centers[0]
            assert hit(short, q, direction) == int(gap["short"])
            assert hit(shift, q, direction) == int(gap["shift"])
            counts["all"] += 1
            if not interior:
                counts["edge"] += 1
                continue
            assert not any(hit(ordinary, t, direction) for t in centers)
            counts["disjoint" if disjoint else "overlap"] += 1
            changes = tuple((hit(short, t, direction), hit(aligned, t, direction)) for t in centers)
            rows.append((meta["file384"][:8], name, instrument, disjoint, changes))
    print("geometry", sorted(counts.items()))
    return rows


def changes(r):
    return tuple(b-a for a, b in r[-1])


def outcomes(r):
    q, mirror, early, late = changes(r)
    return (F(q), F(mirror), F(early), F(late), F(q-mirror), F(2*q-early-late, 2))


def score(rows):
    files = defaultdict(list)
    for r in rows:
        files[r[0], r[1]].append(outcomes(r))
    days = defaultdict(list)
    for (date, _), values in files.items():
        days[date].append(tuple(map(mean, zip(*values))))
    daily = [tuple(map(mean, zip(*values))) for values in days.values()]
    result = tuple(map(mean, zip(*daily)))
    dates_n = Counter(d for d, _ in files)
    direct = [F(0)]*6
    for r in rows:
        denom = len(days)*dates_n[r[0]]*len(files[r[:2]])
        for i, val in enumerate(outcomes(r)):
            direct[i] += val/denom
    assert tuple(direct) == result
    return result


def show(name, rows, detail=False):
    if not rows:
        print(name, "no support")
        return False
    def fmt(values):
        return " ".join(f"{float(100*v):.4f}" for v in values)
    result = score(rows)
    dates = sorted({r[0] for r in rows})
    print(name, len(rows), len({r[1] for r in rows}), len(dates), fmt(result))
    if detail:
        for j, key in enumerate(("q", "mirror", "early", "late")):
            print(key, "00 01 10 11", *(sum(r[-1][j] == (i, k) for r in rows)
                  for i in (0, 1) for k in (0, 1)))
            if j:
                counts = Counter((changes(r)[0], changes(r)[j]) for r in rows)
                print("D(q) by D("+key+"), -1/0/+1",
                      [[counts[x, y] for y in (-1, 0, 1)] for x in (-1, 0, 1)])
    both = []
    instruments = []
    for unit in ("384", "705"):
        part = [r for r in rows if r[2] == unit]
        instruments.append(len(part))
        if part:
            vals = score(part)
            print(" target", unit, len(part), fmt(vals))
            both.append(vals)
    if len(dates) > 1:
        omit = [score([r for r in rows if r[0] != day]) for day in dates]
        print(" omission min", fmt(map(min, zip(*omit))))
        print(" omission max", fmt(map(max, zip(*omit))))
        both.extend(omit)
    support = len(rows) >= 50 and len(dates) >= 4 and min(instruments) >= 10
    gate = all(result[k] >= F(1, 10) for k in (0, 4, 5))
    stable = all(v[k] > 0 for v in both for k in (0, 4, 5))
    if detail:
        print("support, magnitude, stable, joint", support, gate, stable, support and gate and stable)
    return support and gate and stable


if __name__ == "__main__":
    assert __debug__
    all_rows = measure(Path(sys.argv[1]))
    print("rows files dates, D(q mirror early late) q-mirror q-mean(shifts), percentage points")
    show("disjoint", [r for r in all_rows if r[3]], True)
    show("interior", all_rows)
