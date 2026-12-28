"""Do whales that are heard alone go the way of the water at Clayoquot Slope? Water carries everyone, company or not.

    python3 lone.py score TABLE.csv.gz [...] CURRENT
    python3 lone.py power TABLE.csv.gz CURRENT         how often the rule of plan.md clears or names the water, with the lone runs of dates of 2024 drawn again
    python3 lone.py expect TABLE.csv.gz CURRENT        what carried whales would give, also when half of the water at the whales is not that at the meter

Lone: a track in no pair, of a whale that is in no pair on that run of dates. Score sum(z s) / sum|z s| as in ../pacific-boxes/alone.py, s the current of the hour across the line of sight.
Interval from drawing runs of dates again."""
import sys

import numpy as np

import beyond as B
import runs_needed as R                                                      # ../pacific-boxes
import together as T
import water

far = T.far


def every(tables):
    """every track of six windows or more: (recording, number in it), bearing, error, drift, hour, whale, run of dates, in company on that run of dates or not.
    Company is marked before anything is asked about the current"""
    files = {}
    for t in tables:
        files.update({k: v for k, v in T.read(t).items() if k[1].startswith("CQSH")})
    name, out, paired = R.chains(files), [], set()
    days = sorted({int(water.begin(rec) // 86400) for rec, _ in files})
    run = dict(zip(days, np.r_[0, np.cumsum(np.diff(days) > 1)]))
    for (rec, day), whales in sorted(files.items(), key=lambda f: f[0][0]):
        k = run[int(water.begin(rec) // 86400)]
        for i in range(len(whales)):
            for j in range(i):
                if len(far.pairs({(rec, day): [whales[i], whales[j]]})[0]):
                    paired |= {(name[rec, i], k), (name[rec, j], k)}
        for i, w in enumerate(whales):
            if len(w) >= 6:
                t = (w[:, 0] - w[:, 0].mean()) / 60
                d = (t @ w[:, 1]) / (t @ t)
                e = w[:, 1] - w[:, 1].mean() - d * t
                err = np.sqrt(2 * max((e @ e) / max(len(t) - 2, 1), 0.05 ** 2) / (t @ t))
                out.append(((rec, i), w[:, 1].mean() + B.HEADING, err, d, int(water.begin(rec) // 3600), name[rec, i], k))
    return [(*r, (r[5], r[6]) in paired) for r in out]


def lone(tables, folder):
    """bearing, error, drift, current east and north, whale, run of dates of every lone track with a current of the hour"""
    now = water.current(folder)
    alone = [r for r in every(tables) if not r[7]]
    r = [x for x in alone if x[4] in now]
    if len(r) < len(alone):
        print(f"{len(alone) - len(r)} of {len(alone)} lone tracks have no current of the hour and are left out")
    b, err, d = np.array([x[1:4] for x in r]).T
    u, v = np.array([now[x[4]] for x in r]).T
    who = {w: n for n, w in enumerate(dict.fromkeys(x[5] for x in r))}
    return b, err, d, u, v, np.array([who[x[5]] for x in r]), np.unique([x[6] for x in r], return_inverse=True)[1]


def interval(z, s, run, reps=10000, seed=1):
    N, M = np.bincount(run, z * s), np.bincount(run, abs(z * s))
    d = np.random.default_rng(seed).integers(len(N), size=(reps, len(N)))
    return N.sum() / M.sum(), *np.percentile(N[d].sum(1) / M[d].sum(1), [2.5, 97.5])


def score(tables, folder):
    b, err, k, u, v, who, run = lone(tables, folder)
    y, lo, hi = interval(np.clip(k / err, -far.CUT, far.CUT), B.across(u, v, b), run)
    print(f"{len(b)} lone tracks of {who.max() + 1} whales on {run.max() + 1} runs of dates: {y:+.2f} ({lo:+.2f} to {hi:+.2f})")


def expect(table, folder, tries=2000):
    b, err, k, u, v, who, run = lone([table], folder)
    now, s, rng = np.array(list(water.current(folder).values())), B.across(u, v, b), np.random.default_rng(1)
    print(f"{len(b)} lone tracks of {who.max() + 1} whales on {run.max() + 1} runs of dates in 2024. Likeness of drift and water if the water carries them (95% of the tries)")
    for other in (False, True):
        for speed in (0.1, 0.15, 0.2, 0.3, 0.5, 1.0):
            L = []
            for _ in range(tries):
                w = s
                if other:
                    o = now[rng.integers(len(now), size=run.max() + 1)][run]
                    w = np.sqrt(0.5) * (s + B.across(*o.T, b))
                over = (w + speed * np.sin(rng.uniform(0, 2 * np.pi, who.max() + 1)[who] - np.radians(b))) / np.exp(rng.normal(0, 0.5, who.max() + 1))[who]
                z = np.clip(over * np.median(abs(k)) / np.median(abs(over)) / err + rng.normal(0, 1, len(b)), -far.CUT, far.CUT)
                L.append((z * s).sum() / abs(z * s).sum())
            print(f"  own speed {speed:.2f} m/s{', half other water' if other else '':18s} {np.median(L):+.2f} ({np.percentile(L, 2.5):+.2f} to {np.percentile(L, 97.5):+.2f})")


def power(table, folder, tries=400):
    b, err, k, u, v, who, run = lone([table], folder)
    now, heard, rng = np.array(list(water.current(folder).values())), np.median(abs(k)), np.random.default_rng(2)
    of = [np.flatnonzero(run == i) for i in range(run.max() + 1)]
    print("Cleared: the 95% interval of the lone whales ends below +0.35. Named: it lies above 0 and reaches +0.35")
    for n in (len(of), 2 * len(of), 3 * len(of)):                            # 2024 had 16 runs of dates with pairs beside these
        for other in (False, True):
            for speed in (0.1, 0.15, 0.2, 0.3, 0.5, 1.0, None):
                got = []
                for _ in range(tries):
                    d = [of[i] for i in rng.integers(len(of), size=n)]
                    i, r = np.concatenate(d), np.repeat(np.arange(n), [len(x) for x in d])
                    w = np.unique(np.c_[r, who[i]], axis=0, return_inverse=True)[1].ravel()
                    s = across = B.across(u[i], v[i], b[i])
                    if speed is None:                                        # whales that the water does not move at all
                        across = np.zeros(len(i))
                    elif other:
                        across = np.sqrt(0.5) * (s + B.across(*now[rng.integers(len(now), size=n)][r].T, b[i]))
                    over = (across + (speed or 1) * np.sin(rng.uniform(0, 2 * np.pi, w.max() + 1)[w] - np.radians(b[i]))) / np.exp(rng.normal(0, 0.5, w.max() + 1))[w]
                    z = np.clip(over * heard / np.median(abs(over)) / err[i] + rng.normal(0, 1, len(i)), -far.CUT, far.CUT)
                    got.append(interval(z, s, r, 1000, None))
                y, lo, hi = np.array(got).T
                name = "not moved by water" if speed is None else f"own speed {speed:.2f} m/s{', half other water' if other else ''}"
                if speed is not None or not other:
                    print(f"  {n:3d} runs of dates, {name:38s} cleared {(hi < 0.35).mean():4.0%}   named {((lo > 0) & (hi >= 0.35)).mean():4.0%}", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "score":
        score(sys.argv[2:-1], sys.argv[-1])
    else:
        dict(expect=expect, power=power)[sys.argv[1]](*sys.argv[2:4])
