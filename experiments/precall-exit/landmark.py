"""FL237. Equal elapsed time and maximum disjoint sets across three clocks."""
from collections import defaultdict
from functools import cache
from itertools import combinations
from math import ceil, floor
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def matched(edges):
    # edge = (u, v, twice the two correctness differences)
    vertices = sorted({i for u, v, _ in edges for i in (u, v)})
    adj = defaultdict(list)
    mat = np.zeros((len(vertices), len(edges)))
    for col, (u, v, d) in enumerate(edges):
        x, y = vertices.index(u), vertices.index(v)
        mat[x, col] = mat[y, col] = 1
        adj[x].append((y, d))
        adj[y].append((x, d))

    @cache
    def search(mask):
        if not mask:
            return 0, np.zeros(2, int), np.zeros(2, int)
        x = mask.bit_length()-1
        sub = mask ^ (1 << x)
        size, lo, hi = search(sub)
        for y, d in adj[x]:
            if not (sub >> y) & 1:
                continue
            k, a, b = search(sub ^ (1 << y))
            if k+1 > size:
                size, lo, hi = k+1, a+d, b+d
            elif k+1 == size:
                lo, hi = np.minimum(lo, a+d), np.maximum(hi, b+d)
        return size, lo, hi

    size, lo, hi = search((1 << len(vertices))-1)
    search.cache_clear()
    constraints = [LinearConstraint(mat, 0, 1)]

    def solve(cost):
        ans = milp(cost, integrality=1, bounds=Bounds(0, 1),
                   constraints=constraints, options={"mip_rel_gap": 0.})
        assert ans.success and np.max(np.abs(ans.x-ans.x.round())) < 1e-6
        assert np.all(mat@ans.x.round() <= 1)
        return round(ans.fun)

    assert -solve(-np.ones(len(edges))) == size
    constraints.append(LinearConstraint(np.ones(len(edges)), size, size))
    for row, lower, upper in zip(np.array([d for _, _, d in edges]).T, lo, hi):
        assert solve(row) == lower and -solve(-row) == upper
    return size, np.stack([lo, hi])/(2*size)


def departure(series):
    d = series[1:]-series[0]
    assert np.isfinite(d).all() and 10 <= len(d) <= 300
    for s in (-1, 1):
        hit = np.convolve((d*s >= 2).astype(int), np.ones(10, int), "valid")
        if s == -1:
            first = 301
        if np.any(hit == 10):
            first = min(first, 1+int(np.argmax(hit)))
    checked = score.wait(np.r_[series, np.full(300-len(d), series[0])])
    assert first == checked
    return first


def collect(args):
    rows = []
    for tr, r, n, a, t, rate, _ in score.archive(args[0], args[1:]):
        if not rows:
            raw = {i: v for i, v in enumerate(sys.modules["still_parent"].table(Path(args[0])), 2)}
        duration = float(raw[int(r[2])]["Duration"])
        assert a+duration == t
        i, j = floor(10*t), ceil(10*a)-1
        e, v, _ = score.pre(tr.z[j-300:j+1])
        assert tr.covered((j-300)/10, j/10)
        rows.append((tr.tag, n, np.array([e, v, v*rate]), a, i,
                     duration, tr.z[i:i+301].copy()))
    assert len(rows) == 38
    delay = 1 + ceil(max(r[5] for r in rows))
    print("delay seconds", delay)
    if delay > 10:
        raise SystemExit("insufficient common follow-up")
    length = 10*(30-delay)
    capped = 0
    for tag, n, values, a, i, _, z in rows:
        k = floor(10*(a+delay))
        end = min(k+length, floor(10*(a+30)))
        assert i < k < end <= i+300 and end-k >= length-1
        capped += int(end-k != length)
        times = [departure(z), departure(z[:length+1]), departure(z[k-i:end-i+1])]
        yield tag, n, values, times
    print("short by one sample", capped)


def panel(name, cases, col):
    edges = defaultdict(list)
    order = {}
    for u, v in combinations(range(len(cases)), 2):
        tag, n, x, waits = cases[u]
        other, m, y, other_waits = cases[v]
        if (tag, n) != (other, m) or waits[col] == other_waits[col]:
            continue
        sign = 1 if waits[col] < other_waits[col] else -1
        order[u, v] = sign
        right = 1+np.sign((x-y)*sign).astype(int)
        edges[tag].append((u, v, np.diff(right)))
    dates = defaultdict(list)
    total = 0
    for tag, group in sorted(edges.items()):
        size, bounds = matched(group)
        total += size
        gains = np.mean([d for _, _, d in group], axis=0)/2
        dates[tag[:-1]].append(np.vstack([gains, bounds]))
    daily = np.array([np.mean(v, axis=0) for v in dates.values()])
    base, low, high = np.mean(daily, axis=0)
    omitted = np.array([np.delete(daily[:, 0, :], k, axis=0).mean(axis=0)
                        for k in range(len(daily))])
    print(name, "crossed ranked dates disjoint", sum(v[col] < 301 for *_, v in cases),
          len(order), len(dates), total)
    for j, label in enumerate(["V-E", "VR-V"]):
        print(name, label, "full omit_min omit_max disjoint_min disjoint_max",
              score.fmt([base[j], omitted[:, j].min(), omitted[:, j].max(), low[j], high[j]]))
    if col == 0:
        assert total == 12 and len(order) == 70
        assert np.max(abs(base-[.250980, -.007843])) < 1e-6
    return order


def main(args):
    cases = list(collect(args))
    original, short, fixed = [panel(name, cases, k)
                              for k, name in enumerate(["end", "short", "fixed"])]
    for name, a, b in [("end-short", original, short), ("short-fixed", short, fixed),
                       ("end-fixed", original, fixed)]:
        both = a.keys() & b.keys()
        print(name, "shared new dropped reversed", len(both), len(b)-len(both),
              len(a)-len(both), sum(a[k] != b[k] for k in both))


if __name__ == "__main__":
    main(sys.argv[1:])
