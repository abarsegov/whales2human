"""EREF-01. Horizontal reference translation sensitivity for the GHI table."""
from collections import defaultdict
import csv
from hashlib import sha256
from heapq import heappop, heappush
from math import dist, hypot, inf, sqrt
from pathlib import Path
from statistics import median
import sys

import reference_check

SHA = "c2d132975cfa63ab79d14e3ab5760ba3a763639ee7839f650f20baa15a4bbef8"
GRID = set(range(615, 1476, 20))
NAMES = {'full sound, depth searched': 'search', 'full sound, depth told': 'told',
         'echoes as ears': 'echo', 'echoes as ears, mended numbers': 'corrected'}


def sub(a, b):
    return a[0]-b[0], a[1]-b[1]


def read(path, verbose=True):
    data = Path(path).read_bytes().replace(b'\r\n', b'\n')
    assert sha256(data).hexdigest() == SHA
    reference = {}
    tracks = defaultdict(dict)
    residual = defaultdict(dict)
    discrepancy = []
    for row in csv.DictReader(data.decode().splitlines()):
        if row['microphones'] != 'GHI' or row['how'] not in NAMES:
            continue
        k, t = NAMES[row['how']], int(row['s'])
        loc = tuple(float(row[f]) for f in ('east', 'north'))
        truth = tuple(float(row['published_'+f]) for f in ('east', 'north'))
        assert t in GRID and t not in tracks[k]
        assert reference.setdefault(t, truth) == truth
        tracks[k][t] = loc
        residual[k][t] = sub(loc, truth)
        discrepancy.append(abs(dist(loc, truth)-float(row['off'])))
    if verbose:
        print("Grid, union, maximum distance discrepancy", len(GRID), len(reference), f"{max(discrepancy):.6f}")
        print("Method, placed, median, all-grid lower and upper median (metres)")
    assert len(GRID) == 44 and max(discrepancy) <= 1
    for k, n, reported in [('search', 31, 1262), ('told', 39, 1400), ('echo', 40, 54),
                           ('corrected', 41, 21)]:
        errors = [hypot(x, y) for x, y in residual[k].values()]
        missing = len(GRID)-len(errors)
        if verbose:
            print(k, len(errors), *(f"{median(errors+extra):.6f}"
                                   for extra in ([], [0.]*missing, [inf]*missing)))
        assert len(errors) == n and abs(median(errors)-reported) <= 1
    return tracks, reference, residual


def error(points, x, y):
    return median(hypot(u-x, v-y) for u, v in points)


def search(b, a, ratio, limit, allowance=0.):
    # Find the shortest shift with median(b) > ratio * median(a) + allowance.
    # For an absolute threshold the right side is ratio + allowance.
    lip = 1+ratio if a else 1.
    def gap(x, y):
        return error(b, x, y)-ratio*(error(a, x, y) if a else 1.)-allowance
    def box(x, y, h):
        return (hypot(max(0., abs(x)-h), max(0., abs(y)-h)), h, x, y)

    todo = [box(0., 0., limit)]
    best, witness, tried = inf, None, 0
    while todo:
        lower, h, x, y = heappop(todo)
        if lower > limit+1e-9 or lower >= best-.16:
            break
        tried += 1
        if tried > 200000:
            raise RuntimeError("unresolved search")
        f = gap(x, y)
        r = hypot(x, y)
        if f > 1e-8 and r <= limit and r < best:
            best, witness = r, (x, y)
        if f+lip*sqrt(2)*h < -1e-9:
            continue
        h /= 2
        for dx in (-h, h):
            for dy in (-h, h):
                heappush(todo, box(x+dx, y+dy, h))
    if witness is None:
        return limit, None, tried
    return max(0., best-.20), witness, tried


def report(label, b, a, ratio):
    low, witness, boxes = search(b, a, ratio, 150.)
    checked = reference_check.certify(b, a, ratio, low)
    assert witness is not None and low > 0
    x, y = witness
    mb = error(b, x, y)
    ma = error(a, x, y) if a else 1.
    assert mb > ratio*ma
    print(label, "safe, fail, east, north, left and right errors, boxes, independent boxes",
          *(f"{v:.6f}" for v in (low, hypot(x, y), x, y, mb, ratio*ma)), boxes, checked)
    # For a challenge robust to coordinate rounding, seek a witness whose gap
    # exceeds the maximum rounding effect. Otherwise check the full 50 m disk.
    tol = .8*(1+ratio if a else 1.)
    first = error(b, 0., 0.)
    last = ratio*(error(a, 0., 0.) if a else 1.)
    print(label, "zero shift, left, right, worst rounding margin",
          *(f"{v:.6f}" for v in (first, last, last-first-tol)))
    _, hard, _ = search(b, a, ratio, 50., tol)
    if hard is not None:
        x, y = hard
        assert hypot(x, y) <= 50.
        surplus = error(b, x, y)-ratio*(error(a, x, y) if a else 1.)-tol
        assert surplus > 0
        print(label, "within 50, rounding-proof failure: east, north, excess",
              f"{x:.6f} {y:.6f} {surplus:.6f}")
    else:
        # Lipschitz sufficiency for every shift plus rounding.
        robust = last-first > (1+ratio if a else 1.)*50+tol
        print(label, "within 50, rounding status", "pass" if robust else "unresolved")


def main(path):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    tracks, reference, r = read(path)
    echo = list(r["echo"].values())
    print("Echo coverage", len(echo), len(GRID), len(echo)/len(GRID) >= .8)
    report("absolute", echo, None, 100.)
    for k in ("search", "told"):
        # Median full can decrease by d, median echo can increase by d.
        sep = error(list(r[k].values()), 0, 0)-2*error(echo, 0, 0)
        guaranteed = sep/3-.8
        assert guaranteed > 50
        print(k, "factor two safe radius after rounding, remaining gap at 50",
              f"{guaranteed:.6f} {sep-3*(50+.8):.6f}")
    for label, common in (("placed", False), ("paired", True)):
        keys = sorted(r["echo"].keys() & r["corrected"].keys())
        a = [r["echo"][t] for t in keys] if common else echo
        b = [r["corrected"][t] for t in keys] if common else list(r["corrected"].values())
        print(label, "counts echo and corrected", len(a), len(b))
        report(label+" two-thirds", b, a, 2/3)
        report(label+" better", b, a, 1.)


if __name__ == "__main__":
    main(sys.argv[1])
