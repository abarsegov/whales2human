"""The verdict of plan.md in a sea where only water makes whales alike, and lone whales are faster than whales in company.

    python3 stress.py TABLE.csv.gz CURRENT        asked for by Codex (C58)

Runs of dates of 2024 drawn again, each with its pairs and its lone whales, until there are about 48 with pairs. Half of the variance of the water at the whales is that of another moment, the same for
all whales of a run of dates. Drifts are brought to the size heard in 2024, which was the same in both groups. Speeds are free all the same: then lone whales are farther away by as much."""
import sys

import numpy as np

import beyond as B
import lone
import water

far = B.far


def main(table, folder, tries=300, reps=1000):
    r, day = B.dated([table], folder)
    all_, now = lone.every([table]), water.current(folder)
    run_of = {x[4] // 24: x[6] for x in all_}
    prun = np.array([run_of[d] for d in day])
    al = [x for x in all_ if not x[7] and x[4] in now]
    b, err, k = np.array([x[1:4] for x in al]).T
    u, v = np.array([now[x[4]] for x in al]).T
    who = np.unique([str(x[5]) for x in al], return_inverse=True)[1]
    lrun = np.array([x[6] for x in al])
    runs = np.unique(np.r_[prun, lrun])
    n = round(48 / len(np.unique(prun)) * len(runs))
    P, A = [np.flatnonzero(prun == q) for q in runs], [np.flatnonzero(lrun == q) for q in runs]
    size_p, size_l = np.median(abs(np.r_[r[:, 3], r[:, 6]])), np.median(abs(k))
    sea, rng = np.array(list(now.values())), np.random.default_rng(3)
    print(f"{len(runs)} runs of dates in 2024, {len(np.unique(prun))} with pairs, {n} drawn in every try. Water alone, own speeds in m/s")
    for company in (0.1, 0.15, 0.2):
        for ratio in (1, 1.5, 2, 3, 5, 10):
            got = []
            for _ in range(tries):
                d = rng.integers(len(runs), size=n)
                o = sea[rng.integers(len(sea), size=n)]
                i, at = np.concatenate([P[q] for q in d]), np.repeat(np.arange(n), [len(P[q]) for q in d])
                c, ba, ea, da, bb, eb, db, pu, pv, na, nb, ta, tb = r[i].T
                ids = lambda x, y: np.unique(np.r_[np.c_[at, x], np.c_[at, y]], axis=0, return_inverse=True)[1].reshape(2, -1)
                (na, nb), (ta, tb) = ids(na, nb), ids(ta, tb)
                m = max(na.max(), nb.max(), ta.max(), tb.max()) + 1
                sa, sb = B.across(pu, pv, ba), B.across(pu, pv, bb)
                way, off, noise = rng.uniform(0, 2 * np.pi, m), np.exp(rng.normal(0, 0.5, m)), rng.normal(0, 1, m)
                half = np.sqrt(0.5)
                x = (half * (sa + B.across(*o[at].T, ba)) + company * np.sin(way[na] - np.radians(ba))) / off[na]
                y = (half * (sb + B.across(*o[at].T, bb)) + company * np.sin(way[nb] - np.radians(bb))) / off[nb]
                f = np.median(abs(np.r_[x, y])) / size_p
                p = B.judge(B.rest(c, x / f + noise[ta] * ea, y / f + noise[tb] * eb, ea, eb, sa, sb), na, nb, reps)[1]
                i, at = np.concatenate([A[q] for q in d]), np.repeat(np.arange(n), [len(A[q]) for q in d])
                w = np.unique(np.c_[at, who[i]], axis=0, return_inverse=True)[1].ravel()
                s = B.across(u[i], v[i], b[i])
                x = (half * (s + B.across(*o[at].T, b[i])) + company * ratio * np.sin(rng.uniform(0, 2 * np.pi, w.max() + 1)[w] - np.radians(b[i]))) / np.exp(rng.normal(0, 0.5, w.max() + 1))[w]
                z = np.clip(x * size_l / np.median(abs(x)) / err[i] + rng.normal(0, 1, len(i)), -far.CUT, far.CUT)
                hi = lone.interval(z, s, np.unique(at, return_inverse=True)[1], 1000, None)[2]
                got.append((p.max() < 0.025, hi < 0.35))
            q = np.array(got)
            print(f"  in company {company:.2f}, alone {company * ratio:.2f} ({ratio:4.1f} times)   beyond the water {q[:, 0].mean():4.0%}   lone whales clear it {q[:, 1].mean():4.0%}   both {q.all(1).mean():4.0%}", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])
