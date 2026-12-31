"""Re-evaluate the strict tie with separate energy, clock and shift calculations."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations
from math import ceil, floor
from pathlib import Path
import importlib.util
import sys
import tempfile

import numpy as np


spec = importlib.util.spec_from_file_location("central", Path(__file__).with_name("shared.py"))
central = importlib.util.module_from_spec(spec)
spec.loader.exec_module(central)
D = np.r_[np.arange(-24000, -2399), np.arange(2400, 24001)]
MS = (D % 120) == 0
SAFE = (abs(D) > 2400) & (abs(D) < 24000)
SHIFTS = D[MS]
assert len(SHIFTS) == 362
MIX = [Q(1, 2**i) for i in range(11)] + [Q(0)]


def known(p, path, qs):
    p.pulses.digest(path, p.SHA["clall.txt"])
    seq = set()
    with open(path, "rb") as f:
        for line in f:
            if b'"sw15_061a"' in line:
                _, t, label, _ = line.split()
                assert label == b'"sw15_061a"'
                seq.add(round(float(t)*10**9))
    seq = sorted(seq)
    found = {k: [(label, j) for j in p.starts(seq, x)] for k, x in qs.items()}
    assert len(found[1243]) == len(found[1377]) == 1
    return seq, found


def polygon(x, y):
    # Lines in (rate, intercept), represented as A*rate+B*intercept=C.
    lines = [(i, 1, j+s*500000) for i, j in zip(x, y) for s in (-1, 1)]
    lines.extend([(1, 0, 8250), (3, 0, 25250)])
    points = set()
    for (a,b,c), (d,e,f) in combinations(lines, 2):
        det = a*e-d*b
        if not det:
            continue
        rate, offset = Q(c*e-f*b, det), Q(a*f-d*c, det)
        if 8250 <= rate <= Q(25250, 3) and all(
                abs(offset+rate*i-j) <= 500000 for i, j in zip(x, y)):
            points.add((rate, offset))
    assert len(points) >= 3
    return sorted((1/r, -o/r) for r, o in points)


def pressure(pcm):
    xy = np.frombuffer(pcm, dtype="<i2").reshape(-1, 2).astype(np.int64)
    power = np.sum(np.diff(xy, axis=0, prepend=np.zeros((1, 2), np.int64))**2, axis=1)
    cumulative = np.r_[np.int64(0), np.cumsum(power)]
    return np.pad(np.maximum(1, cumulative[61:]-cumulative[:-61]), (30,30))


class Mark:
    def __init__(self, k, y, origin, e, low, high):
        self.k, self.y, self.o = k, y, origin
        self.start = floor(low)-24604
        self.e = e[self.start:ceil(high)+24605]
        assert self.start >= 0 and self.start+len(self.e) >= ceil(high)+24603
        # Each gate is 1196..1203 frames. Two overlapping length-1024
        # maxima cover it. Build the latter by interval doubling.
        z = self.e
        for j in range(10):
            step = 2**j
            z = np.maximum(z[step:], z[:-step])
        self.z = z

    def scan(self, uv):
        x = self.y*uv[0]+uv[1]-self.o-self.start
        left, right = ceil(x)-600, floor(x)+600

        def peaks(delta, pad):
            return np.maximum(self.z[left-pad+delta], self.z[right+pad-1023+delta])

        def threshold(pad):
            m = np.sort(peaks(SHIFTS, pad))
            return 2*(m[180]+m[181])

        th = threshold(0)
        central_hit = peaks(0, 0) > th
        ctrl = peaks(D, 0) > th
        generous = peaks(0, 1) > threshold(-1)
        severe = peaks(D, -2) > threshold(1)
        assert central_hit <= generous and np.all(severe <= ctrl)
        direct = sorted(self.e[left+d:right+d+1].max() for d in map(int, SHIFTS))
        assert th == 2*(direct[180]+direct[181])
        assert central_hit == (max(self.e[left:right+1]) > th)
        return int(central_hit), ctrl, int(generous), severe, (self.e, left, right, th)


def strict(p, raw, qs, seq, found, s01, rec, i, j):
    parts = p.components(raw[rec])
    x, y, times, rest = p.joint(qs, parts, i, j, seq, found)
    poly = polygon(x, y)
    assert set(poly) == {(1/b, -a/b) for a, b in p.vertices(x, y, 500000)}
    middle = Q(x[len(qs[i])-1], 2)
    excluded = p.marked(s01, rec)
    rows = []
    for k, (o, valid, pcm) in rest.items():
        if k == j or not valid:
            continue
        e = None
        for t in times:
            centers = [u*t+v for u, v in poly]
            lo, hi = min(centers), max(centers)
            if lo < middle-3600000 or hi > middle+3600000:
                continue
            if lo-o < 25380 or hi-o > len(pcm)//4-1-25380:
                continue
            zero = parts[k][0]-o
            if any(lo+zero-3000 <= z <= hi+zero+3000 for z in excluded):
                continue
            if e is None:
                e = pressure(pcm)
                assert np.array_equal(e, np.asarray(p.energy(pcm)))
            rows.append(Mark(k, t, o, e, lo-o, hi-o))
    assert (len(rows), len({r.k for r in rows})) == ((32,11) if rec == 124 else (19,8))
    return x, y, poly, rows


def score(rows, point):
    counts = [0]*5
    grouped = defaultdict(list)
    for r in rows:
        grouped[r.k].append(r.scan(point))
    for group in grouped.values():
        nominal, ctrl, generous, severe, direct = zip(*group)
        hits = np.sum(ctrl, axis=0)
        stable = np.sum(severe, axis=0)
        for mask in (np.ones_like(MS), MS):
            pos = np.flatnonzero(mask)[np.argmax(hits[mask])]
            dt = int(D[pos])
            assert hits[pos] == sum(e[l+dt:r+dt+1].max() > threshold
                                    for e, l, r, threshold in direct)
        counts[0] += sum(nominal)
        counts[1] += int(max(hits))
        counts[2] += int(max(hits[MS]))
        counts[3] += sum(generous)
        counts[4] += int(max(stable[SAFE]))
    return counts


def run(folder, audio, table, archive, s01):
    with tempfile.TemporaryDirectory() as temp:
        p = central.reader(folder, temp)
        raw = p.inputs(audio, table)
        qs = p.questions(raw)
        seq, found = known(p, archive, qs)
        totals = np.zeros((len(MIX), 5), dtype=int)
        minimum = []
        for rec, i, j, target in [(124, 1243, 1244, 24), (7071, 1377, 1385, 18)]:
            x, y, poly, rows = strict(p, raw, qs, seq, found, s01, rec, i, j)
            avg = [sum(z)/len(poly) for z in zip(*poly)]
            print("block", rec, "marks", len(rows), "components", len({r.k for r in rows}))
            print("fraction central shift_frames shift_ms upper_central lower_shift")
            for h, f in enumerate(MIX):
                uv = tuple(a*(1-f) + f*b for a, b in zip(poly[0], avg))
                u, v = uv
                if f:
                    assert Q(3,25250) < u < Q(1,8250)
                    assert all(abs((s-v)/u-t) < 500000 for s,t in zip(x,y))
                z = score(rows, uv)
                totals[h] += z
                print(f, *z)
            if z[0] != target:
                clock, original = central.dataset(p, raw, qs, seq, found, s01, rec, i, j)
                _, first = central.extrema(clock, [r for r in original if r.clean])
                z = score(rows, first)
                print("first minimizing map instead", *z)
            assert z[0] == target
            minimum.append(z)
        print("total central shift_frames shift_ms upper_central lower_shift")
        for f, result in zip(MIX, totals):
            print(f, *result)
        print("minimum maps", *np.sum(minimum, axis=0))
        for a,b in ((0,1),(0,2),(3,4)):
            print("interior displaced >= central", a, b, int(sum(totals[:-1,b]>=totals[:-1,a])),
                  "of",len(MIX)-1)


if __name__ == "__main__":
    run(*sys.argv[1:])
