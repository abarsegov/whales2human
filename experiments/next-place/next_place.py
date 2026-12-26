"""Do the place and the movement of a hunting whale foretell where ANOTHER whale will hunt an hour later? plan.md

    python3 next_place.py explore      2018-2019, the season where the measure was chosen
    python3 next_place.py count        the seasons of the test: how many cases and stretches of dates. No place of a later whale is read
    python3 next_place.py worlds       made-up later whales in the recordings of the test, where we know what they do
    python3 next_place.py score        the test, once
    python3 next_place.py after        looks without a vote

Places and velocities of the whales: ../whole-velocity/windows.csv.gz, windows of two minutes. The recorder is the middle, km."""
import collections
import csv
import datetime
import gzip
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "whole-velocity"))
import velocity as V  # noqa: E402

FIRST, TEST = V.FIRST, V.TEST
EARLIEST, LATEST = 0.3, 1.5               # hours between the starts of the two recordings
REACH = 4.0                               # km, no whale of the table is farther away


def read(deployments):
    """(deployment, day, hour) -> whale -> place, time, velocity, and who was heard beside it for 120 s or more and 12 degrees away or more"""
    F, q = V.load(deployments), collections.defaultdict(list)
    for x in csv.DictReader(gzip.open(HERE.parent / "whole-velocity" / "windows.csv.gz", "rt")):
        if x["deployment"] in deployments:
            q[(x["deployment"], x["day"], float(x["hour"])), int(x["whale"])].append(x)
    R = collections.defaultdict(dict)
    for (k, i), rows in q.items():
        seen = [W[i] for W in F[k].values() if i in W] if k in F else []
        if seen:
            b, r = np.radians([float(x["bearing"]) for x in rows]), np.array([float(x["range"]) for x in rows]) / 1000
            R[k][i] = dict(p=np.array([(r * np.cos(b)).mean(), (r * np.sin(b)).mean()]), t=k[2] + np.mean([int(x["window"]) + 0.5 for x in rows]) / 30,
                           v=V.velocity(seen, V.OWN, V.GROUP) * 3.6, near={int(j) for x in rows for j in x["neighbours"].split()})
    for W in R.values():
        for i, w in W.items():
            w["near"] = {j for j in w["near"] if j in W and j != i}
    return R


def stretches(R):
    """(place, day) -> stretch of dates at most two apart"""
    out, last, n = {}, None, 0
    for place, day in sorted({(k[0][:3], k[1]) for k in R}):
        t = datetime.date(int(day[:4]), int(day[4:6]), int(day[6:]))
        n += last is None or last[0] != place or (t - last[1]).days > 2
        out[place, day], last = n, (place, t)
    return out


def pairs(R, first=EARLIEST, last=LATEST):
    """recordings of one recorder, the second so many hours after the first, with two whales or more heard at the same time in it"""
    by = collections.defaultdict(list)
    for k in R:
        by[k[0]].append(k)
    return [(a, b) for K in by.values() for a in K for b in K if first <= b[2] - a[2] <= last and any(w["near"] for w in R[b].values())]


def cases(R, P, L, places=None, strangers=None, keep=None, everyone=False):
    """One row for an earlier whale and a later one that is surely another: of the whales heard at the same time later, the one closest to where the earlier whale
    would have got to is left out, it may be the earlier whale. The others were heard beside it, so they are not.
    Rows: place of the later whale, place of the earlier one, how far its velocity carries it, weight. The second thing given back is the stretch of dates"""
    X, unit, far = [], [], {}
    for a, b in P:
        later = [j for j, w in R[b].items() if w["near"]]
        for i, w in R[a].items():
            v = w["v"]
            if strangers is not None:
                if a not in far:
                    far[a] = [q["v"] for k, W in R.items() if k[0] == a[0] and abs(k[2] - a[2]) > 72 for q in W.values()]
                if not far[a]:
                    continue
                v = far[a][strangers.integers(len(far[a]))]
            p = {j: R[b][j]["p"] if places is None else places[b, j] for j in later}
            way = {j: v * (R[b][j]["t"] - w["t"]) for j in later}
            itself = min(later, key=lambda j: np.hypot(*(p[j] - w["p"] - way[j])))
            rest = [j for j in later if j in R[b][itself]["near"]] if not everyone else later
            rest = [j for j in rest if keep is None or keep((a, i), (b, j))]
            for j in rest:
                X.append((*p[j], *w["p"], *way[j], 1 / len(rest) / len(R[a])))
                unit.append(L[a[0][:3], a[1]])
    return np.array(X), np.array(unit)


def parts(X, unit):
    """place later = stays * place earlier + goes on * way. Sums for each stretch, so that goes on = g.sum() / a.sum()"""
    B, A, D, w = X[:, :2], X[:, 2:4], X[:, 4:6], X[:, 6:]
    s = lambda p, q: (w * p * q).sum()
    stays, on = np.linalg.solve([[s(A, A), s(A, D)], [s(A, D), s(D, D)]], [s(A, B), s(D, B)])
    E, u = D - A * s(A, D) / s(A, A), np.unique(unit, return_inverse=True)[1]
    return np.bincount(u, (w * E * E).sum(1)), np.bincount(u, (w * E * (B - stays * A)).sum(1)), stays


