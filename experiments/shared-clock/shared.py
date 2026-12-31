"""Exact central count extrema under a single inverse clock for each REC."""
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha1
from itertools import combinations
from math import floor, ceil
from pathlib import Path
from types import SimpleNamespace
import importlib.util
import sys
import tempfile

import numpy as np

PINS = {
    "inputs.sha256": "e711513dbd5ce95050a53d50fde17670795bbac4",
    "pulses.py": "f5922684073cac2cd84af20b659cba8c235cdda3",
    "quartets.py": "defafd3a9d0d9ac1e21ae2b28515bb7049159a32",
    "check.py": "b7071c00ab1cafd89e74985dcb315997ca849822"
}
W, R = 500000, 600
SHIFTS = np.array([s*120*j for s in (-1, 1) for j in range(20, 201)])


def reader(folder, temp):
    # Import from a clean directory containing only reviewed T-5353 blobs.
    for name, pin in PINS.items():
        data = (Path(folder)/name).read_bytes().replace(b"\r\n", b"\n")
        assert sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest() == pin
        (Path(temp)/name).write_bytes(data)
    spec = importlib.util.spec_from_file_location("parent", Path(temp)/"check.py")
    p = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p)
    return p


def index(x):
    return 2*floor(x) + int(x.denominator != 1)


def window_max(e, size):
    # Exact sliding maxima by left/right cumulative maxima of disjoint chunks.
    a = np.pad(e, (0, (-len(e)) % size)).reshape(-1, size)
    pre = np.maximum.accumulate(a, axis=1).ravel()
    suf = np.maximum.accumulate(a[:, ::-1], axis=1)[:, ::-1].ravel()
    return np.maximum(suf[:len(e)-size+1], pre[size-1:len(e)])


