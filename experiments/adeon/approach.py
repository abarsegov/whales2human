"""Does a hunting whale swim towards a neighbour that has just stopped its usual clicks to go for prey? approach-plan.md

    python3 approach.py table out.csv tracks.pkl [tracks.pkl ...]           one row per moment, from the tracks of scan.py. --plant 0.1 adds a pull in m/s
    python3 approach.py score table.csv [table.csv ...]                     the planned score
    python3 approach.py side table.csv [table.csv ...]                      reported without a vote

A pause is a gap of 4 to 60 s in a steady train of usual clicks. For every pause of A, and for ordinary moments of the same pair, we take the sideways speed of B
in the minute before and from 15 to 105 s after. A pull of g m/s towards A adds g * c to it, where c is the sideways part of the direction from B to A.
The model: speed after = rho * speed before + (g0 + g * pause) * c, with a g0 of its own for every pair in every recording. Only g counts. g0 takes up everything
that also happens to these two whales at ordinary moments, such as a common course or one whale that follows the other anyway."""
import argparse
import csv

import numpy as np

import heading
from neighbours import copy_share, loud_seconds, pauses, separation, sperm, tracks

BEFORE, LAG, AFTER = 60.0, 15.0, 90.0          # s. The bearings of a track are smoothed over 15 clicks, hence the lag
EVERY, CLEAR = 15.0, 40.0                      # ordinary moments: one in 15 s, at least 40 s from any pause of A
WANDER = 0.45                                  # m/s, added to the error of a speed in every weight
FIELDS = "day recording a b second pause distance c before after error gap depth_a depth_b".split()


def line(t, a, lo, hi):
    """Bearing rate (rad/s) and its error"""
    m = (t >= lo) & (t < hi)
    if m.sum() < 12 or np.ptp(t[m]) < 0.6 * (hi - lo):
        return np.nan, np.nan
    s, y = t[m] - t[m].mean(), a[m]
    g = np.ones(len(s), bool)
    for _ in range(3):
        p = np.polyfit(s[g], y[g], 1)
        e = y - np.polyval(p, s)
        sd = 1.48 * np.median(abs(e[g])) + 1e-6
        g = abs(e) < 3 * sd
        if g.sum() < 8:
            return np.nan, np.nan
    return p[0], sd / np.sqrt(((s[g] - s[g].mean()) ** 2).sum())


def place(x, t0):
    """Horizontal range, bearing and depth in the minute before"""
    m = (x["t"] > t0 - BEFORE) & (x["t"] <= t0 + 5)
    if m.sum() < 8:
        return None
    h = np.median(x["h"][m])
    return (h, np.median(x["a"][m]), np.median(x["dep"][m])) if 250 < h < 3500 else None


def towards(A, B):
    """Distance, and the sideways part of the direction from B to A"""
    d = A[0] * np.array([np.cos(A[1]), np.sin(A[1])]) - B[0] * np.array([np.cos(B[1]), np.sin(B[1])])
    return np.hypot(*d), (-np.sin(B[1]) * d[0] + np.cos(B[1]) * d[1]) / np.hypot(*d)


def recordings(path):
    d = tracks(path)
    station, floor = d["station"].split("/")[0], d["depth"]
    for name, (w, _, noise) in sorted(d["files"].items()):
        w, loud = [x for x in w if sperm(x)], loud_seconds(noise)
        for x in w:
            x["h"], x["a"], x["p"] = np.sqrt(np.maximum(x["r"] ** 2 - (floor - x["dep"]) ** 2, 0)), np.unwrap(np.radians(x["az"])), pauses(x, loud)
        two = [(i, j) for i in range(len(w)) for j in range(len(w)) if i != j and separation(w[i], w[j]) >= 5
               and max(copy_share(w[i]["t"], w[j]["t"]), copy_share(w[j]["t"], w[i]["t"])) < 0.25]
        if two:
            yield name.replace(".flac", ""), station + name.split(".")[-2][:8], w, two, len(noise) - 1


def pull(w, two, g):
    """Every pause of A moves B towards A at g m/s for 105 s"""
    add = [np.zeros(len(x["t"])) for x in w]
    for i, j in two:
        for t0 in w[i]["p"]:
            A, B = place(w[i], t0), place(w[j], t0)
            if A and B:
                add[j] += g * towards(A, B)[1] / B[0] * np.clip(w[j]["t"] - t0, 0, LAG + AFTER)
    return [dict(x, a=x["a"] + z) for x, z in zip(w, add)]


def table(out, paths, g):
    with open(out, "w", newline="") as f:
        f.write(",".join(FIELDS) + "\n")
        for path in paths:
            for name, day, w, two, seconds in recordings(path):
                if g:
                    w = pull(w, two, g)
                for i, j in two:
                    a, b = w[i], w[j]
                    grid = np.arange(BEFORE, seconds, EVERY)
                    if len(a["p"]):
                        grid = grid[abs(grid[:, None] - a["p"]).min(1) > CLEAR]
                    for t0, z in [(t, 1) for t in a["p"]] + [(t, 0) for t in grid]:
                        if t0 < BEFORE or t0 + LAG + AFTER > seconds:
                            continue
                        A, B = place(a, t0), place(b, t0)
                        if not (A and B):
                            continue
                        (s0, e0), (s1, e1) = line(b["t"], b["a"], t0 - BEFORE, t0), line(b["t"], b["a"], t0 + LAG, t0 + LAG + AFTER)
                        if not np.isfinite(s0 + s1) or max(abs(s0), abs(s1)) * B[0] > 3.5:
                            continue
                        D, c = towards(A, B)
                        k = np.searchsorted(a["t"], t0 + 1e-6)
                        gap = a["t"][k] - t0 if z and k < len(a["t"]) else 0
                        f.write(f"{day},{name},{i},{j},{t0:.1f},{z},{D:.0f},{c:.4f},{s0 * B[0]:.4f},{s1 * B[0]:.4f},{e1 * B[0]:.4f},{gap:.1f},{A[2]:.0f},{B[2]:.0f}\n")


