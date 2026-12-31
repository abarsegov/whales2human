"""FL249. Every representable camera offset for the 10 s signed step."""
from collections import defaultdict
from decimal import Decimal
from hashlib import sha1, sha256
from itertools import pairwise
from math import floor, fsum
from pathlib import Path
from struct import pack, unpack
import subprocess
import sys
from types import ModuleType

import numpy as np

SETUP = "120ce9b78e85e777c0417bff8ad4d4d3d0ca2fd7"
READER = "bf0f573d0b74ff62e3d67f204d1b5b8cb6186660"
EXPECTED = "54751d393c1fd3f0e82816055180dedd4329ce8bb35bb9fd58d22a6be817d97c"
PUBLISHED = {
    -1: (1.088520, 1.621594, 1.156815, 1.593539, 1.184870, .950648),
    0: (1.107917, 1.619784, 1.352641, 1.583510, 1.388915, 1.048214),
    1: (1.212330, 1.697705, 1.627572, 1.669524, 1.655753, 1.051161),
}


def blob(key):
    buf = subprocess.check_output(["git", "cat-file", "blob", key])
    assert sha1(b"blob %d\0" % len(buf)+buf).hexdigest() == key
    return buf.decode("utf-8-sig")


def module(key, name):
    inst = ModuleType(name)
    inst.__file__ = str(Path(__file__).resolve().parent/(name+".py"))
    sys.modules[name] = inst
    exec(compile(blob(key), inst.__file__, "exec"), vars(inst))
    return inst


cfg = module(SETUP, "settings")
module(cfg.S06_READER, "s06")
parent = module(READER, "depth_parent")


def inputs(args):
    csv, folder = map(Path, args)
    parent.require_pin(csv, cfg.S19A)
    codas, _ = parent.read_codas(csv)
    tracks = parent.read_records(folder)
    assert all(r.rate == 10 for r in tracks.values())
    return codas, tracks


def encode(x):
    assert x > 0
    return unpack(">Q", pack(">d", x))[0]


def decode(i):
    return unpack(">d", pack(">Q", i))[0]


def changes(lo, hi, f):
    # For a monotone integer function find the first float reaching
    # each new value. Downward jumps are handled by negating the values.
    start, stop = int(f(decode(lo))), int(f(decode(hi)))
    sign = 1 if start <= stop else -1
    for value in range(sign*start+1, sign*stop+1):
        a, b = lo, hi
        while a+1 < b:
            c = (a+b)//2
            if sign*f(decode(c)) >= value:
                b = c
            else:
                a = c
        assert sign*f(decode(b-1)) < value <= sign*f(decode(b))
        yield b


def mappings(when, record, tag):
    on, off = cfg.WEAR[tag]
    return (lambda x: when(x) <= record.last,
            lambda x: when(x)-90 >= 0,
            lambda x: when(x)-90 >= on,
            lambda x: when(x)+60 <= record.last,
            lambda x: when(x)+60 < off,
            lambda x: round((when(x)-90)*10),
            lambda x: round((when(x)+60)*10),
            lambda x: round(when(x)*10),
            lambda x: floor(when(x)*10))


def describe(cue, c, t, r, u):
    i, j = floor(t*10), floor(u*10)
    a, b = float(c.depth[i]), float(r.depth[j])
    direction = (a > b)-(a < b)
    first, last = cue.intervals[0], cue.intervals[-1]
    shape = (first > last)-(first < last)
    y = float(r.depth[j+100])
    base = b+(b-float(r.depth[j-100]))
    recent = b+2*(b-float(r.depth[j-50]))
    shift = shape*direction
    pred = (base, base+shift, base-shift, base+direction, base-direction, recent)
    err = tuple(abs(max(0., value)-y) for value in pred)
    return shape, direction, base, y, err


def crosschecks(codas, tracks):
    lines = []
    lookup = {c.row: c for rows in codas.values() for c in rows}
    for edge, expected in PUBLISHED.items():
        _, rows = parent.screens(codas, tracks, edge)
        daily = defaultdict(list)
        for (day, line), ref in rows.items():
            shape, direction, _, _, errors = describe(lookup[line], *ref)
            daily[day].append(errors)
            if edge == 0:
                lines.append(f"case {day} {line} {shape} {direction} "+
                             " ".join("%.6f" % x for x in errors))
        values = np.mean([np.mean(v, axis=0) for v in daily.values()], axis=0)
        assert np.max(abs(values-expected)) <= .00000051
        print("edge", edge, len(rows), *("%.6f" % x for x in values))
    assert len(lines) == 57 and sha256("\n".join(sorted(lines)).encode()).hexdigest() == EXPECTED


def overlaps(codas, a, b):
    links = defaultdict(list)
    for p in codas[a]:
        for q in codas[b]:
            if parent.same_intervals(p, q):
                d = Decimal(str(p.start))-Decimal(str(q.start))
                for key in [p.row, q.row]:
                    links[key].append((d-2, d+2))
    return links


