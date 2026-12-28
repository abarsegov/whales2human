"""When a hunting whale has fallen silent, does another one that still clicks fall silent sooner than its own time in the dive tells? Box arrays off Canada, sound without pauses.

    python3 after_silence.py tables WORK OUT              WORK as made by ../pacific-boxes/hear.py, refill.py and together.py track. Writes OUT-stops.csv and OUT-moments.csv.gz,
                                                          prints how many stops there are and nothing about two whales
    python3 after_silence.py count OUT [OUT ...]          runs of dates and expected stops, no outcome
    python3 after_silence.py score OUT [OUT ...]          the test, from the two tables alone
    python3 after_silence.py power OUT                    how often made-up whales pass, with the dives of the development year

A whale is followed over its pauses by its bearing (../next-dive). It clicks at a moment if it has 60 clicks or more in the three minutes before. It has stopped if after three such minutes
five minutes follow with less than a tenth of the rate, with the sound there and without 3 dB more noise. A listener is another whale, 8 degrees away or more, that had begun to click before the stop.
Does it stop within the next ten minutes? What is expected comes from its time in the dive alone, from all moments of all whales of that place and year.
The same is asked of all whales that click 10, 20, 30, 40 and 50 minutes after the stop.
First question: more stops than expected in the ten minutes after another's stop? Second: more so than later in the hour? If whales only share good and bad hours, the first may be yes, the second no."""
import csv
import gzip
import io
import json
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "next-dive"))
sys.path.insert(0, str(HERE.parent / "pacific-boxes"))

RATE, STEADY, QUIET, DROP, APART = 20.0, 180.0, 300.0, 0.1, 8.0              # clicks a minute, s, s, share, degrees
SOON, LAGS, ECHO, REPS = 600.0, (0, 600, 1200, 1800, 2400, 3000), 15.0, 10000    # s. Two stops within 15 s could be one whale and its echo
AGES = np.array([0, 10, 20, 30, 1e9]) * 60                                   # s, time in the dive
LOUDER = 3.0                                                                 # dB
FEW = 100                                                                    # a file that was not read in full holds silence only if it has fewer clicks


class Whales:
    def __init__(self, work):
        import next_dive as N
        self.N, s = N, N.Sound(work)
        self.s, self.at, self.place = s, s.at, s.tracks["place"]
        self.read = np.array([self.full(p) for _, p in s.files])
        self.noise = [self.loud(p) for _, p in s.files]
        self.w = [(q[:, 0], np.degrees(np.unwrap(np.radians(q[:, 1])))) for q in N.follow(N.pieces(s.tracks))]

    @staticmethod
    def full(p):
        with np.load(p) as z:
            return bool(z["heard"]) or z["screen"][0] < FEW

    @staticmethod
    def loud(p):
        with np.load(p) as z:
            return z["noise"].astype(float)

    def level(self, lo, hi):
        """median noise between two times, dB, one value a second"""
        v = [a[max(0, int(lo - self.at[k])):max(0, int(hi - self.at[k]))] for k in range(np.searchsorted(self.at, lo - 300), np.searchsorted(self.at, hi)) for a in [self.noise[k]]]
        v = np.concatenate(v) if v else np.zeros(0)
        v = v[np.isfinite(v)]
        return np.median(v) if len(v) else np.nan

    def covered(self, lo, hi):
        k = np.arange(np.searchsorted(self.at, lo - 300), np.searchsorted(self.at, hi))
        k = k[self.read[k]]
        return np.clip(np.minimum(hi, self.at[k] + 300) - np.maximum(lo, self.at[k]), 0, None).sum() / (hi - lo)

    def way(self, n, t):
        return np.interp(t, *self.w[n])

    def times(self, n, lo, hi):
        c = [self.s.one(k) for k in range(np.searchsorted(self.at, lo - 300), np.searchsorted(self.at, hi))]
        c = np.concatenate(c) if c else np.zeros((0, 2))
        c = c[(c[:, 0] >= lo) & (c[:, 0] < hi)]
        t = np.sort(c[abs(self.N.turn(c[:, 1] - self.way(n, c[:, 0]))) < self.N.BEAM, 0]) if len(c) else c[:, 0]
        return t[np.r_[True, np.diff(t) > 0.12]] if len(t) else t

    def clicks(self, n, t):
        x = self.w[n][0]
        return abs(x - t).min() <= 60 and self.covered(t - STEADY, t) > 0.95 and len(self.times(n, t - STEADY, t)) >= RATE * STEADY / 60

    def stops(self, n):
        x, out = self.w[n][0], []
        for g in np.split(x, np.flatnonzero(np.diff(x) > 120) + 1):
            c = self.times(n, g[-1] - 180, g[-1] + 240)
            if len(c) < RATE * STEADY / 60:
                continue
            e = max(np.split(c, np.flatnonzero(np.diff(c) > 60) + 1), key=len)[-1]
            before, after = len(self.times(n, e - STEADY, e + 0.01)) / STEADY, len(self.times(n, e + 0.5, e + QUIET)) / QUIET
            if before >= RATE / 60 and after < DROP * before and self.covered(e, e + QUIET) > 0.95:
                if not self.level(e + 10, e + 130) - self.level(e - 130, e - 10) >= LOUDER:
                    out.append(e)
        return sorted(set(out))

    def since(self, n, t):
        """time since the whale began to click after its last hole of four minutes"""
        x = self.w[n][0]
        g = np.split(x, np.flatnonzero(np.diff(x) > 240) + 1)
        return max((t - q[0] for q in g if q[0] - 60 <= t), default=np.nan, key=lambda d: -d)