def read(paths):
    r = [x for p in paths for x in csv.DictReader(open(p))]
    return {k: np.array([x[k] if k in ("day", "recording") else float(x[k]) for x in r]) for k in FIELDS}


def pair(d):
    ab = np.char.add(np.char.add(d["a"].astype(int).astype(str), "-"), d["b"].astype(int).astype(str))
    return np.unique(np.char.add(np.char.add(d["recording"], " "), ab), return_inverse=True)[1]


def sums(d, z, keep, key):
    """Normal equations of every station-day for rho and g, after the part that is proportional to c is taken out of every pair"""
    w = 1 / np.sqrt(d["error"][keep] ** 2 + WANDER ** 2)
    c, k = d["c"][keep] * w, np.unique(key[keep], return_inverse=True)[1]
    cc = np.bincount(k, c * c)
    out = [v - c * (np.bincount(k, c * v) / cc)[k] for v in (d["before"][keep] * w, c * z[keep], d["after"][keep] * w)]
    X, y = np.stack(out[:2], 1), out[2]
    u, i = np.unique(d["day"][keep], return_inverse=True)
    A, B = np.zeros((len(u), 2, 2)), np.zeros((len(u), 2))
    np.add.at(A, i, X[:, :, None] * X[:, None, :])
    np.add.at(B, i, X * y[:, None])
    return A, B


def solve(A, B):
    return np.linalg.solve(A + 1e-9 * np.eye(2), B[..., None])[..., 0]


def fit(d, keep=None, reps=4000, seed=0):
    keep, key = np.ones(len(d["c"]), bool) if keep is None else keep, pair(d)
    both = (np.bincount(key, keep * (d["pause"] == 1)) > 0) & (np.bincount(key, keep * (d["pause"] == 0)) > 0)      # a pair needs both kinds of moments
    keep = keep & both[key]
    A, B = sums(d, d["pause"], keep, key)
    k = np.random.default_rng(seed).multinomial(len(A), np.ones(len(A)) / len(A), reps).astype(float)
    b = solve(np.einsum("rn,nij->rij", k, A), k @ B)[:, 1]
    return solve(A.sum(0), B.sum(0)), np.percentile(b, [2.5, 97.5]), int(d["pause"][keep].sum()), len(A)


def dealt(d, reps=2000, seed=0):
    """Pauses dealt to other moments of the same recording and pair, as many to each"""
    rng, everything, key = np.random.default_rng(seed), np.ones(len(d["c"]), bool), pair(d)
    order, out = np.argsort(key, kind="stable"), np.zeros(reps)
    for r in range(reps):
        z = np.empty(len(key))
        z[order] = d["pause"][np.lexsort((rng.random(len(key)), key))]
        A, B = sums(d, z, everything, key)
        out[r] = solve(A.sum(0), B.sum(0))[1]
    return out


def show(name, d, keep=None):
    p, q, n, m = fit(d, keep)
    print(f"  {name:44s} {p[1]:+.3f} m/s ({q[0]:+.3f} to {q[1]:+.3f}), {n} pauses, {m} station-days")
    return p, q


def score(paths):
    d = read(paths)
    print(" ".join(paths))
    p, q = show("pull towards A after its pause", d)
    v = dealt(d)
    print(f"  pauses dealt to other moments: middle {np.median(v):+.3f}, 90% from {np.percentile(v, 5):+.3f} to {np.percentile(v, 95):+.3f}, as high in {(1 + (v >= p[1]).sum()) / (len(v) + 1):.3f}")


def side(paths):
    d = read(paths)
    print(" ".join(paths))
    for lo, hi in ((0, 500), (500, 1000), (1000, 2000), (2000, 7000)):
        show(f"{lo} to {hi} m apart", d, (d["distance"] >= lo) & (d["distance"] < hi))
    calm = d["pause"] == 0
    show("pauses of 4 to 8 s", d, calm | (d["gap"] < 8))
    show("pauses of 8 to 20 s", d, calm | ((d["gap"] >= 8) & (d["gap"] < 20)))
    show("pauses of 20 s or more", d, calm | (d["gap"] >= 20))
    show("both below 300 m", d, (d["depth_a"] > 300) & (d["depth_b"] > 300))
    u, n = np.unique(d["day"], return_counts=True)
    show("without the two largest days", d, ~np.isin(d["day"], u[np.argsort(-n)][:2]))
    for site in sorted({x[:3] for x in u}):
        show(site, d, np.char.startswith(d["day"], site))


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("stage", choices=("table", "score", "side"))
    a.add_argument("paths", nargs="+")
    a.add_argument("--plant", type=float, default=0.0)
    a = a.parse_args()
    if a.stage == "table":
        table(a.paths[0], a.paths[1:], a.plant)
    else:
        {"score": score, "side": side}[a.stage](a.paths)
