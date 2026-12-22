"""Shared shifts preserving within-cluster schedule, plan 89fa47c6."""
from bisect import bisect_left
from collections import defaultdict
import csv
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
import math
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from joint_mirror import HASHES


def groups(selected):
    out = []
    for row in sorted(selected):
        day, a, b, t, u, _, _ = row
        if day == "2015091":
            continue
        if not out or out[-1][-1][0] != day or t-out[-1][-1][3] > 600:
            out.append([])
        out[-1].append(row)
    return [g for g in out if len(g) >= 2]


def state(trace, i):
    def block(k):
        x = trace.x[k:k+20]
        return math.fsum(abs(float(r)-float(l)) for l, r in zip(x, x[1:]))
    c = block(i-20)
    return (int(5*block(i+20) < 4*c), int(5*block(i-60) < 4*c))


def clear(starts, i):
    lo, hi = Decimal(i-60)/10, Decimal(i+40)/10
    return bisect_left(starts, lo) == bisect_left(starts, hi)


def evaluate(group, shift, tr, marks):
    a, b, free = [], [], True
    for day, tag1, tag2, x, y, _, _ in group:
        i, j = math.ceil(x*10)+10*shift, math.ceil(y*10)+10*shift
        if not (tr[tag1].valid(i) and tr[tag2].valid(j)):
            return None
        free = free and clear(marks[tag1], i) and clear(marks[tag2], j)
        a.append(state(tr[tag1], i))
        b.append(state(tr[tag2], j))

    def one(side):
        hit = mean(F(p[side]*q[side]) for p, q in zip(a, b))
        other = F(sum(p[side]*q[side] for i, p in enumerate(a)
                      for j, q in enumerate(b) if i != j), len(a)*(len(b)-1))
        return hit, hit-other
    raw, e = one(0)
    _, mirror = one(1)
    return (raw, e, e-mirror), free


def combine(values, gr, mode="dates"):
    parts = defaultdict(list)
    for scores, group in zip(values, gr):
        date = group[0][0]
        if mode == "omit19" and date == "2015078":
            continue
        if mode == "mar31" and date != "2015090":
            continue
        parts["all" if mode == "pool" else date].extend([scores]*len(group))
    return tuple(mean(mean(x[k] for x in day) for day in parts.values()) for k in range(3))


def fmt(x):
    return f"{float(x):+.6f}"


def describe(name, orig, data):
    print(name, "n", len(data))
    if not data:
        return
    for i, key in enumerate(("joint", "E", "D")):
        v = sorted(x[i] for x in data.values())
        meet = sum(x >= orig[i] for x in v)
        print(key, fmt(orig[i]), fmt(mean(v)), fmt(v[math.ceil(len(v)*.05)-1]),
              fmt(v[math.ceil(len(v)*.95)-1]), meet, fmt(F(meet, len(v))))


def run(code, table, folder):
    for name, digest in HASHES.items():
        assert sha256((code/name).read_bytes()).hexdigest() == digest
    sys.path.insert(0, str(code.resolve()))
    import recount_quiet as orig
    import joint_quiet_recheck as check

    gr = groups(orig.select(table))
    assert [len(g) for g in gr] == [8, 2, 7, 14, 12, 6]
    tr = {tag: check.Trace(folder, tag) for tag in check.PRH_SHA}
    marks = defaultdict(list)
    with table.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            marks[row["Tag"][2:]].append(Decimal(row["TsTo"]))
    for seq in marks.values():
        seq.sort()
    shifts = [k for k in range(-300, 301) if abs(k) >= 10]
    assert shifts == check.SHIFTS and len(shifts) == 582
    real = [evaluate(g, 0, tr, marks)[0] for g in gr]
    reference = combine(real, gr)
    assert list(map(fmt, reference)) == ["+0.227564", "+0.097839", "+0.233919"]
    print("independent raw, E, D", *reference)
    keep, clean = {}, [[] for g in gr]
    for k in shifts:
        records = [evaluate(g, k, tr, marks) for g in gr]
        if all(item is not None for item in records):
            keep[k] = [item[0] for item in records]
        for bucket, item in zip(clean, records):
            if item is not None and item[1]:
                bucket.append(item[0])

    print("key unshifted mean q05 q95 countGE fractionGE")
    for mode in ("dates", "omit19", "pool", "mar31"):
        data = {k: combine(values, gr, mode) for k, values in keep.items()}
        describe(mode, combine(real, gr, mode), data)
        if mode == "dates" and data:
            for label, subset in (("earlier", lambda k: k < 0), ("later", lambda k: k > 0),
                                  ("short", lambda k: abs(k) <= 60), ("grid", lambda k: k % 10 == 0)):
                describe(label, reference, {k: v for k, v in data.items() if subset(k)})
            for extreme in (min, max):
                value = extreme(v[1] for v in data.values())
                print("extreme E", fmt(value), "first shift", min(k for k in data if data[k][1] == value))
    print("clean clusters n shifts", [(len(g), len(b)) for g, b in zip(gr, clean)])
    if min(map(len, clean)) >= 10:
        expected = [tuple(map(mean, zip(*part))) for part in clean]
        print("clean mean joint E D", *map(fmt, combine(expected, gr)))
    else:
        print("clean comparison withheld")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
