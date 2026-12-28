"""Do whales heard at once at Clayoquot Slope still swim one way when the water is taken out of their drift?

    python3 beyond.py score TABLE.csv.gz [...] CURRENT      the score of plan.md, tables of ../pacific-boxes/together.py write, folder of ../pacific-boxes/water.py get
    python3 beyond.py power TABLE.csv.gz CURRENT            how often it finds what 2024 showed, and how often water alone would be taken for whales

The measured current of the hour carries a whale past the recorder by s / distance. The distances are not known, so one distance for all is tried after the other, from 1.5 km to no water at all.
For each the drift that this water gives is taken out, the rest is scored as in ../adeon/far.py, and whales are turned round or not at random as in ../pacific-boxes/together.py.
Beyond the water: at every distance turned whales reach the score in less than 2.5%. The worst distance counts."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pacific-boxes"))
import carried  # noqa: E402
import together as T  # noqa: E402
import water  # noqa: E402

far, HEADING = T.far, 93.0
KM = np.r_[np.geomspace(1.5, 60, 24), 1e6]
rng = np.random.default_rng(1)


def dated(tables, folder):
    """columns of carried.rows, and the day of every pair"""
    files = {}
    for t in tables:
        files.update({k: v for k, v in T.read(t).items() if k[1].startswith("CQSH")})
    now, day = water.current(folder), []
    for (rec, _), w in sorted(files.items(), key=lambda f: f[0][0]):
        if int(water.begin(rec) // 3600) in now:
            n = sum(len(far.pairs({(rec, _): [w[i], w[j]]})[1]) for i in range(len(w)) for j in range(i))
            day += [int(water.begin(rec) // 86400)] * n
    return carried.rows(files, now, HEADING), np.array(day, int)


def pairs(tables, folder):
    """columns of carried.rows, and the run of dates of every pair"""
    r, day = dated(tables, folder)
    return r, np.r_[0, np.cumsum(np.diff(day) > 1)][:len(day)]


def across(u, v, bearing):
    return u * np.cos(np.radians(bearing)) - v * np.sin(np.radians(bearing))


def rest(c, a, b, ea, eb, sa, sb):
    """products of the drifts without the water, one row for every distance"""
    k = np.degrees(1) * 0.06 / KM[:, None]
    return c * np.clip((a - k * sa) / ea, -far.CUT, far.CUT) * np.clip((b - k * sb) / eb, -far.CUT, far.CUT)


def judge(Y, na, nb, reps):
    """score at each distance, and how often turned whales reach it"""
    s = rng.choice(np.array([-1, 1], np.float32), (reps, max(na.max(), nb.max()) + 1))
    top = Y.sum(1)
    return top / abs(Y).sum(1), ((s[:, na] * s[:, nb]) @ Y.T.astype(np.float32) >= top - 1e-6).mean(0)


def score(tables, folder):
    r, run = pairs(tables, folder)
    c, ba, ea, da, bb, eb, db, u, v, na, nb, *_ = r.T
    na, nb = na.astype(int), nb.astype(int)
    L, p = judge(rest(c, da, db, ea, eb, across(u, v, ba), across(u, v, bb)), na, nb, 10000)
    print(f"{len(r)} pairs of {len(set(na) | set(nb))} whales on {run[-1] + 1} runs of dates with a current of the hour")
    print(f"as they are {L[-1]:+.2f}, turned whales reach it in {p[-1]:.2%}")
    k, m = p.argmax(), L.argmin()
    print(f"without the water: lowest score {L[m]:+.2f} (whales at {KM[m]:.1f} km), highest chance {p[k]:.2%} (at {KM[k]:.1f} km)")
    for x, y, z in zip(KM, L, p):
        print(f"  {x:9.1f} km {y:+.2f} {z:.2%}")


def power(table, folder, tries=300, reps=1000):
    r, run = pairs([table], folder)
    R = [r[run == k] for k in range(run[-1] + 1)]
    heard, now = np.median(abs(np.r_[r[:, 3], r[:, 6]])), np.array(list(water.current(folder).values()))
    print(f"{len(R)} runs of dates of 2024, drawn again. Held: turned whales reach the score in less than 2.5%. Beyond: the same at every distance of the whales")
    for n in (16, 32, 48, 64):
        for world in ("as in 2024", "half of 2024", 0.1, 0.15, 0.2, 0.3, 0.5, -0.1, -0.15, -0.2, -0.3, -0.5):      # below 0: the water at the whales is not that at the meter
            held = beyond = 0
            for _ in range(tries):
                x, at = [], 0
                for k in rng.integers(len(R), size=n):
                    q = R[k].copy()
                    for cols in ((9, 10), (11, 12)):
                        q[:, cols] = np.unique(q[:, cols], return_inverse=True)[1].reshape(-1, 2) + at
                    at += 2 * len(q)
                    x.append(q)
                c, ba, ea, da, bb, eb, db, u, v, na, nb, ta, tb = np.concatenate(x).T
                na, nb, ta, tb = (y.astype(int) for y in (na, nb, ta, tb))
                sa, sb = across(u, v, ba), across(u, v, bb)
                if world == "half of 2024":                                  # every second run has whales that share nothing
                    half = np.repeat(rng.random(n) < 0.5, [len(q) for q in x])
                    s = rng.choice([-1, 1], at)
                    da, db = np.where(half, s[na], 1) * da, np.where(half, s[nb], 1) * db
                elif world != "as in 2024":
                    way, off, noise = rng.uniform(0, 2 * np.pi, at), np.exp(rng.normal(0, 0.5, at)), rng.normal(0, 1, at)
                    wa, wb = sa, sb
                    if world < 0:                                            # half of its variance is that of another moment, one moment for a run of dates
                        o = np.concatenate([np.tile(now[k], (len(q), 1)) for k, q in zip(rng.integers(len(now), size=n), x)])
                        wa, wb = np.sqrt(0.5) * (sa + across(*o.T, ba)), np.sqrt(0.5) * (sb + across(*o.T, bb))
                    a, b = (wa + abs(world) * np.sin(way[na] - np.radians(ba))) / off[na], (wb + abs(world) * np.sin(way[nb] - np.radians(bb))) / off[nb]
                    m = np.median(abs(np.r_[a, b])) / heard
                    da, db = a / m + noise[ta] * ea, b / m + noise[tb] * eb
                p = judge(rest(c, da, db, ea, eb, sa, sb), na, nb, reps)[1]
                held += p[-1] < 0.025
                beyond += p.max() < 0.025
            what = world if isinstance(world, str) else f"water alone, own speed {abs(world):.2f} m/s" + (", half other water" if world < 0 else "")
            print(f"  {n:2d} runs, {what:52s} held {held / tries:4.0%}   beyond the water {beyond / tries:4.0%}", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "score":
        score(sys.argv[2:-1], sys.argv[-1])
    else:
        power(*sys.argv[2:4])