def say(name, X, unit):
    a, g, stays = parts(X, unit)
    s, lo, hi, l2, h2 = V.interval(a, g)
    print(f"{name:52s} {len(X):5d} rows, {len(a):2d} stretches worth {a.sum() ** 2 / (a ** 2).sum():4.1f} | stays {stays:+.2f} | goes on {s:+.2f} ({lo:+.2f} to {hi:+.2f}), widened {l2:+.2f} to {h2:+.2f}", flush=True)
    return s, l2, h2


def doubtful(R):
    return {d for d in {k[1] for k in R} if any(V.doubtful(np.array([p + d]))[0] for p in {k[0][:3] for k in R if k[1] == d})}


def drawn(R, P, L, draws, seed=0):
    r = []
    for s in range(draws):
        a, g, _ = parts(*cases(R, P, L, strangers=np.random.default_rng(seed + s)))
        r.append(g.sum() / a.sum())
    return np.array(r)


# ------------------------------------------------------------------ made-up later whales
def world(R, P, rng, kind, on=1.0, common=0.8, own=0.8, back=0.4, differ=0.0, wander=0.0, L=None):
    """places of the later whales. Earlier whales stay as they are. kind:
    itself     one later whale is an earlier one that went on, the others only hunt somewhere near where the earlier ones were
    each       all later whales are earlier ones or like them, each goes on with a velocity of its own that has nothing to do with the others
    company    the whole company goes on: the share "on" of the way that the mean velocity of the earlier whales gives
    back: how much of the earlier place is left in the later one, common and own: scatter in km for each axis of the company and of a whale
    differ: spread of "on" from one stretch of dates to the next. wander: how far the velocity of the earlier whale changes afterwards, m/s for each axis"""
    source, out, share = {}, {}, collections.defaultdict(lambda: on + differ * rng.normal())
    for a, b in P:
        if b not in source or abs(a[2] - b[2] + 0.75) < abs(source[b][2] - b[2] + 0.75):
            source[b] = a
    for b, a in source.items():
        E, W = list(R[a].values()), R[b]
        middle, mean, shift = np.mean([w["p"] for w in E], 0), np.mean([w["v"] for w in E], 0), rng.normal(0, common, 2)
        lucky = rng.permutation(list(W))
        for n, j in enumerate(lucky):
            e = E[rng.integers(len(E))] if n >= len(E) else E[n]
            hours = W[j]["t"] - e["t"]
            for _ in range(60):
                if kind == "itself":
                    p = e["p"] + (e["v"] + rng.normal(0, wander * 3.6, 2)) * hours + rng.normal(0, own / 2, 2) if n == 0 else back * middle + shift + rng.normal(0, own, 2)
                elif kind == "each":
                    p = e["p"] + (e["v"] if n == 0 else rng.normal(0, 0.5 * 3.6, 2)) * hours + rng.normal(0, own / 2, 2)
                else:
                    p = back * middle + share[L and L[a[0][:3], a[1]]] * mean * hours + shift + rng.normal(0, own, 2)
                if np.hypot(*p) < REACH:
                    break
                shift = shift * 0.8
            else:
                p = p / np.hypot(*p) * REACH
            out[b, j] = p
    return out


def one(job):
    s, how, R, P, L = job
    a, g, _ = parts(*cases(R, P, L, places=world(R, P, np.random.default_rng(s), L=L, **how)))
    q = V.interval(a, g)
    return q[0], q[3], (abs(np.random.default_rng(3).choice([-1.0, 1.0], size=(4000, len(g))) @ g) >= abs(g.sum())).mean() if g.sum() > 0 else 1.0


def worlds(R, P, L, n=200):
    for name, how in (("only the earlier whale itself goes on", dict(kind="itself")), ("only it goes on, the others stay near the earlier", dict(kind="itself", back=0.8)),
                      ("the earlier whale itself goes on and wanders", dict(kind="itself", wander=0.4)), ("it wanders, the others stay near the earlier", dict(kind="itself", wander=0.4, back=0.8)),
                      ("each goes on its own way", dict(kind="each")), ("nobody goes on", dict(kind="company", on=0.0)), ("the company goes on a quarter", dict(kind="company", on=0.25)),
                      ("the company goes on a half", dict(kind="company", on=0.5)), ("the company goes on in full", dict(kind="company")), ("in full on average, unlike from stretch to stretch", dict(kind="company", differ=0.7))):
        with Pool(4) as pool:
            r = pool.map(one, [(s, how, R, P, L) for s in range(n)], chunksize=5)
        r = np.array(r)
        print(f"  {name:50s} goes on {r[:, 0].mean():+.2f} ({np.percentile(r[:, 0], 2.5):+.2f} to {np.percentile(r[:, 0], 97.5):+.2f}), found in {np.mean(r[:, 1] > 0):.1%}, by random signs in {np.mean(r[:, 2] < 0.05):.1%}", flush=True)