def per_call(cue, c, r, other, sign, intervals, lo, hi):
    def state(x):
        if any(left <= Decimal(str(x)) <= right for left, right in intervals):
            return
        u = cue.end+sign*x
        if cue.start+sign*x < 0 or u > r.last or not parent.covered(other, r, u):
            return
        ca, rb = c.sample(cue.end), r.sample(u)
        if rb < 5 or abs(ca-rb) < 10:
            return
        return describe(cue, c, cue.end, r, u)

    funcs = [lambda x: cue.start+sign*x >= 0,
             *mappings(lambda x: cue.end+sign*x, r, other)]
    for left, right in intervals:
        funcs.extend([lambda x, k=left: Decimal(str(x)) >= k,
                      lambda x, k=right: Decimal(str(x)) > k])
    cuts = {lo, hi+1}
    for f in funcs:
        cuts.update(changes(lo, hi, f))
    for k, stop in pairwise(sorted(cuts)):
        left, right = decode(k), decode(stop-1)
        assert all(f(left) == f(right) for f in funcs)
        item = state(left)
        assert item == state(right)
        yield k, item


def snapshots(codas, tracks, pair):
    day, a, b, mid, span = pair
    links = overlaps(codas, a, b)
    lo, hi = encode(mid-span), encode(mid+span)
    updates = defaultdict(dict)
    for this, other, sign in [(a, b, -1), (b, a, 1)]:
        c, r = tracks[this], tracks[other]
        for cue in codas[this]:
            if cue.row in cfg.FLAGS or not parent.covered(this, c, cue.end):
                continue
            if c.sample(cue.end) < 5:
                continue
            for k, item in per_call(cue, c, r, other, sign, links[cue.row], lo, hi):
                updates[k][cue.row] = item
    for k in [lo, encode(mid), hi, hi+1]:
        updates[k]
    rows = {}
    for k, stop in pairwise(sorted(updates)):
        for row, item in updates[k].items():
            if item is None:
                rows.pop(row, None)
            else:
                rows[row] = item
        yield k, stop, rows.copy()


def gains(rows):
    return [fsum(x[4][j]-x[4][1] for x in rows.values())/len(rows) for j in (0, 2, 3, 4, 5)]


def check_cases(codas, tracks, pair, x, state):
    day, _, _, nominal, _ = pair
    assert nominal+(x-nominal) == x
    _, roster = parent.screens(codas, tracks, 0, offset_adjustments={day: x-nominal})
    match = {cue.row: cue for many in codas.values() for cue in many}
    expected = {n: describe(match[n], *info) for (d, n), info in roster.items() if d == day}
    assert expected == state


def summarize(codas, tracks, pair):
    day, a, b, mid, span = pair
    cells = list(snapshots(codas, tracks, pair))
    assert cells[0][0] == encode(mid-span) and cells[-1][1]-1 == encode(mid+span)
    assert all(c[1] == d[0] for c, d in pairwise(cells))
    sizes = [len(rows) for _, _, rows in cells]
    assert min(sizes) > 0
    wide = {tuple(sorted(i for i, v in rows.items() if v[0] < 0)) for _, _, rows in cells}
    tied = {tuple(sorted(i for i, v in rows.items() if not v[0])) for _, _, rows in cells}
    print(day, "cells", len(cells), "size", min(sizes), max(sizes),
          "wider", sorted(wide), "tied", sorted(tied))
    values = np.array([gains(rows) for _, _, rows in cells])
    test = {0, len(cells)-1, *values.argmin(axis=0), *values.argmax(axis=0)}
    if any(3399 in state for _, _, state in cells):
        cases = [(i, state[3399]) for i, (_, _, state) in enumerate(cells) if 3399 in state]
        print(day, "widening covered", len(cases), "directions", sorted({v[1] for i, v in cases}))
        residual = [v[2]-v[3] for i, v in cases]
        print("base minus actual range %.9f %.9f" % (min(residual), max(residual)),
              "min actual %.6f" % min(v[3] for i, v in cases))
        test.update(cases[k][0] for k in (np.argmin(residual), np.argmax(residual)))
    for j in test:
        k, z, rows = cells[j]
        for off in {decode(k), decode(z-1)}:
            check_cases(codas, tracks, pair, off, rows)
    lo, hi = values.min(axis=0), values.max(axis=0)
    print("date gain low", *("%.8f" % v for v in lo))
    print("date gain high", *("%.8f" % v for v in hi))
    return lo, hi


def main(args):
    codas, tracks = inputs(args)
    crosschecks(codas, tracks)
    print("gain over travel reverse toward away recent")
    bounds = [summarize(codas, tracks, pair) for pair in cfg.PAIRS]
    for label, x in zip(("low", "high"), np.mean(bounds, axis=0)):
        print("overall", label, *("%.9f" % v for v in x))


if __name__ == "__main__":
    main(sys.argv[1:])
