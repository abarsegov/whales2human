"""Does a hunting sperm whale that is away from its companions swim back to them? An exploration (E131 in ../JOURNAL.md), stopped before a plan.

    python3 together.py count TABLE [...]           days and recordings, without a look at any speed
    python3 together.py power TABLE [...]           made-up speeds at the real places: what would be seen
    python3 together.py score TABLE [...]           the planned score and the looks without a vote
    python3 together.py table OUT NAME=TRACKS [...] table from tracks of experiments/adeon/scan.py, started in the root of the repository

A recorder measures how fast a whale moves sideways to the line of sight, not along it. For each whale and 30 s we take that speed and
the way from its place to the middle of its companions, 0 to 2 minutes earlier. The pull is the speed towards them in m/s for each km."""
import csv
import gzip
import sys
from pathlib import Path

import numpy as np

STEP, FAR = 30.0, 3500.0                # s, one window; m, companions further away are left out
SHARED, REST = 0.20, 0.45               # m2/s2 along each axis: common velocity of a recording, a whale's own. From 2018-2019
OWN, MEMORY = 0.12, 600.0               # m2/s2 and s: the part of its own that lasts, for made-up whales only
DELAYS = range(5)                       # windows between place and speed: 0 to 2 minutes


# ------------------------------------------------------------------ tables
def table(out, *tracks):
    sys.path.insert(0, str(Path("experiments/adeon")))
    from heading import read
    with gzip.GzipFile(out, "wb", mtime=0) as g:
        g.write(b"day,recording,whale,window,x,y,speed,error,bearing,companions\n")
        for path in tracks:
            for f in read(path.split("=")[1]):
                for a in np.flatnonzero(f["apart"].any(1)):
                    w, v = f["whales"][a], f["v"][a]
                    for k in range(len(v)):
                        m = (w["t"] >= (k - 1) * STEP) & (w["t"] < (k + 2) * STEP)
                        x = y = ""
                        if m.sum() >= 10:                                      # place: middle of 90 s around the window
                            r, b = np.median(w["r"][m]), np.radians(np.median(w["az"][m]))
                            x, y = f"{r * np.cos(b):.0f}", f"{r * np.sin(b):.0f}"
                        s = [f"{z:.4f}" for z in v[k, :3]] if np.isfinite(v[k, 0]) else ["", "", ""]
                        if x or s[0]:
                            g.write((",".join([f["day"], f["name"].split(".flac")[0], str(a), str(k), x, y, *s, " ".join(map(str, np.flatnonzero(f["apart"][a])))]) + "\n").encode())


def load(paths):
    """a list of recordings: day, places (whale, window, 2), speeds (whale, window, 3: speed, error, bearing), who counts as a companion of whom"""
    rows = {}
    for p in paths:
        for r in csv.DictReader(gzip.open(p, "rt")):
            rows.setdefault((r["day"], r["recording"]), []).append(r)
    out = []
    for (day, name), rs in rows.items():
        n, k = max(int(r["whale"]) for r in rs) + 1, max(int(r["window"]) for r in rs) + 1
        place, speed, apart = np.full((n, k, 2), np.nan), np.full((n, k, 3), np.nan), np.zeros((n, n), bool)
        for r in rs:
            a, j = int(r["whale"]), int(r["window"])
            if r["x"]:
                place[a, j] = float(r["x"]), float(r["y"])
            if r["speed"]:
                speed[a, j] = float(r["speed"]), float(r["error"]), float(r["bearing"])
            apart[a, [int(b) for b in r["companions"].split()]] = True
        out.append(dict(day=day, name=name, place=place, speed=speed, apart=apart))
    return out


# ------------------------------------------------------------------ the score
def sideways(b):
    return np.stack([-np.sin(b), np.cos(b)], -1)


def ways(f, far=FAR, nearest=False, angle=0.0):
    """for each whale and window the way to the middle of its companions, in km. NaN without a place, 0 without a companion in reach"""
    P, out = f["place"], np.full(f["place"].shape, np.nan)
    for a in np.flatnonzero(f["apart"].any(1)):
        for k in np.flatnonzero(np.isfinite(P[a, :, 0])):
            q = P[f["apart"][a], k]
            d = q - P[a, k]
            r = np.hypot(*d.T)
            with np.errstate(invalid="ignore"):
                turn = abs((np.arctan2(q[:, 1], q[:, 0]) - np.arctan2(*P[a, k][::-1]) + np.pi) % (2 * np.pi) - np.pi)
                m = (r < far) & (turn >= np.radians(angle))
            out[a, k] = 0 if not m.any() else d[m][np.argmin(r[m])] / 1000 if nearest else d[m].mean(0) / 1000
    return out


