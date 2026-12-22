"""Range refits for #1349, using only the pinned #1338 extraction."""
import hashlib
import importlib.util
import math
from pathlib import Path
from statistics import median
import sys

import numpy as np

SHA = '1ff333b88ec549818d28f7851844977b204e38efd28d469a57858a02b2a2760c'


def extract(source, path):
    assert hashlib.sha256(Path(source).read_bytes()).hexdigest() == SHA
    spec = importlib.util.spec_from_file_location('cue', source)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    clicks = m.read(path)
    (ta, za), (tb, zb) = clicks[m.TEST[0]], clicks[m.TEST[1]]
    tb = tb + m.TEST[2]
    runs = m.bouts(ta, tb)
    xs = []
    for r in runs:
        who = m.maker(ta, tb, r)
        if who:
            t, d = np.median(r, 0)
            depth = np.nanmedian(abs(np.interp(r[:,0], ta, za) - np.interp(r.sum(1), tb, zb)))
            xs.append((t, d, depth, 1 if who == 'a' else -1))
    t, d, z, y = np.array(xs).T
    assert np.isfinite(z).all() and len(runs) == 50 and len(t) == 45 and min(np.diff(t)) >= 0
    b = np.r_[0, np.cumsum(np.diff(t) > 600)]
    assert len(set(b)) == 30
    return t, d, z, y, b


def select(data, use, origin, grid):
    """For each slope intersect all lower and upper limits on its intercept."""
    t, d, z, y, _ = (f[use] for f in data)
    offsets, slopes = grid
    floor = np.maximum(0, z/1500-.02)
    boundary = d - (t-origin)*slopes[:,None] - y*floor
    left = np.max(boundary[:, y < 0], axis=1, initial=-np.inf)
    right = np.min(boundary[:, y > 0], axis=1, initial=np.inf)
    lower = np.searchsorted(offsets, left-1e-12)
    upper = np.searchsorted(offsets, right+1e-12, side="right")
    counts = np.maximum(0, upper-lower)
    slope = np.repeat(slopes, counts)
    idx = np.arange(sum(counts)) + np.repeat(lower-np.cumsum(counts)+counts, counts)
    offset = offsets[idx]
    # Test the original inequality at and around every numerical boundary.
    ok = np.ones(len(offset), dtype=bool)
    for a, delay, sign, f in zip(t, d, y, floor):
        ok &= sign*(delay - offset - slope*(a-origin)) > f
    assert ok.any()
    return offset[ok], slope[ok]


def span(data, use, origin, fit):
    t, d, z, _, b = (x[use] for x in data)
    o, p = fit
    lo = np.full(len(o), np.inf)
    hi = np.full(len(o), -np.inf)
    for k in np.unique(b):
        g = b == k
        travel = d[g,None] - o - (t[g,None]-origin)*p
        dist = np.sqrt(np.maximum(0, (1500*travel)**2 - z[g,None]**2))
        med = np.median(dist, axis=0) if len(dist) > 1 else dist[0]
        np.minimum(lo, med, out=lo)
        np.maximum(hi, med, out=hi)
    j = (hi-lo).argmin()
    return float((hi-lo)[j]), (float(o[j]), float(p[j]))


def verify(data, use, origin, result):
    expected, (offset, slope) = result
    groups = {}
    for (a, delay, depth, sign, block), keep in zip(zip(*data), use):
        if keep:
            travel = float(sign)*(float(delay)-offset-slope*(float(a)-origin))
            assert travel > max(0., float(depth)/1500-.02)
            groups.setdefault(int(block), []).append(math.sqrt(max(
                0., (1500*travel)**2-float(depth)**2)))
    values = [median(group) for group in groups.values()]
    assert abs(max(values)-min(values)-expected) < 1e-6


def window_masks(t):
    # As s increases, membership in [s,s+3600) changes immediately after
    # t_i-3600 or t_i. Include both endpoints and each intervening open cell.
    endpoints = np.unique(np.r_[t, t-3600])
    probes = np.r_[endpoints, (endpoints[1:]+endpoints[:-1])/2]
    def sets(starts):
        return sorted({tuple(np.flatnonzero((t >= s) & (t < s+3600))) for s in starts} - {()})
    def masks(starts):
        return [~np.isin(np.arange(len(t)), gone) for gone in sets(starts)]
    return masks(t), masks(probes)


def run(data, fine):
    t, _, _, _, b = data
    grid = ((np.arange(-1000, 1001)/1000, np.arange(-500,501)/1e7) if fine else
            (np.arange(-1,1.0001,.01), np.arange(-50,50.1,1)*1e-6))
    tag = "1 ms / 0.1 ppm" if fine else "10 ms / 1 ppm"
    keep = np.ones(len(t), dtype=bool)
    origin = float((min(t)+max(t))/2)
    all_fit = select(data, keep, origin, grid)
    original = span(data, keep, origin, all_fit)
    verify(data, keep, origin, original)
    print(tag, f"full clocks {len(all_fit[0])}, span {original[0]:.3f} m")
    if not fine:
        assert (len(all_fit[0]), round(original[0])) == (99, 2038)
    checked = {}

    def one(use):
        key = use.tobytes()
        if key in checked:
            return checked[key]
        prior = span(data, use, origin, all_fit)
        new_fit = select(data, use, origin, grid)
        out = span(data, use, origin, new_fit)
        verify(data, use, origin, out)
        assert len(new_fit[0]) >= len(all_fit[0]) and out[0] <= prior[0]+1e-6
        center = float((min(t[use]) + max(t[use]))/2)
        if center == origin:
            centered = out
        else:
            centered = span(data, use, center, select(data, use, center, grid))
            verify(data, use, center, centered)
        checked[key] = (prior[0], out[0], centered[0], len(new_fit[0]))
        return checked[key]

    block_masks = [b != i for i in set(b)]
    if not fine:
        assert round(min(span(data, u, origin, all_fit)[0] for u in block_masks)) == 1463
    left, all_windows = window_masks(t)
    for key, masks in [("block",block_masks), ("hour at a median",left), ("all hour sets",all_windows)]:
        old, refit, centered, size = np.array([one(use) for use in masks]).T
        print(f"{key} n={len(masks)}: post-fit {old.min():.3f}, refit {refit.min():.3f},",
              f"recentered refit {centered.min():.3f} m")
        print(f"  more clocks {sum(size>len(all_fit[0]))}, lower by >1 m {sum(old-refit>1)},",
              f"below 1400 {sum(refit<1400)}, below 1000 {sum(refit<1000)},",
              f"largest reduction {max(old-refit):.3f} m")
    print("Scalar checks passed on all refit minimizers")


if __name__ == "__main__":
    panel = extract(*sys.argv[1:])
    run(panel, False)
    run(panel, True)