def table(p, e, a, b):
    # Half-index 2i corresponds to a point, 2i+1 to (i, i+1).
    first = floor(a)-24000-R
    part = np.asarray(e, dtype=np.int64)[first:floor(b)+24000+R+1]
    pos = np.arange(index(a), index(b)+1)
    start = pos//2-R-first
    cols = np.r_[0, SHIFTS]
    out = np.empty((len(pos), len(cols)), dtype=np.int64)
    for r in (0, 1):
        idx = pos % 2 == r
        if idx.any():
            x = window_max(part, 2*R+1-r)
            out[idx] = x[(start[idx]+r)[:, None]+cols]
    f = np.partition(out[:, 1:], (180, 181), axis=1)
    thresh = 2*(f[:, 180] + f[:, 181])
    hits = out[:, 0] > thresh
    assert bool(np.all(hits)) == p.dense(e, a, b)[0]
    for i in {0, len(pos)//2, len(pos)-1}:
        x = Q(int(pos[i]), 2)
        assert out[i, 0] == p.peak(e, x, x)
        assert thresh[i] == 2*p.median2(p.peak(e, x+dt, x+dt) for dt in p.DENSE)
    breaks = []
    for j in range(ceil(a), floor(b)+1):
        i = 2*j-index(a)
        if np.any(hits[max(0, i-1):i+2] != hits[i]):
            breaks.append(j)
    return index(a), hits, thresh, breaks


class Clock:
    def __init__(self, x, y, points):
        self.lower = [(k, -t-W) for k, t in zip(x, y)]
        self.upper = [(k, -t+W) for k, t in zip(x, y)]
        self.vertices = [(1/b, -a/b) for a, b in points]
        self.us = sorted({pt[0] for pt in self.vertices})
        for u, v in self.vertices:
            l, h = self.interval(u)
            assert l <= v <= h and Q(3, 25250) <= u <= Q(1, 8250)

    def interval(self, u):
        return max(c+d*u for c, d in self.lower), min(c+d*u for c, d in self.upper)


def dataset(p, raw, qs, seq, found, s01, rec, i, j):
    blocks = p.components(raw[rec])
    assert len(blocks) == (36 if rec == 124 else 21)
    x, y, times, rest = p.joint(qs, blocks, i, j, seq, found)
    mid = Q(x[len(qs[i])-1], 2)
    vertices = p.vertices(x, y, W)
    clock = Clock(x, y, vertices)
    gates = p.gates(mid, rest, times, vertices, j)
    energy = {k: p.energy(blocks[k][2]) for k in {k for k, _, _ in gates}}
    marks = p.marked(s01, rec)
    original = p.compare(gates, energy, blocks, marks)
    expected = ([(42, 32, 21, 13, 31, 42), (32, 24, 15, 11, 26, 32)] if rec == 124
                else [(29, 28, 16, 9, 27, 29), (19, 18, 12, 8, 18, 19)])
    assert original == expected
    print("replay", rec, original)
    by_range = {}
    for t in times:
        values = [u*t+v for u, v in clock.vertices]
        by_range[min(values), max(values)] = t
    rows = []
    for k, a, b in gates:
        origin, ok, _ = rest[k]
        t = by_range[origin+a, origin+b]
        clean = ok and all(z < blocks[k][0]+a-3000 or z > blocks[k][0]+b+3000 for z in marks)
        first, hits, thresh, breaks = table(p, energy[k], a, b)
        rows.append(SimpleNamespace(k=k, origin=origin, t=t, clean=clean, first=first,
                                    hits=hits, thresh=thresh, breaks=breaks, e=energy[k]))
    assert len([r for r in rows if r.clean]) == expected[1][0]
    return clock, rows


def samples(values):
    ordered = sorted(set(values))
    for j, x in enumerate(ordered):
        if j:
            yield (ordered[j-1]+x)/2
        yield x


def center(row, u, v):
    return u*row.t+v-row.origin


def status(row, u, v):
    cell = index(center(row, u, v))-row.first
    assert 0 <= cell < len(row.hits)
    return int(row.hits[cell])


def extrema(clock, rows):
    cuts = {(j+r.origin, -r.t) for r in rows for j in r.breaks}
    rates = set(clock.us)
    # u, v are inverse-clock slope and offset. A cut is v = c + d u.
    for (c, d), (a, b) in combinations([*cuts, *clock.lower, *clock.upper], 2):
        if d == b:
            continue
        u = Q(a-c, d-b)
        if clock.us[0] <= u <= clock.us[-1]:
            lo, hi = clock.interval(u)
            if lo <= c+d*u <= hi:
                rates.add(u)
    trial = {u: clock.interval(u) for u in samples(rates)}
    count = 0
    best, worst, first = -1, len(rows)+1, None
    changing = [r for r in rows if r.breaks]
    fixed = sum(int(r.hits[0]) for r in rows if not r.breaks)
    for u, (lo, hi) in trial.items():
        assert lo <= hi and Q(3, 25250) <= u <= Q(1, 8250)
        boundaries = {lo, hi}
        boundaries.update(c+d*u for c, d in cuts if lo <= c+d*u <= hi)
        for v in samples(boundaries):
            assert lo <= v <= hi
            count += 1
            if count > 500000:
                raise RuntimeError("unresolved, exceeded clock budget")
            n = fixed + sum(status(r, u, v) for r in changing)
            if n < worst:
                worst, first = n, (u, v)
            best = max(n, best)
    assert first and worst == sum(status(r, *first) for r in rows)
    print("breaks rates maps fixed min max", len(cuts), len(trial), count, fixed, worst, best)
    return worst, first


def intervals(row, x, thresh):
    lo = ceil(x)-24000-R
    hi = floor(x)+24000+R
    good = np.flatnonzero(np.asarray(row.e)[lo:hi+1] > thresh)+lo
    if len(good) == 0:
        return
    # Join overlapping closed success intervals of one mark before sweeping.
    gaps = np.flatnonzero(np.diff(good) > 2*R)
    for left, right in zip(good[np.r_[0, gaps+1]], good[np.r_[gaps, len(good)-1]]):
        for low, high in ((-24000, -2400), (2400, 24000)):
            a = max(Q(low), int(left)-R-x)
            b = min(Q(high), int(right)+R-x)
            if a <= b:
                yield a, b


def witness(p, rows, u, v):
    grouped = defaultdict(list)
    for row in rows:
        x = center(row, u, v)
        thresh = int(row.thresh[index(x)-row.first])
        assert thresh == 2*p.median2(p.peak(row.e, x+j, x+j) for j in p.DENSE)
        assert status(row, u, v) == (p.peak(row.e, x, x) > thresh)
        grouped[row.k].append((row, x, thresh))
    total = 0
    for part in grouped.values():
        events = []
        for row, x, thresh in part:
            for a, b in intervals(row, x, thresh):
                events.extend([(a, -1), (b, 1)])
        live, top, when = 0, 0, Q(2400)
        for dt, flag in sorted(events):
            live -= flag
            if live > top:
                top, when = live, dt
        assert live == 0 and 2400 <= abs(when) <= 24000
        assert top == sum(p.peak(r.e, x+when, x+when) > h for r, x, h in part)
        total += top
    return total


def main(folder, audio, table_path, archive, s01):
    with tempfile.TemporaryDirectory() as temp:
        p = reader(folder, temp)
        raw = p.inputs(audio, table_path)
        qs = p.questions(raw)
        seq, found = p.locate(archive, qs)
        strict = full = displaced = 0
        for rec, i, j in [(124, 1243, 1244), (7071, 1377, 1385)]:
            clock, rows = dataset(p, raw, qs, seq, found, s01, rec, i, j)
            print(rec, "full")
            full += extrema(clock, rows)[0]
            print(rec, "strict")
            clean = [r for r in rows if r.clean]
            n, point = extrema(clock, clean)
            alt = witness(p, clean, *point)
            print("first strict minimizer vs attainable shifted", n, alt)
            strict += n
            displaced += alt
        assert 60 <= full <= 71 and 42 <= strict <= 51 and displaced <= 44
        print("full minimum vs original cap", full, 58)
        print("strict minimum vs original cap and witness", strict, 44, displaced)
        print("strict", "separated" if strict > 44 else
              "tie or worse feasible" if displaced >= strict else "unresolved")


if __name__ == "__main__":
    main(*sys.argv[1:])