def sums(f, delays=DELAYS, speed=None, fastest=9.0, **k):
    """score and weight of a recording. The common velocity is taken out with speeds of the same 30 s only: an average over the
    recording would hold the past, on which the places depend, and make a pull out of nothing"""
    W, V = ways(f, **k), f["speed"].copy()
    if speed is not None:
        V[..., 0] = speed
    num = den = 0.0
    for delay in delays:
        for j in range(max(0, delay), min(V.shape[1], V.shape[1] + delay)):
            m = np.isfinite(V[:, j, 0]) & (abs(V[:, j, 0]) <= fastest) & np.isfinite(W[:, j - delay, 0])
            if m.sum() < 2:
                continue
            e = sideways(V[m, j, 2])
            c = (e * W[m, j - delay]).sum(1)
            if c.any():
                x = np.linalg.solve(SHARED * e @ e.T + np.diag(V[m, j, 1] ** 2 + REST), np.c_[c, V[m, j, 0]])
                num, den = num + c @ x[:, 1], den + c @ x[:, 0]
    return num, den


def by_day(files, values):
    d, i = np.unique([f["day"] for f in files], return_inverse=True)
    n, w = np.bincount(i, [v[0] for v in values]), np.bincount(i, [v[1] for v in values])
    return d[w > 0], n[w > 0], w[w > 0]


def drawn(n, w, reps=4000, seed=0):
    g = np.random.default_rng(seed).integers(len(w), size=(reps, len(w)))
    return n.sum() / w.sum(), *np.percentile(n[g].sum(1) / w[g].sum(1), [2.5, 97.5])


def worth(w):
    return w.sum() ** 2 / (w ** 2).sum()


def factor(w, worlds=4000, draws=2000, seed=5):
    """how much longer the arms of the interval must be, so that it holds the truth in 95% of the worst made-up worlds with these weights.
    Rule of #2716 by @cheack: heavy days as wild as light ones, half as in between, or more exact, each with a bell or a skewed shape"""
    rng, light, out = np.random.default_rng(seed), np.minimum(w.mean() / w, 100), []
    for skewed in (False, True):
        for own in (1, .5, 0):
            e = rng.normal(size=(worlds, len(w)))
            if skewed:
                e = (e * (.4 * e + np.sqrt(.84) * rng.normal(size=e.shape)) - .4) / np.sqrt(1.16)
            v = e * np.sqrt(own + (1 - own) * light / light.mean())
            k = np.random.default_rng(6).multinomial(len(w), np.full(len(w), 1 / len(w)), size=draws) * w
            m, (lo, hi) = v @ w / w.sum(), np.percentile(v @ (k / k.sum(1, keepdims=True)).T, [2.5, 97.5], axis=1)
            out.append(np.quantile(np.where(m > 0, m / np.maximum(m - lo, 1e-12), m / np.minimum(m - hi, -1e-12)), .95))
    return max(out)


