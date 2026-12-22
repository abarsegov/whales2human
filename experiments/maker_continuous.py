"""Exact clipping for continuous clock and link-deletion checks on T-1338."""
from fractions import Fraction as Q
from pathlib import Path
import hashlib
import importlib.util
import sys

import numpy as np


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


g = module("range_check", Path(__file__).with_name("maker_range.py"))
box = [(Q(-1), Q(-50)), (Q(1), Q(-50)), (Q(1), Q(50)), (Q(-1), Q(50))]


def value(line, pt):
    a, b, c = line
    return a*pt[0] + b*pt[1] + c


def scale(line, k, extra=0):
    a, b, c = line
    return a*k, b*k, c*k+extra


def clip(poly, line):
    """Intersect a convex polygon, segment or point with line >= 0."""
    if not poly:
        return []
    out = []
    u, x = poly[-1], value(line, poly[-1])
    for v in poly:
        y = value(line, v)
        if x*y < 0:
            p = x/(x-y)
            out.append(tuple(a + p*(b-a) for a, b in zip(u, v)))
        if y >= 0:
            out.append(v)
        u, x = v, y
    return list(dict.fromkeys(out))


def strip(poly, line, r):
    return clip(clip(poly, scale(line, 1, r)), scale(line, -1, r))


def halves(cells, line, floor=0):
    new = []
    for cell in cells:
        for side in (-1, 1):
            part = clip(cell, scale(line, side, -floor))
            if part:
                new.append(part)
    return new


def rate(cells, x, y, r):
    strips = [tuple(a+k*b for a, b in zip(x, y)) for k in (-1, 1)]
    out = []
    for poly in cells:
        pieces = [strip(poly, s, r) for s in strips]
        if poly in pieces:
            out.append(poly)
        else:
            out.extend(part for part in pieces if part)
    return out


def center(pts):
    return tuple(sum(z)/len(pts) for z in zip(*pts))


def probes(cells):
    # Each score sign is constant in the relative interior of each face.
    points = set()
    for cell in cells:
        points.update(cell)
        points.add(center(cell))
        for i, v in enumerate(cell):
            points.add(center([cell[i-1], v]))
    return points


def sign(x):
    return int(x > 0) - int(x < 0)


def tests():
    z = (Q(1), Q(0), Q(0))
    w = (Q(0), Q(1), Q(0))
    line = strip(box, z, 0)
    assert len(line) == 2 and strip(line, w, 0) == [(0, 0)]
    assert {sign(value(z, p)) for p in probes(halves([box], z))} == {-1, 0, 1}
    assert not halves([box], z, Q(2))
    assert len(probes(halves([box], z, Q(1)))) == 6
    for p in probes(rate([box], z, w, Q(1, 3))):
        assert abs(abs(p[0])-abs(p[1])) <= Q(1, 3)
    for a in range(-5, 6):
        for b in range(-5, 6):
            assert abs(abs(a)-abs(b)) == min(abs(a-b), abs(a+b))


def summarize(cells, lines, names, target, earlier=()):
    ys = set()
    for pt in probes(cells):
        if any(names[i]*value(lines[i], pt) <= 0 for i in earlier):
            continue
        ys.add(tuple(names[i]*sign(value(lines[i], pt)) for i in target))
    assert ys
    scores = [(len(y)+sum(y))/2 for y in ys]
    return min(scores), max(scores), sum(min(v) == 1 for v in zip(*ys))


def show(label, ans):
    lo, hi, sure = ans
    print(f"{label}: {lo:g}..{hi:g}, always correct {sure}")


