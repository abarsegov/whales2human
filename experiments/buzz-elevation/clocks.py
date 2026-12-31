"""FL266. All relative time origins, allowing exactly one per instrument."""
from itertools import combinations, product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aim import inputs, DEG, MIN, fmt
from clock_pairs import graded

LIMIT = 15_000


def cuts(x, y):
    # Offset of x minus offset of y. Work on the original integer ms clock.
    points = {-LIMIT, LIMIT, 0}
    assert all(np.all(np.diff(t.end) == MIN) for t in (x, y))
    phase = int(y.end[0]-x.end[0])
    # Group masks (all tags), 15 s issue cutoff and 75 s expiry.
    for s in (-LIMIT, 0, LIMIT):
        v = (phase+s+MIN//2) % MIN-MIN//2
        if -LIMIT <= v <= LIMIT:
            points.add(v)
    # Only simultaneous agreement of both endpoints excludes a shared mark.
    for a, b, _ in x.buzz:
        for c, d, _ in y.buzz:
            l = max(-LIMIT, int(max(c-a, d-b))-1000)
            r = min(LIMIT, int(min(c-a, d-b))+1000)
            if l <= r:
                points.update([l, r])
    pts = sorted(points)
    return [(p, p) for p in pts]+list(zip(pts, pts[1:]))


def offsets(tr, group):
    nodes = group.split()
    if len(nodes) == 2:
        for l, r in cuts(*(tr[k] for k in nodes)):
            yield ((l+r)/2, 0.)
        return
    assert len(nodes) == 3
    cells = [cuts(tr[i], tr[j]) for i, j in zip(nodes, nodes[1:]+nodes[:1])]
    for box in product(*cells):
        lo, hi = sum(a for a, _ in box), sum(b for _, b in box)
        feasible = lo < 0 < hi or lo == hi == 0
        # When the sum is strict, both margins are >=1 ms.
        # Shrinking every open interval by .25 ms still admits sum zero.
        left = [4*a+int(a < b) for a, b in box]
        right = [4*b-int(a < b) for a, b in box]
        assert feasible == (sum(left) <= 0 <= sum(right))
        if not feasible:
            continue
        for i in range(3):
            left[i] += min(-sum(left), right[i]-left[i])
        assert sum(left) == 0
        z = (0., -left[0]/4, left[2]/4)
        for (a, b), i in zip(box, range(3)):
            d = z[i]-z[(i+1)%3]
            assert a < d < b or a == d == b
        yield z


def panel(f, tracks, group, shift=0):
    samples = {}
    for c, status, _, y in f.collect(tracks, (group,), shift=shift):
        if status != "graded" or not np.isfinite(y):
            continue
        A, B = tracks[c.a], tracks[c.b]
        i = int(np.searchsorted(B.end, c.t))
        j = int(np.searchsorted(A.end+shift, c.t-15000, side="right"))-1
        assert B.end[i] == c.t and y == B.p[i+1]
        key = c.a, c.b, i
        assert key not in samples
        samples[key] = (c.recent, int(np.sign(B.z[i]-A.z[j])), j,
                        tuple(sorted(map(int, c.events))))
    return samples


def effects(tr, data):
    out = {}
    for k, (recent, d, _, _) in data.items():
        _, b, i = k
        r = float((tr[b].p[i+1]-tr[b].p[i])/DEG)
        if recent and d:
            out[k] = (abs(r)-abs(r-5*d), r*d)
        else:
            out[k] = (0., None)
    return out


def gains(tr, data):
    return {k:v[0] for k, v in effects(tr, data).items()}


def decompose(f, tr):
    values, delta = [], []
    counts = np.zeros(7, int)
    graded_counts = np.zeros(3, int)
    for group in f.MAIN:
        views = [panel(f, tr, group, s) for s in (0, -LIMIT, LIMIT)]
        baseline, _, plus = views
        scores = [gains(tr, p) for p in views]
        graded_counts += list(map(len, scores))
        x, _, y = scores
        values.append([sum(p.values())/len(p) for p in scores])
        same, gone, new = x.keys() & y.keys(), x.keys()-y.keys(), y.keys()-x.keys()
        both = [k for k in same if baseline[k][0] and plus[k][0]]
        counts += [len(same), len(gone), len(new), len(both),
                   sum(baseline[k][0] != plus[k][0] for k in same),
                   sum(baseline[k][1] != plus[k][1] for k in both),
                   sum(baseline[k][3] != plus[k][3] for k in both)]
        delta.append([sum(y[k]-x[k] for k in same)/len(y),
                      sum(x[k] for k in same)*(1/len(y)-1/len(x)),
                      -sum(x[k] for k in gone)/len(x), sum(y[k] for k in new)/len(y)])
    mean = np.mean(values, axis=0)
    diff = np.mean(delta, axis=0)
    assert np.allclose(mean, [-.30328782, -.17007739, .10300791], rtol=0, atol=6e-9)
    assert abs(mean[2]-mean[0]-sum(diff)) < 1e-10
    print("directional 0 - + n and gains", *graded_counts, fmt(*mean))
    print("B shared lost new both-recent class-switch direction-switch tuple-switch", *counts)
    print("common change, common reweight, lost, new", fmt(*diff))
    print("by group + minus nominal", fmt(*(a[2]-a[0] for a in values)))


def all_views(f, tr):
    result = []
    for group in f.MAIN:
        cases = {}
        points = list(offsets(tr, group))
        assert 0 < len(points) <= 12000
        keys = group.split()
        for shifts in points:
            alt = {k:tr[k].shifted(s) for k, s in zip(keys, shifts)}
            assert max(shifts)-min(shifts) <= LIMIT
            data = panel(f, alt, group)
            assert data and data == graded(alt, group)
            signature = tuple(sorted(data.items()))
            if signature not in cases:
                z = [r for _, r in effects(tr, data).values() if r is not None]
                cases[signature] = (shifts, len(data), np.array(z, float))
        print(group[:3], "cells panels min/max n", len(points), len(cases),
              min(v[1] for v in cases.values()), max(v[1] for v in cases.values()))
        result.append(list(cases.values()))
    return result


def envelope(all_panels):
    pts = {0., 5., 20.}
    for group in all_panels:
        for _, _, z in group:
            pts.update(v for v in z if 0 < v < 20)
    knots = np.array(sorted(pts))

    def bounds(g, x):
        vals = np.array([(abs(z).sum()-abs(z[:, None]-x).sum(axis=0))/n
                         for _, n, z in g])
        return vals.min(0), vals.max(0), vals.argmax(0)

    lo, hi, chosen = np.array([bounds(g, knots) for g in all_panels]).transpose(1, 0, 2)
    fixed = np.flatnonzero(knots == 5)[0]
    best = np.argmax(hi.mean(0))
    grid = np.linspace(0, 20, 2001)
    trial = np.mean([bounds(g, grid)[1] for g in all_panels], axis=0).max()
    assert -1e-9 <= hi[:, best].mean()-trial <= .005000001
    print("five min max", fmt(lo[:, fixed].mean(), hi[:, fixed].mean()))
    print("common step knots best-step upper grid", len(knots),
          fmt(knots[best], hi[:, best].mean(), trial))
    for label, k in (("at five", fixed), ("best step", best)):
        v = hi[:, k]
        drops = (sum(v)-v)/5
        print(label, "positive groups, omissions min/max", (v > 0).sum(),
              fmt(min(drops), max(drops)))
        print(label, "group gains", fmt(*v))
        for i, g in enumerate(all_panels):
            offsets, n, z = g[int(chosen[i, k])]
            assert abs(sum(abs(r)-abs(r-knots[k]) for r in z)/n-v[i]) < 1e-10
            if v.mean() >= .25:
                print("example group", i, "relative ms", *offsets)
    print("any rescue of .25", hi[:, best].mean() >= .25)


if __name__ == "__main__":
    assert __debug__
    f, tr = inputs(Path(sys.argv[1]))
    decompose(f, tr)
    envelope(all_views(f, tr))