def flip(n, reps=200000):
    """share of worlds with a score as far from 0, if each day is as likely to lie on the other side"""
    g, c = np.random.default_rng(0), 0
    for _ in range(reps // 20000):
        c += (abs(g.choice([-1., 1.], (20000, len(n))) @ n) >= abs(n.sum()) - 1e-12).sum()
    return c / reps


# ------------------------------------------------------------------ made-up speeds
def made_up(f, pull, rng, wrong=0.15):
    """speeds with a pull at the real places: common velocity, own drift that lasts, the rest, and the pull. The measured distance of each whale
    from the recorder is wrong by some 15%, so the true place differs from the measured one"""
    V, n = f["speed"], len(f["speed"])
    true = dict(f, place=f["place"] * np.exp(rng.normal(0, wrong, (n, 1, 1))))
    back = np.nan_to_num(ways(true)) * pull
    e, k = sideways(V[..., 2]), V.shape[1]
    own = np.empty((n, k, 2))
    own[:, 0], keep = rng.normal(0, np.sqrt(OWN), (n, 2)), np.exp(-STEP / MEMORY)
    for j in range(1, k):
        own[:, j] = keep * own[:, j - 1] + np.sqrt(1 - keep ** 2) * rng.normal(0, np.sqrt(OWN), (n, 2))
    rest = rng.normal(0, np.sqrt(np.nan_to_num(V[..., 1]) ** 2 + REST - OWN))
    return (e * (rng.normal(0, np.sqrt(SHARED), 2) + own + back)).sum(-1) + rest


def count(paths):
    F = load(paths)
    F = [dict(f, speed=np.where(np.isfinite(f["speed"][..., :1]), np.r_[0.0, 0.3, 1.0] * f["speed"], np.nan) + np.r_[0, 0.3, 0]) for f in F]
    d, n, w = by_day(F, [sums(f) for f in F])
    print(f"{len(F)} recordings with two whales or more, {sum(f['apart'].any(1).sum() for f in F)} whales. {len(d)} days count, worth {worth(w):.1f} equal ones, heaviest {w.max() / w.sum():.0%}")
    return w


def power(paths, reps=200):
    F = load(paths)
    for pull in (0, 0.07, 0.14, 0.21, 0.28):
        S, up, low = [], 0, 0
        for r in range(reps):
            rng = np.random.default_rng(r)
            d, n, w = by_day(F, [sums(f, speed=made_up(f, pull, rng)) for f in F])
            if not r and not pull:
                q = factor(w)
                print(f"The drawn interval is made {q:.2f} times as long")
            s, lo, hi = drawn(n, w, 1000, r)
            lo, hi = s + q * (lo - s), s + q * (hi - s)
            S.append(s)
            up, low = up + (lo > 0), low + (hi < LIMIT)
        print(f"A pull of {pull:.2f} m/s for each km: score {np.mean(S):+.3f} (sd {np.std(S):.3f}), PULL in {up / reps:.0%}, NO STRONG PULL in {low / reps:.0%}", flush=True)


LIMIT = 0.14        # m/s for each km. A whale 1 km away would be back in two hours


def say(name, F, **k):
    d, n, w = by_day(F, [sums(f, **k) for f in F])
    s, lo, hi = drawn(n, w)
    print(f"  {name:44s} {s:+.3f} ({lo:+.3f} to {hi:+.3f}), {len(d)} days worth {worth(w):.1f}", flush=True)


def score(paths):
    F = load(paths)
    d, n, w = by_day(F, [sums(f) for f in F])
    s, lo, hi = drawn(n, w)
    q = factor(w)
    a, b = s + q * (lo - s), s + q * (hi - s)
    print(f"Speed back to the companions, m/s for each km away: {s:+.3f}, drawn {lo:+.3f} to {hi:+.3f}, widened {q:.2f} times {a:+.3f} to {b:+.3f}")
    print(f"  {len(F)} recordings, {len(d)} days worth {worth(w):.1f}, heaviest day {d[w.argmax()]} {w.max() / w.sum():.0%}, random signs p {flip(n):.4f}")
    print("  " + ("PULL. " if a > 0 else "") + ("DRIFT APART. " if b < 0 else "") + (f"NO STRONG PULL, below {LIMIT}" if b < LIMIT else "") + ("" if a > 0 or b < LIMIT else "NO VERDICT"))
    print("Without a vote, drawn intervals")
    for x in (-6, -4, -2, 0, 2, 4, 6, 8):
        say(f"place {x / 2:+.0f} min before the speed" if x >= 0 else f"place {-x / 2:.0f} min after the speed", F, delays=(x,))
    say("companions at least 20 degrees away", F, angle=20)
    say("nearest companion", F, nearest=True)
    say("companions within 2 km", F, far=2000)
    say("companions within 6 km", F, far=6000)
    say("speeds up to 2.5 m/s", F, fastest=2.5)
    say("without the heaviest day", [f for f in F if f["day"] != d[w.argmax()]])
    say("strangers in place of the companions", strangers(F))


def strangers(F, reps=10, seed=0):
    """each recording again with the whales of a recording of another day at the same station as companions. Its own whales keep their places and speeds"""
    rng, out = np.random.default_rng(seed), []
    for i, f in enumerate(F):
        pool = [g for g in F if g["day"][:3] == f["day"][:3] and g["day"] != f["day"]]
        for j in rng.integers(len(pool), size=reps) if pool else ():
            g, (n, k) = pool[j], f["place"].shape[:2]
            m = len(g["place"])
            place, speed, apart = np.full((n + m, k, 2), np.nan), np.full((n + m, k, 3), np.nan), np.zeros((n + m, n + m), bool)
            place[:n], speed[:n] = f["place"], f["speed"]
            place[n:] = g["place"][:, np.minimum(np.arange(k), g["place"].shape[1] - 1)]
            apart[:n, n:] = f["apart"].any(1)[:, None] & g["apart"].any(1)[None]
            out.append(dict(day=f["day"], place=place, speed=speed, apart=apart))
    return out


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table(*sys.argv[2:])
    else:
        {"count": count, "power": power, "score": score}[sys.argv[1]](sys.argv[2:])