def setup(src, path):
    assert hashlib.sha256(Path(src).read_bytes()).hexdigest() == g.SHA
    m = module("frozen", src)
    data = m.read(path)
    (ta, za), (tb, zb) = data[m.TEST[0]], data[m.TEST[1]]
    tb = tb + m.TEST[2]
    bouts = m.bouts(ta, tb)
    assert len(bouts) == 50
    t, d = np.array([np.median(x, 0) for x in bouts]).T
    deep = np.array([np.nanmedian(abs(np.interp(x[:, 0], ta, za)
                                     - np.interp(x.sum(1), tb, zb))) for x in bouts])
    assert np.isfinite(deep).all()
    edges, excluded = g.pairs(bouts)
    assert len(edges) == 4 and excluded == 0
    names = [{None:0, "a":1, "b":-1}[m.maker(ta, tb, x)] for x in bouts]
    keep = np.flatnonzero(names)
    origin = (t[keep].min() + t[keep].max())/2
    blocks = np.r_[0, np.cumsum(np.diff(t[keep]) > 600)]
    train, test = keep[blocks < 15], keep[blocks >= 15]
    assert (len(train), len(test)) == (17, 28)
    # Integer-index grid versus previous floating-grid results.
    o = np.repeat(np.arange(-50, 51)/50, 21)
    p = np.tile(np.arange(-50, 51, 5)/1e6, 101)
    ref = np.sign(d - o[:,None] - p[:,None]*(t-origin)) * names
    fits = (ref[:, train] == 1).all(1)
    h = ((1+ref[fits][:, test])/2).sum(1)
    assert (fits.sum(), h.min(), h.max()) == (35, 25, 28)
    for v, s, expect in [(10, 100, (27, 41, 45)), (20, 200, (84, 18, 45))]:
        _, short, jumps, *_ = g.geometry(edges, t, d, deep, origin, o, p, v, s)
        good = ~short.any(1) & (jumps == 0)
        totals = ((1+ref[good][:, keep])/2).sum(1)
        assert (good.sum(), totals.min(), totals.max()) == expect
    print("Grid verified: early 35, joint 27 and 84 clocks, all ranges match")

    def line(ti, di):
        return Q(-1), (Q(float(origin))-Q(float(ti)))/1000000, Q(float(di))

    links = [(line(u, x), line(v, y), abs(Q(float(u))-Q(float(v))),
              g.forced(x, y, u-v, 10, 100) != 0) for _, _, u, x, v, y in edges]
    return [line(ti, di) for ti, di in zip(t, d)], names, deep, links, train, test, keep


def run(src, path):
    tests()
    lines, names, z, links, train, test, keep = setup(src, path)
    poly = box
    for i in train:
        poly = clip(poly, scale(lines[i], names[i]))
    cells = [poly]
    for i in test:
        cells = halves(cells, lines[i])
    ans = summarize(cells, lines, names, test, train)
    assert ans[0] <= 25 and ans[1] == 28 and ans[2] <= 22
    show("Early fit, later 28", ans)
    for speed, slack, known in [(10, 100, 41), (20, 200, 18)]:
        cells = [box]
        for l, depth in zip(lines, z):
            floor = max(0, Q(float(depth)) - slack//2)/Q(1500)
            cells = halves(cells, l, floor)
        omissions = []
        for drop in ([-1] + list(range(len(links))) if speed == 10 else [-1]):
            polygons = cells
            for k, (x, y, dt, _) in enumerate(links):
                if k != drop:
                    polygons = rate(polygons, x, y, (slack+speed*dt)/1500)
            ans = summarize(polygons, lines, names, keep)
            if drop == -1:
                assert ans[0] <= known and ans[1] == 45
                joint = ans
                show(f"Joint {speed} m/s + {slack} m, 45 names", ans)
            else:
                assert ans[0] <= joint[0] and ans[1] == 45 and ans[2] <= joint[2]
                omissions.append((links[drop][3], ans))
        if omissions:
            for force in (True, False):
                removed = [ans for is_forced, ans in omissions if is_forced == force]
                print("Omit forcing link" if force else "Omit one other link",
                      f"n={len(removed)}, (minimum, maximum, always correct) {sorted(removed)}")
            print("Every deletion reaches 80%:", all(a[0] >= 36 for _, a in omissions))


if __name__ == "__main__":
    run(*sys.argv[1:])
