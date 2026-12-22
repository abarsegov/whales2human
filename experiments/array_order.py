"""Reproduce 456dc72c. python -I array_order.py PR1090_EXPERIMENTS S19A_CSV"""
import hashlib
import math
from pathlib import Path
import sys

import numpy as np


FILES = {
    "far_groups.py": "0d03fc39eac51a765f0d8fbc7b2c80d10a700771d897c7e487402ae39f7e3b6d",
    "far_groups_check.py": "88cdfcaf457c618e00b9cf0ba5b3bd565ec5b2dfc931c3184af56c7911a9d124",
    "far-groups-codas.csv": "826b24fde0244b9e4bc4c07f80227a5f502defa029cb77f2ea3e5c84cc825d60",
    "far-groups-ship.csv": "627dfbb7cc9331e2b87bbe829695e22eb243692e3d337b3a516f1442ec523fb7",
}


def inputs(source, tag):
    for name, digest in FILES.items():
        if hashlib.sha256((source / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    sys.path.insert(0, str(source.resolve()))
    import far_groups as f
    import far_groups_check as q

    if hashlib.sha256(tag.read_bytes()).hexdigest() != f.TAGS[1]:
        raise ValueError("S19A")
    ref = q.join(q.tag_pairs(tag))
    assert ref[2:] == (537, 3104, 14) and round(ref[1], 6) == 0.072317
    print("tag (J, log SE, counts, days)", ref)
    station = f.Array(np.loadtxt(source / "far-groups-ship.csv", delimiter=",", skiprows=1).T)
    calls = f.read_calls(source / "far-groups-codas.csv", station)
    return f, calls, station, ref[:2]


def pairs(f, c):
    # Reconstruct the parent selection retaining identities. Work in exact table ticks.
    t = np.rint(c.t * 10000).astype("int64")
    assert len(t) == 895 and c.steady.sum() == 628 and np.all(np.diff(t) >= 0)
    group = np.full(len(t), "-", "U1")
    leg = np.full(len(t), "-", "U2")
    for g in f.GROUPS:
        for k in f.LEGS:
            keep = f.members(c, g, k)
            assert (group[keep] == "-").all()
            group[keep], leg[keep] = g, k
    assert [(group == g).sum() for g in "ACD"] == [350, 84, 73]
    i, j = np.triu_indices(len(t), 1)
    use = c.steady[i] & c.steady[j] & (t[j] - t[i] <= 600000)
    use &= np.abs(f.wrap(c.heading[i] - c.heading[j])) < 10
    i, j = i[use], j[use]
    lag, angle, block = f.far_pairs(c)
    assert np.allclose(lag, (t[j] - t[i]) / 10000, atol=1e-9, rtol=0)
    assert np.array_equal(block, t[i] // 1200000)
    assert np.array_equal(angle, np.abs(c.angle[i] - c.angle[j]))
    far = (angle >= 15) & (angle < 180)
    i, j, block = i[far], j[far], block[far]
    gap = (t[j] - t[i]) / 10000
    near = (gap >= 0.15) & (gap < 1)
    local = (gap >= 3) & (gap < 10)
    assert (near.sum(), local.sum(), len(set(block))) == (61, 529, 29)
    assert round(f.ratio(gap, block)[1], 6) == 0.117646
    known = (group[i] != "-") & (group[j] != "-")
    use = known & (group[i] != group[j]) & (leg[i] == leg[j])
    for label, m in [
        ("no group for >=1", ~known), ("one group", known & (group[i] == group[j])),
        ("distinct legs", known & (group[i] != group[j]) & (leg[i] != leg[j])),
        ("retained", use),
    ]:
        print(label, "near/local/all", near[m].sum(), local[m].sum(), m.sum())
    order = np.char.add(group[i], group[j])
    return c.t[i[use]] / 60, gap[use], near[use], local[use], block[use], leg[i[use]], order[use]


def fit_checks(f, c, station, pairs, setting):
    first, gap, near, local, block, leg, order = pairs
    he, swim, expected = setting
    draws = f.positions(c, station, he, swim)
    assert draws.shape == (12798, 12)
    print("fit", he, swim, "draws", draws.shape[0])
    fixed = f.travel(draws, station, 50, seen_from=50)[2]
    assert round(float(np.quantile(fixed["D", "C"], .025)), 1) == expected
    assert round(float(np.quantile(fixed["D", "A"], .025)), 1) == .9

    def delays(minute):
        _, between, lags = f.travel(draws, station, minute)
        for (a, b), dist in between.items():
            assert np.all(np.abs(lags[a, b] + lags[b, a] - 2 * dist / f.SOUND) < 1e-9)
            assert np.min(lags[a, b]) >= -1e-10 and np.min(lags[b, a]) >= -1e-10
        return {"".join(k): v for k, v in lags.items()}

    margins = np.stack([delays(first[i])[order[i]] - gap[i] for i in np.where(near)[0]])
    labels = np.char.add(leg[near], np.char.add("/", order[near]))
    halves = [slice(None), slice(None, 6399), slice(6399, None)]
    for part, inds in enumerate(halves):
        m = margins[:, inds]
        worst = m.min(axis=0)
        lower = np.quantile(m, .025, axis=1)
        print("joint", part, "q025 median q975", np.round(np.quantile(worst, [.025, .5, .975]), 5),
              "fraction <=0", round(float((worst <= 0).mean()), 5),
              "individual overlaps", list(map(str, labels[lower <= 0])),
              "least individual q025", round(float(lower.min()), 5))
    for label in sorted(set(labels)):
        m = margins[labels == label]
        print("order", label, len(m), "least q025 %+.4f max tail %.5f" %
              (np.quantile(m, .025, axis=1).min(), np.mean(m <= 0, axis=1).max()))
    lower_grid = [{} for _ in halves]
    for k, (lo, hi, _) in f.LEGS.items():
        grid = np.linspace(lo, hi, 1 + math.ceil((hi - lo) * 2))
        minima = {}
        for u in grid:
            for direction, d in delays(u).items():
                minima[direction] = np.minimum(minima.get(direction, np.inf), d)
        for direction, vec in minima.items():
            for out, inds in zip(lower_grid, halves):
                out[k, direction] = np.quantile(vec[inds], .025)
    return lower_grid


def describe(f, pairs, ref, label, use, cluster_leg=False):
    first, gap, near, local, block, leg, order = pairs
    units = leg if cluster_leg else block
    n, d = near[use].sum(), local[use].sum()
    groups = np.unique(units[use])
    count = len(set(leg[use & near]))
    print(label, "near/local", n, d, "legs", count, "clusters", len(groups), end=" ")
    if any(not (use & (units != u) & w).any() for u in groups for w in (near, local)) or not len(groups):
        print("undefined")
        return
    r = f.ratio(gap[use], units[use])
    for name, (value, se) in [("raw", r), ("corrected", f.corrected(*r))]:
        lo, hi = f.interval(value, se)
        ratio = ref[0] / value
        a, b = f.interval(ratio, math.hypot(ref[1], se))
        print("%s %.5f [%.5f,%.5f] tag/x %.5f [%.5f,%.5f]" %
              (name, value, lo, hi, ratio, a, b), end=" ")
    print("pattern", bool(n >= 10 and count >= 3 and lo <= 1 <= hi and a > 1))


def run(source, tag):
    print("Python", sys.version.split()[0], "numpy", np.__version__)
    f, c, station, ref = inputs(source, tag)
    # Reference positions at minute 50. A and C collinear with the receiver.
    test = np.array([[20000., 0, 10000, 0, 0, 20000] + [0.] * 6])
    d = f.travel(test, station, 50)[2]
    assert d["A", "C"][0] == 0 and abs(d["C", "A"][0] - 20 / f.SOUND) < 1e-8
    p = pairs(f, c)
    first, gap, near, local, block, leg, order = p
    describe(f, p, ref, "located", np.ones(len(gap), bool))
    grids = [fit_checks(f, c, station, p, cfg) for cfg in ((3., .7, 13.7), (5., 1.2, 8.6))]
    keys = list(zip(leg, order))
    grid = {key: min(g[0][key] for g in grids) for key in grids[0][0]}
    for k, direction in sorted(set(keys)):
        hit = (leg == k) & (order == direction)
        print("grid", k, direction, near[hit].sum(), local[hit].sum(),
              "seconds", " ".join("%.4f" % g[0][k, direction] for g in grids))
    keep = np.array([grid[key] > 1 for key in keys])
    describe(f, p, ref, "primary", keep)
    describe(f, p, ref, "by-leg", keep, True)
    reverse = np.array([grid[k, ab[::-1]] > 1 for k, ab in keys])
    describe(f, p, ref, "both", keep & reverse)
    for k in f.LEGS:
        describe(f, p, ref, "minus-" + k, keep & (leg != k))
    for part in (1, 2):
        use = np.array([min(g[part][key] for g in grids) > 1 for key in keys])
        describe(f, p, ref, "chain-" + str(part), use)
    for radius in (0, 250, 500):
        limit = 1 + .05 + 4 * radius / 1538
        use = np.array([grid[key] > limit for key in keys])
        describe(f, p, ref, "guard-%dm" % radius, use)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
