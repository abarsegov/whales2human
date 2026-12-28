"""How often the final rule of plan.md calls water alone "more than water", if the water at the whales is stronger than at the meter

    python3 strong.py TABLE.csv.gz HEIGHTS.csv.gz CURRENT [TRIES]        asked by @sergey-nechaev in #4259, his table was made for the rule before

Places, errors and runs of dates of 2024, the runs with pairs drawn again to 48. Every whale swims its own way, all are 525 m deep. The water at the whales is that of another moment of the meter,
the same for all whales of a run of dates, and TIMES as strong. The same whales give the pairs and the own speed. Asked is all that the plan asks: turned whales at every distance below 2.5%, and the
interval of the own speed above the bar at 525 and at 800 m. The meter shows what it showed in 2024."""
import csv
import gzip
import sys

import numpy as np

import beyond as B
import distance as D
import lone
import together as T
import water

far, UNIT, RUNS = B.far, np.degrees(1) * 60 / 1000, 48


def load(table, heights, folder):
    H = {(r["recording"], int(r["whale"])): float(r["height"]) for r in csv.DictReader(gzip.open(heights, "rt")) if r["height"]}
    tab, now = D.tables(D.sound()), water.current(folder)
    layer, water.TOP, water.BOTTOM = (water.TOP, water.BOTTOM), 620.0, 800.0
    above = water.current(folder)
    water.TOP, water.BOTTOM = layer
    every = {x[0]: x for x in lone.every([table])}
    keys = [k for k in every if every[k][7] and k in H]
    at = {k: n for n, k in enumerate(keys)}
    X = [every[k] for k in keys]
    near, deep = (D.ranges(np.array([H[k] for k in keys]), tab, z) for z in (525.0, 800.0))
    b, err = np.array([x[1:3] for x in X], float).T
    who, run = (np.unique([str(x[n]) for x in X], return_inverse=True)[1] for n in (5, 6))
    side = lambda w: B.across(*np.array([w.get(x[4], (np.nan, np.nan)) for x in X]).T, b)
    files, pair = {k: v for k, v in T.read(table).items() if k[1].startswith("CQSH")}, []
    for (rec, d), w in sorted(files.items(), key=lambda f: f[0][0]):
        if int(water.begin(rec) // 3600) in now:
            pair += [(at.get((rec, i), -1), at.get((rec, j), -1)) for i in range(len(w)) for j in range(i) if len(far.pairs({(rec, d): [w[i], w[j]]})[1])]
    r, pair = B.dated([table], folder)[0], np.array(pair)
    assert len(r) == len(pair)
    ok = pair.min(1) >= 0
    print(f"{ok.sum()} of {len(r)} pairs, {len(keys)} tracks in company, {len(np.unique(run[pair[ok, 0]]))} runs of dates with pairs")
    return dict(b=b, err=err, who=who, run=run, near=near, deep=deep, s=side(now), up=side(above)), r[ok], pair[ok], np.array(list(now.values()))


def trial(t, r, pair, sea, own, times, rng, choose):
    d, o = choose[rng.integers(len(choose), size=RUNS)], times * sea[rng.integers(len(sea), size=RUNS)]
    k = [np.flatnonzero(t["run"] == q) for q in d]
    i, at, start = np.concatenate(k), np.repeat(np.arange(RUNS), [len(x) for x in k]), np.r_[0, np.cumsum([len(x) for x in k])]
    whale = np.unique(np.c_[at, t["who"][i]], axis=0, return_inverse=True)[1].ravel()
    way, speed = rng.uniform(0, 2 * np.pi, whale.max() + 1), own * np.exp(rng.normal(0, 0.5, whale.max() + 1))
    v = np.c_[speed * np.sin(way), speed * np.cos(way)][whale] + o[at]                                       # east, north over ground
    P = [np.flatnonzero(t["run"][pair[:, 0]] == q) for q in d]
    p, g = np.concatenate(P), np.repeat(np.arange(RUNS), [len(x) for x in P])
    new = np.full((RUNS, len(t["b"])), -1)
    new[at, i] = np.arange(len(i))
    na, nb = new[g, pair[p, 0]], new[g, pair[p, 1]]
    c, ba, ea, _, bb, eb, _, pu, pv = r[p].T[:9]
    e = rng.normal(0, 1, len(i))
    x, y = (B.across(*v[n].T, b) * UNIT / t["near"][i[n]] + e[n] * q for n, b, q in ((na, ba, ea), (nb, bb, eb)))
    chance = B.judge(B.rest(c, x, y, ea, eb, B.across(pu, pv, ba), B.across(pu, pv, bb)), whale[na], whale[nb], 1000)[1]
    drift = B.across(*v.T, t["b"][i]) * UNIT / t["near"][i] + e * t["err"][i]
    bar = max(0.3, 4 * np.nanmedian(abs(t["up"][i])))
    speeds = [D.swim(drift, t["err"][i], t[z][i], t["s"][i], at, reps=60, sims=20, seed=int(rng.integers(1e9))) for z in ("near", "deep")]
    return chance[-1] < .025, chance.max() < .025, speeds[0][1] > bar, speeds[1][1] > bar, speeds[0][0], speeds[1][0]


def main(table, heights, folder, tries=100):
    t, r, pair, sea = load(table, heights, folder)
    choose = np.unique(t["run"][pair[:, 0]])
    for own in (0.1, 0.2, 0.3, 0.5, 0.65):
        for times in (1, 2, 3, 4):
            rng = np.random.default_rng(int(1000 * own + times))
            q = np.array([trial(t, r, pair, sea, own, times, rng, choose) for _ in range(int(tries))], float)
            m = q.mean(0)
            print(f"  whales {own:.2f} m/s, water {times} times: like 2024 {m[0]:4.0%}, at every distance {m[1]:4.0%}, speed above the bar at 525 m {m[2]:4.0%}, at 800 m {m[3]:4.0%}"
                  f" | more than water: as asked before {(q[:, 1] * q[:, 2]).mean():4.0%}, final rule {(q[:, 1] * q[:, 2] * q[:, 3]).mean():4.0%} | speed told {np.median(q[:, 4]):.2f}, {np.median(q[:, 5]):.2f}", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
