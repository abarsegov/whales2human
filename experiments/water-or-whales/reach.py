"""Do whales that are nearer to each other swim more alike? Asked of the pairs of 2024 only, closed before a plan: too few whales (reach-2024.txt, reach-power.txt)

    python3 reach.py TABLE.csv.gz HEIGHTS.csv.gz [TABLE HEIGHTS ...]          these pairs
    python3 reach.py --power TABLE.csv.gz HEIGHTS.csv.gz                      what 48 runs of dates could find, from made-up whales at the places of these

Distance of a whale: from the height of its clicks, for whales 525 m deep (distance.py). Distance between two whales: from both and the angle between them."""
import csv
import gzip
import sys

import numpy as np

import beyond  # noqa: F401  finds ../pacific-boxes
import distance as D
import far
import together as T
import water

DEPTH, LINE, CUT = 525.0, 10.0, 0.06                                         # m; km between near and far pairs; how close the likeness of a made-up world has to be
SPEED = 0.55                                                                 # m/s, middle speed over ground of made-up whales
UNIT = np.degrees(1) * 60 / 1000


def load(files):
    """pairs: whale 1, whale 2, cos of the angle, drifts. Whales: run of dates, bearing (radians), distance (km), error of the drift (degrees a minute)"""
    tab, whale, P, day = D.tables(D.sound()), {}, [], []
    for table, heights in zip(files[::2], files[1::2]):
        H = {(r["recording"], int(r["whale"])): r["height"] for r in csv.DictReader(gzip.open(heights, "rt"))}
        for (rec, d), w in sorted((k, v) for k, v in T.read(table).items() if k[1].startswith("CQSH")):
            for i in range(len(w)):
                for j in range(i):
                    x = far.pairs({(rec, d): [w[i], w[j]]})[1]
                    if not len(x) or not all(H.get((rec, n)) for n in (i, j)):
                        continue
                    who = []
                    for n, b in ((j, x[0, 3]), (i, x[0, 4])):                 # far.pairs names the later whale of its list first
                        z, slope = far.drift(w[n])
                        if (rec, n) not in whale:
                            whale[rec, n] = len(whale), int(water.begin(rec) // 86400), np.radians(b), float(D.ranges(np.array([float(H[rec, n])]), tab, DEPTH)[0]), abs(slope / z) if z else np.nan
                        who.append(whale[rec, n][0])
                    P.append((*who, *x[0, :3]))
                    day.append(int(water.begin(rec) // 86400))
    W = np.array(sorted(whale.values()))
    u = np.unique(W[:, 1])
    W[:, 1] = np.r_[0, np.cumsum(np.diff(u) > 1)][np.searchsorted(u, W[:, 1])]
    return np.array(P), W


def apart(P, W):
    i, j = P[:, 0].astype(int), P[:, 1].astype(int)
    return np.sqrt(np.maximum(W[i, 3] ** 2 + W[j, 3] ** 2 - 2 * W[i, 3] * W[j, 3] * P[:, 2], 0))


def like(q):
    return q.sum() / max(abs(q).sum(), 1e-9)


def make(P, W, share, reach, rng, reps):
    """made-up drifts of all whales. The common part is the same for a run of dates, or falls with distance, exp(-km / reach)"""
    n, out = len(W), np.zeros((reps, len(W)))
    at = np.c_[W[:, 3] * np.sin(W[:, 2]), W[:, 3] * np.cos(W[:, 2])]
    for g in np.unique(W[:, 1]):
        k = np.flatnonzero(W[:, 1] == g)
        V = np.repeat(rng.normal(size=(reps, 1, 2)), len(k), 1) if not np.isfinite(reach) else \
            np.linalg.cholesky(np.exp(-np.hypot(*(at[k][:, None] - at[k]).transpose(2, 0, 1)) / reach) + 1e-6 * np.eye(len(k))) @ rng.normal(size=(reps, len(k), 2))
        v = SPEED / 1.18 * (np.sqrt(share) * V + np.sqrt(1 - share) * rng.normal(size=(reps, len(k), 2)))
        out[:, k] = (v[..., 0] * np.cos(W[k, 2]) - v[..., 1] * np.sin(W[k, 2])) * UNIT / W[k, 3] / W[k, 4]
    return np.clip(out + rng.normal(size=out.shape), -far.CUT, far.CUT)


def parts(P, X, near):
    """likeness of all, near and far pairs for every row of drifts"""
    q = P[:, 2] * X[:, P[:, 0].astype(int)] * X[:, P[:, 1].astype(int)]
    return np.array([q[:, k].sum(1) / np.maximum(abs(q[:, k]).sum(1), 1e-9) for k in (np.ones(len(P), bool), near, ~near)])


def judge(P, W, drift, seed=0, reps=1500):
    """chance of a difference as large if the common part does not fall with distance, in worlds as alike as this one; chance of the near likeness by whole runs turned round; 95% interval of the difference"""
    rng, near = np.random.default_rng(seed), apart(P, W) < LINE
    q = P[:, 2] * drift[0] * drift[1]
    al, ne, fa = like(q), like(q[near]), like(q[~near])
    worlds = np.concatenate([parts(P, make(P, W, s, np.inf, rng, reps), near) for s in (0, 0.15, 0.3, 0.45, 0.6, 0.8)], 1)
    k = abs(worlds[0] - al) < CUT
    p = (1 + (worlds[1] - worlds[2] >= ne - fa)[k].sum()) / (1 + k.sum())
    run = W[P[:, 0].astype(int), 1].astype(int)
    N, M = (np.array([np.bincount(run[m], y[m], run.max() + 1) for m in (near, ~near)]) for y in (q, abs(q)))
    turned = ((rng.choice([-1, 1], (4000, N.shape[1])) @ N[0]) >= N[0].sum() - 1e-9).mean()
    d = rng.integers(0, N.shape[1], (2000, N.shape[1]))
    with np.errstate(all="ignore"):
        z = N[0][d].sum(1) / M[0][d].sum(1) - N[1][d].sum(1) / M[1][d].sum(1)
    return (al, ne, fa), p, turned, np.nanpercentile(z, [2.5, 97.5]), k.sum(), near


def check(P, W):
    """made-up whales with a likeness of exp(-km / 2) have to be alike below 2 km and not beyond 10, and the angle of a pair has to be that of its bearings"""
    i, j = P[:, 0].astype(int), P[:, 1].astype(int)
    assert abs(np.cos(W[i, 2] - W[j, 2]) - P[:, 2]).mean() < 0.02
    X = make(P, W, 1.0, 2.0, np.random.default_rng(1), 4000)
    assert abs(parts(P, X, apart(P, W) < LINE)[2].mean()) < 0.02


def power(files, runs=48, tries=200):
    P, W = load(files)
    check(P, W)
    rng = np.random.default_rng(5)
    groups = np.unique(W[:, 1])
    for name, share, reach in (("no common way", 0, np.inf), ("common, any distance", 0.4, np.inf), ("falls, 15 km", 0.6, 15.0), ("falls, 7 km", 0.7, 7.0), ("falls, 4 km", 0.9, 4.0)):
        got = []
        for _ in range(tries):
            Pn, Wn, n = [], [], 0
            for g, pick in enumerate(rng.choice(groups, runs)):
                k = np.flatnonzero(W[:, 1] == pick)
                new = np.full(len(W), -1)
                new[k] = n + np.arange(len(k))
                m = np.isin(P[:, 0].astype(int), k)
                Pn.append(np.c_[new[P[m, 0].astype(int)], new[P[m, 1].astype(int)], P[m, 2:]])
                w = W[k].copy()
                w[:, 0], w[:, 1] = new[k], g
                Wn.append(w)
                n += len(k)
            Pn, Wn = np.concatenate(Pn), np.concatenate(Wn)
            X = make(Pn, Wn, share, reach, rng, 1)[0]
            (al, ne, fa), p, turned, q, _, _ = judge(Pn, Wn, (X[Pn[:, 0].astype(int)], X[Pn[:, 1].astype(int)]), int(rng.integers(1e9)), 250)
            got.append((al, ne, fa, p < .025, turned < .025, q[0] > 0))
        g = np.array(got)
        print(f"{name:22s} all {g[:, 0].mean():+.2f}, near {g[:, 1].mean():+.2f}, far {g[:, 2].mean():+.2f} | falls {g[:, 3].mean():4.0%}, near alike {g[:, 4].mean():4.0%}, both {(g[:, 3] * g[:, 4]).mean():4.0%} | interval above 0 {g[:, 5].mean():4.0%}, all three {(g[:, 3] * g[:, 4] * g[:, 5]).mean():4.0%}", flush=True)


def score(files):
    P, W = load(files)
    (al, ne, fa), p, turned, q, n, near = judge(P, W, P[:, 3:5].T, 0, 5000)
    print(f"{len(P)} pairs of {len(W)} whales on {len(np.unique(W[:, 1]))} runs of dates. Distance between them {np.percentile(apart(P, W), [25, 50, 75]).round(1)} km")
    print(f"likeness {al:+.2f}. Nearer than {LINE:.0f} km {ne:+.2f} ({near.sum()} pairs), farther {fa:+.2f} ({(~near).sum()} pairs)")
    print(f"difference {ne - fa:+.2f} ({q[0]:+.2f} to {q[1]:+.2f}). If the common way did not fall with distance, as large in {p:.1%} of {n} worlds as alike")
    print(f"near pairs, whole runs of dates turned round: as alike in {turned:.2%}")


if __name__ == "__main__":
    power(sys.argv[2:]) if sys.argv[1] == "--power" else score(sys.argv[1:])