if __name__ == "__main__":
    what = sys.argv[1]
    R = read(FIRST if what == "explore" else TEST)
    L, P, bad = stretches(R), pairs(R), doubtful(R)
    clean = [(a, b) for a, b in P if a[1] not in bad and b[1] not in bad]
    if what == "explore":
        say("another whale, 0.3 to 1.5 hours later", *cases(R, P, L))
        say("  without days of other animals", *cases(R, clean, L))
        say("any later whale", *cases(R, P, L, everyone=True))
        r = drawn(R, P, L, 200)
        print(f"velocities of other days: goes on {r.mean():+.2f}, 97.5% below {np.percentile(r, 97.5):+.2f}")
        for lo, hi in ((0.3, 0.75), (0.75, 1.5), (1.5, 3), (3, 6)):
            say(f"  another whale, {lo} to {hi} hours later", *cases(R, pairs(R, lo, hi), L))
        print("made-up later whales in these recordings")
        worlds(R, P, L)
    if what == "count":
        for name, Q in (("all", P), ("without days of other animals", clean)):
            n = collections.Counter(b[0] for a, b in Q)
            a = collections.Counter()
            for x, y in Q:
                for w in R[x].values():
                    a[L[x[0][:3], x[1]]] += (w["v"] @ w["v"]) * (y[2] - x[2]) ** 2 / len(R[x])
            w = np.array(sorted(a.values(), reverse=True))
            print(f"{name}: {len(Q)} pairs of recordings, {len({b for _, b in Q})} later recordings, {len(w)} stretches worth {w.sum() ** 2 / (w ** 2).sum():.1f}, heaviest {', '.join(f'{x:.0%}' for x in w[:4] / w.sum())} | {dict(n)}")
    if what == "worlds":
        worlds(R, P, L)
    if what == "score":
        s, l2, _ = say("another whale, 0.3 to 1.5 hours later", *cases(R, P, L))
        _, c2, _ = say("  without days of other animals", *cases(R, clean, L))
        print("VERDICT:", "HOLDS" if l2 > 0 and c2 > 0 else "LEANS ON DAYS OF OTHER ANIMALS" if l2 > 0 else "NOT SHOWN")
    if what == "after":
        X, u = cases(R, P, L)
        a, g, stays = parts(X, u)
        o = np.argsort(-a)
        print("stretches, weight and value: " + ", ".join(f"{a[i] / a.sum():.0%} {g[i] / a[i]:+.2f}" for i in o[:8]))
        signs = np.random.default_rng(3).choice([-1.0, 1.0], size=(200000, len(g)))
        print(f"stretches turned round at random reach as much in {(abs(signs @ g) >= abs(g.sum())).mean():.1%}")
        for n in (1, 2):
            keep = ~np.isin(u, np.unique(u)[o[:n]])
            say(f"  without the {n} heaviest", X[keep], u[keep])
        r = drawn(R, P, L, 200)
        print(f"velocities of other days: goes on {r.mean():+.2f}, 97.5% below {np.percentile(r, 97.5):+.2f}")
        say("any later whale", *cases(R, P, L, everyone=True))
        for d in (("ble501", "ble508"), ("ble705",), ("sav509", "sav679", "wil379", "wil504")):
            Q = [(x, y) for x, y in P if x[0] in d]
            say("  " + ", ".join(d), *cases(R, Q, L))
        for lo, hi in ((0.3, 0.75), (0.75, 1.5), (1.5, 3), (3, 6)):
            say(f"  another whale, {lo} to {hi} hours later", *cases(R, pairs(R, lo, hi), L))
        # the place itself, foretold with the two numbers of the first season
        F = read(FIRST)
        LF = stretches(F)
        T, t = cases(F, pairs(F), LF, everyone=True)
        c, h, k = parts(T, t)
        for name, Z in (("any later whale", cases(R, P, L, everyone=True)[0]), ("another whale", X)):
            w, B = Z[:, 6], Z[:, :2]
            km = lambda G: np.sqrt((w * ((B - G) ** 2).sum(1)).sum() / w.sum())
            only = (w[:, None] * B * Z[:, 2:4]).sum() / (w[:, None] * Z[:, 2:4] ** 2).sum()
            print(f"error of the place, {name}: {km(0 * B):.2f} km from the middle, {km(only * Z[:, 2:4]):.2f} km from where the earlier whale was (its best share {only:.2f}), "
                  f"{km(k * Z[:, 2:4] + h.sum() / c.sum() * Z[:, 4:6]):.2f} km with its movement (both numbers from the first season, {k:.2f} and {h.sum() / c.sum():.2f})")