def tables(work, out):
    q = Whales(work)
    by = {n: q.stops(n) for n in range(len(q.w))}
    stops = [(n, e, float(q.way(n, e)), q.since(n, e)) for n in by for e in by[n]]
    def soon(n, t):                                                          # s to the next clean stop of this whale, and to the end of its track
        e = [x for x in by[n] if x > t]
        return (f"{e[0] - t:.0f}" if e else "", f"{q.w[n][0][-1] - t:.0f}")
    with open(f"{out}-stops.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("place whale time bearing since".split())
        w.writerows([q.place, n, f"{e:.1f}", f"{b:.1f}", f"{a:.0f}"] for n, e, b, a in stops)
    rows = []
    for m, (x, _) in enumerate(q.w):                                         # every minute of every whale
        for t in np.arange(np.ceil(x[0] / 60) * 60, x[-1], 60.0):
            if q.clicks(m, t):
                rows.append((m, t, q.way(m, t), q.since(m, t), *soon(m, t)))
    with gzip.GzipFile(f"{out}-moments.csv.gz", "wb", mtime=0) as g:
        g.write(("place,whale,time,bearing,since,next,left\n" + "".join(f"{q.place},{m},{t:.1f},{b:.1f},{a:.0f},{i},{j}\n" for m, t, b, a, i, j in rows)).encode())
    print(f"{q.place}: {len(q.w)} whales followed, {len(stops)} clean stops, {len(rows)} minutes with a whale that clicks")


FILE, WHALE, TIME, WAY, SINCE, _, NEXT = range(7)


def read(outs):
    """every minute in which a whale clicks, and the stops. One row: file, whale, time, bearing, since, 0, s to the own next stop or infinity"""
    A, S = [], {}
    for f, o in enumerate(outs):
        for r in csv.DictReader(io.TextIOWrapper(gzip.open(f"{o}-moments.csv.gz"))):
            A.append([f, int(r["whale"]), float(r["time"]), float(r["bearing"]), float(r["since"]), 0, float(r["next"] or np.inf)])
        for r in csv.DictReader(open(f"{o}-stops.csv")):
            S[f, int(r["whale"]), float(r["time"])] = float(r["bearing"]), float(r["since"])
    return np.array(A), S


def usual(M, soon=SOON):
    """share of moments with a stop soon, by the time in the dive, whales of the same file"""
    a = np.digitize(M[:, SINCE], AGES[1:-1])
    out = np.zeros(len(M))
    for f in np.unique(M[:, FILE]):
        for k in np.unique(a):
            m = (M[:, FILE] == f) & (a == k)
            out[m] = (M[m, NEXT] <= soon).mean() if m.any() else 0
    return out


def around(M, S, lags=LAGS, soon=SOON, pick=lambda d, b: np.ones(len(d), bool)):
    """does a whale that clicks some time after another's stop stop itself soon, and how often do whales that long in their dive? The first lag is the first question, the others the second.
    One row for each stop and each of the two: file, 0, time, 0, 0, 0, 0, 0 or 1, stops, expected, whales"""
    o = np.argsort(M[:, TIME], kind="stable")
    M, h = M[o], usual(M, soon)[o]
    t, rows = M[:, TIME], []
    for (f, w, e), (way, since) in S.items():
        got = np.zeros((2, 3))
        for k, lag in enumerate(lags):
            i = np.arange(np.searchsorted(t, e + lag), np.searchsorted(t, e + lag + 60))
            i = i[(M[i, FILE] == f) & (M[i, WHALE] != w)]
            late = t[i] - e
            if k == 0:                                                       # it clicked before the stop
                i, late = i[M[i, SINCE] >= late], late[M[i, SINCE] >= late]
            apart = abs((M[i, WAY] - way + 180) % 360 - 180)
            m = (apart >= APART) & pick(apart, abs(M[i, SINCE] - late - since) / 60)
            i, late = i[m], late[m]
            got[min(k, 1)] += ((M[i, NEXT] <= soon) & (late + M[i, NEXT] > ECHO)).sum(), h[i].sum(), len(i)
        rows += [(f, 0, e, 0, 0, 0, 0, k, *g) for k, g in enumerate(got) if g[2]]
    return np.array(rows).reshape(-1, 11)


def by_run(R, spans):
    g = runs(R)
    O, E = np.zeros((g.max() + 1, spans)), np.zeros((g.max() + 1, spans))
    np.add.at(O, (g, R[:, 7].astype(int)), R[:, 8])
    np.add.at(E, (g, R[:, 7].astype(int)), R[:, 9])
    return O, E


def runs(C):
    """number of the run of dates of each case, dates one after the other at one place"""
    day = np.floor(C[:, TIME] / 86400).astype(int)
    keys, n, out = sorted({(f, d) for f, d in zip(C[:, 0], day)}), -1, {}
    for k, (f, d) in enumerate(keys):
        n += k == 0 or f != keys[k - 1][0] or d > keys[k - 1][1] + 1
        out[f, d] = n
    return np.array([out[f, d] for f, d in zip(C[:, 0], day)], int)


def judge(O, E, seed=0, reps=REPS):
    """stops over expected in each span, and the first span over the second, with 95% from drawing runs of dates again"""
    b = np.random.default_rng(seed).integers(len(O), size=(reps, len(O)))
    r, q = O.sum(0) / E.sum(0), O[b].sum(1) / np.maximum(E[b].sum(1), 1e-9)
    out = [(r[k], *np.percentile(q[:, k], [2.5, 97.5])) for k in range(O.shape[1])]
    if O.shape[1] > 1:
        z = q[:, 0] / np.maximum(q[:, 1], 1e-9)
        out.append((r[0] / r[1], *np.percentile(z, [2.5, 97.5])))
    return out


def line(name, M, S, drop=0, **more):
    R = around(M, S, **more)
    if len(R):
        O, E = by_run(R, 2)
        k = np.argsort(-E[:, 0], kind="stable")[drop:]
        O, E = O[k], E[k]
    if not len(R) or len(O) < 4 or (E.sum(0) < 2).any():
        return print(f"{name:32s} too few")
    j, n = judge(O, E), int(R[R[:, 7] == 0, 10].sum())
    told = ["{:4d} of {:5.1f} expected, {:.2f} ({:.2f} to {:.2f})".format(int(O[:, k].sum()), E[:, k].sum(), *j[k]) for k in (0, 1)]
    print(f"{name:32s} {told[0]}   later {told[1]}   first over later {j[2][0]:.2f} ({j[2][1]:.2f} to {j[2][2]:.2f})   {n if not drop else '-'} listeners, {len(O)} runs of dates")
    return j


def count(outs):
    M, S = read(outs)
    R = around(M, S)
    O, E = by_run(R, 2)
    print(f"{len(S)} clean stops, {int(R[R[:, 7] == 0, 10].sum())} listeners in {(E[:, 0] > 0).sum()} runs of dates. Expected stops of listeners {E[:, 0].sum():.1f}, by run {np.sort(E[:, 0])[::-1].round(1).tolist()}. Later in the hour {E[:, 1].sum():.1f}")


def score(outs):
    M, S = read(outs)
    j = line("THE TEST", M, S)
    print("First question, a stop tells of another stop within ten minutes:", "held" if j[0][1] > 1 else "not held")
    print("Second question, more so than later in the hour:", "held" if j[2][1] > 1 else "not held")
    print("\nWithout a vote")
    line("without the heaviest run", M, S, drop=1)
    line("without the three heaviest", M, S, drop=3)
    line("within 5 minutes", M, S, soon=300.0)
    line("within 20 minutes", M, S, soon=1200.0, lags=(0, 1200, 2400))
    line("later only to half an hour", M, S, lags=LAGS[:3])
    for lo, hi in ((8, 20), (20, 45), (45, 181)):
        line(f"{lo} to {min(hi, 180)} degrees apart", M, S, pick=lambda d, b: (d >= lo) & (d < hi))
    for lo, hi in ((0, 3), (3, 15), (15, 1e9)):
        line(f"begun {lo} to {hi} minutes apart" if hi < 1e9 else "begun 15 minutes apart or more", M, S, pick=lambda d, b: (b >= lo) & (b < hi))
    for f, o in enumerate(outs):
        line(Path(o).name, M[M[:, FILE] == f], {k: v for k, v in S.items() if k[0] == f})


def dives(M, S):
    """one row of minutes for each dive: whale, first minute, last minute, time in the dive at the first, bearing, ended by a clean stop"""
    out = []
    for w in np.unique(M[:, WHALE]):
        m = M[M[:, WHALE] == w]
        for g in np.split(m, np.flatnonzero(np.diff(m[:, TIME]) > 240) + 1):
            out.append((w, g[0, TIME], g[-1, TIME], g[0, SINCE], np.median(g[:, WAY]), g[-1, NEXT] < 300))
    return np.array(out, float)


def world(D, rate, rng, wild, long, more):
    """the same dives with new stops. wild: spread of the logarithm of a readiness to stop that goes up and down for all whales at once and keeps for about long seconds. more: added chance to stop within
    ten minutes of another's stop. Dives that ended with a stop may go on up to an hour longer, the others are lost when they were lost"""
    T = np.arange(D[:, 1].min() // 60 * 60, D[:, 2].max() + 3660, 60.0)
    z, a, e = 0.0, np.exp(-60 / long), rng.standard_normal(len(T))
    order = np.argsort(D[:, 1], kind="stable")
    alive, nxt, stops, seen = [], 0, [], []
    for k, t in enumerate(T):
        z = a * z + np.sqrt(1 - a * a) * e[k]
        while nxt < len(D) and D[order[nxt], 1] <= t:
            alive.append(order[nxt])
            nxt += 1
        alive = [i for i in alive if t <= D[i, 2] + 3600 * D[i, 5]]
        if not alive:
            continue
        i = np.array(alive)
        age = D[i, 3] + t - D[i, 1]
        p = rate[np.digitize(age, AGES[1:-1])] * np.exp(wild * z - wild ** 2 / 2)
        if more:
            late = [(j, u) for j, u in stops[-40:] if t - 600 <= u < t]
            p = p + more / 10 * np.array([any(D[j, 0] != D[q, 0] for j, _ in late) for q in i])
        seen += [(0, D[q, 0], t, D[q, 4], g, -1, q) for q, g in zip(i, age)]
        for q in i[rng.random(len(i)) < p]:
            stops.append((q, t + rng.random() * 60))
            alive.remove(q)
    end = np.full(len(D), np.inf)
    for q, u in stops:
        end[q] = u
    M = np.array(seen)
    M[:, NEXT] = end[M[:, 6].astype(int)] - M[:, TIME]
    M[:, 5] = 0
    return M, {(0, D[q, 0], u): (D[q, 4], D[q, 3] + u - D[q, 1]) for q, u in stops}


def power(outs, worlds=60, much=(20, 40, 60, 80, 120)):
    """how often the main answer is yes: whales without any answer, but with good and bad hours for all, and whales that answer. Runs of dates of made-up seasons are drawn until so many stops of
    listeners are expected"""
    M, S = read(outs)
    D = dives(M, S)
    a = np.digitize(M[:, SINCE], AGES[1:-1])
    rate = np.array([(M[a == k, NEXT] <= 60).mean() for k in range(len(AGES) - 1)])
    print(f"{len(D)} dives, stops in 100 minutes by the time in the dive: {np.round(100 * rate, 1).tolist()}")
    print(f"first ten minutes over later in the hour above 1 by the 95% interval, with {', '.join(map(str, much))} expected stops of listeners. Behind it the middle width of the interval, high end over low")
    for wild, long, more in ((0, 3600, 0), (0.5, 1800, 0), (0.5, 3600, 0), (1, 1800, 0), (1, 3600, 0), (1, 10800, 0), (0.5, 3600, 0.05), (0.5, 3600, 0.08), (0.5, 3600, 0.12), (0.5, 3600, 0.16)):
        rng, O, E = np.random.default_rng(3), [], []
        for _ in range(worlds):
            o, e = by_run(around(*world(D, rate, rng, wild, long, more)), 2)
            O.append(o), E.append(e)
        O, E, say = np.concatenate(O), np.concatenate(E), []
        for n in much:
            y, wide = 0, []
            for _ in range(300):
                b = rng.integers(len(O), size=4000)
                b = b[:max(4, int(np.searchsorted(np.cumsum(E[b, 0]), n)) + 1)]
                j = judge(O[b], E[b], reps=400)
                y += j[2][1] > 1
                wide.append(j[2][2] / max(j[2][1], 1e-9))
            say.append(f"{y / 300:4.0%} ({np.median(wide):.1f})")
        r = O.sum(0) / E.sum(0)
        print(f"hours differ by {wild:3.1f} for {long / 3600:3.1f} h, answer {100 * more:2.0f} in 100: ratios {r[0]:.2f} {r[1]:.2f}, first over later {r[0] / r[1]:.2f}   " + "  ".join(say), flush=True)


if __name__ == "__main__":
    what, *a = sys.argv[1:]
    tables(*a) if what == "tables" else dict(count=count, score=score, power=power)[what](a)
