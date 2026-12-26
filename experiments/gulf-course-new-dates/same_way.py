"""Do whales of one recording inside the Gulf of Maine swim the same way, on dates nobody had looked at? And can water alone do it? See plan.md

    python3 same_way.py count TABLE POOL known-dates.csv    whales, pairs and stretches of dates. Nothing about which way anything moves
    python3 same_way.py score TABLE POOL known-dates.csv    the planned score, once
    python3 same_way.py after TABLE POOL known-dates.csv    what the plan names, no vote
    python3 same_way.py known POOL                          whales already seen, exploratory
    python3 same_way.py power POOL                          how many stretches are needed, from whales already seen
    python3 same_way.py water POOL M01-currents.csv.gz      made-up whales that share nothing but the measured current: how often does test 2 go wrong?

TABLE: the new table of @lemonleks. POOL: their distances.csv of 26 December 2026. Strangers come from both."""
import csv
import gzip
import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.stats import t as student

HERE = Path(__file__).resolve().parent
PLACE = {"AEON2-507": "second", "AEON2ECS-507": "second", "AE22023-705": "second", "AEON4-504": "jordan", "AEON4JOB-929": "jordan"}
NAME = {"second": "85 km inside", "jordan": "Jordan Basin"}
HOURS = {"M2": 12.4206012, "N2": 12.65834751, "S2": 12.0, "K1": 23.93447213, "O1": 25.81933871}
TIDES = json.loads((HERE / "tides.json").read_text())
RHO = {k: np.array([float(r[k]) for r in csv.DictReader(open(HERE / "rho.csv"))]) for k in ("mean", "top", "at_50", "at_200")}
APART, TOGETHER, CUT, BLUR = 12, 2, 3, 0.4          # degrees between two whales, minutes heard together, largest drift in errors, degrees by which a bearing errs over the time heard
LONG, FAR, NEAR, EVEN = 7, 3, 20, 0.5                # dates in a stretch, days to a stranger, degrees to its bearing, a stretch counts by the root of its pairs
LATER, ENOUGH, SURE = (3, 26), (12, 14), 0.025      # hours between two whales in test 2, least worth of the stretches for a score of test 1 and 2, share of strangers allowed


def read(path):
    out = []
    for r in csv.DictReader(open(path)):
        place = PLACE.get(r["recorder"], r.get("place"))
        if place not in NAME or not r["turn_deg_min"] or not r["bearing"]:
            continue
        s, lo, hi = r["recording"], float(r["from"]), float(r["to"])
        h = (np.datetime64(f"{s[:4]}-{s[4:6]}-{s[6:8]}T{s[9:11]}:{s[11:13]}") - np.datetime64("2020-01-01")) / np.timedelta64(1, "h")
        out.append(dict(place=place, ear=r["recorder"], rec=s, date=s[:8], day=int(h // 24), h=h + (lo + hi) / 120, lo=lo, hi=hi, id=r["whale"], b=float(r["bearing"]), true=float(r["compass"]) if r["compass"] else None,
                        turn=float(r["turn_deg_min"]), e=BLUR / max(hi - lo, 1), d=float(r["distance"]) if r["distance"] else None))
    return out


def drift(w, tide=0.0):
    """change of bearing in its own errors, cut at 3. With tide: after taking that part of the tide off, for whales with a distance"""
    turn = w["turn"]
    if tide:
        u, v = (sum(TIDES[w["place"]]["mean"][k][n][0] * np.cos(2 * np.pi * w["h"] / p) + TIDES[w["place"]]["mean"][k][n][1] * np.sin(2 * np.pi * w["h"] / p) for n, p in HOURS.items()) for k in "uv")
        b = np.radians(w["true"])
        turn = turn - tide * np.degrees((u * np.cos(b) - v * np.sin(b)) / w["d"]) * 60
    return float(np.clip(turn / w["e"], -CUT, CUT))


def gap(a, b):
    return abs((a["b"] - b["b"] + 180) % 360 - 180)


def pairs(whales):
    by = {}
    for w in whales:
        by.setdefault((w["ear"], w["rec"]), []).append(w)
    return [(a, b) for v in by.values() for a, b in combinations(v, 2) if gap(a, b) >= APART and min(a["hi"], b["hi"]) - max(a["lo"], b["lo"]) >= TOGETHER]


def stretches(P, first=0):
    """dates one after another, at most seven, whatever the recorder. first > 0: calendar weeks from another weekday instead"""
    day = np.array([a["day"] for a, _ in P])
    if first:
        return np.unique((day + first) // 7, return_inverse=True)[1]
    unit, n, last, start = {}, -1, -99, -99
    for x in np.unique(day):
        if x - last > 1 or x - start >= LONG:
            n, start = n + 1, x
        unit[x], last = n, x
    return np.array([unit[x] for x in day])


def value(P, tide=0.0):
    return np.array([np.cos(np.radians(gap(a, b))) * drift(a, tide) * drift(b, tide) for a, b in P])


def parts(P, unit, tide=0.0, n=None, rho=None):
    """numerator and denominator of the likeness by stretches. With rho, how alike the current is after the hours between the two:
    the likeness that two whales at the same moment would have if they shared it as they share a current"""
    s, r = value(P, tide), np.ones(len(P)) if rho is None else rho
    return np.bincount(unit, r * s, minlength=n or 0), np.bincount(unit, r * r * abs(s), minlength=n or 0)


def even(num, den):
    w = np.where(den > 0, np.maximum(den, 1e-9) ** (EVEN - 1), 0)
    return num * w, den * w


def widen(den):
    worth = den.sum() ** 2 / max((den ** 2).sum(), 1e-9)
    return worth, float(student.ppf(0.975, max(worth - 1, 1))) / 1.96


def answer(num, den, n=4000, seed=5):
    """likeness, 95% from stretches drawn again, widened for few and unequal ones"""
    num, den = even(num, den)
    k = np.random.default_rng(seed).integers(len(num), size=(n, len(num)))
    lo, hi = np.percentile(num[k].sum(1) / np.maximum(den[k].sum(1), 1e-9), [2.5, 97.5])
    mid, (worth, wide) = num.sum() / den.sum(), widen(den)
    return mid, mid - (mid - lo) * wide, mid + (hi - mid) * wide, worth


def later(whales, lag=LATER):
    """two whales of one recorder, in different recordings so many hours apart"""
    by, out = {}, []
    for w in sorted(whales, key=lambda w: (w["ear"], w["h"])):
        by.setdefault(w["ear"], []).append(w)
    for v in by.values():
        h = np.array([w["h"] for w in v])
        for i, w in enumerate(v):
            out += [(w, v[j]) for j in range(*np.searchsorted(h, (w["h"] + lag[0], w["h"] + lag[1])))]
    return out


def hours(P, kind="mean"):
    return np.interp([abs(a["h"] - b["h"]) for a, b in P], np.arange(len(RHO[kind])), RHO[kind])


def basis(P, kind):
    """how alike two whales would be after the hours between them, for one shared by all at the same moment. buoy: the measured current.
    mix: any mixture of the main tide and of a current that does not change within a day, two unknowns"""
    if kind in RHO:
        return hours(P, kind)[:, None]
    h = np.array([abs(a["h"] - b["h"]) for a, b in P])
    return np.column_stack([np.cos(2 * np.pi * h / HOURS["M2"]), np.ones(len(h))])


def tables(P, Q, kind="mean", first=0, sums=None):
    """what each stretch adds to the two likenesses"""
    unit = stretches(P + Q, first)
    m, (sp, sq) = unit.max() + 1, sums or (value(P), value(Q))
    up, uq = unit[:len(P)], unit[len(P):]
    num, den = even(np.bincount(up, sp, minlength=m), np.bincount(up, abs(sp), minlength=m))
    X, d = basis(Q, kind), np.bincount(uq, abs(sq), minlength=m)
    w = np.where(d > 0, np.maximum(d, 1e-9) ** (EVEN - 1), 0)
    f = X.shape[1]
    y = np.column_stack([np.bincount(uq, sq * X[:, i], minlength=m) * w for i in range(f)])
    M = np.stack([np.bincount(uq, abs(sq) * X[:, i] * X[:, j], minlength=m) * w for i in range(f) for j in range(f)], 1).reshape(m, f, f)
    return num, den, y, M, d * w


def judge(num, den, y, M, d, n=4000, seed=5):
    """likeness at the same moment, what whales hours apart say of a shared current, and the second less the first, 95% each, from the same stretches drawn again"""
    m = len(num)
    k = np.concatenate([np.arange(m)[None], np.random.default_rng(seed).integers(m, size=(n, m))])
    one = num[k].sum(1) / np.maximum(den[k].sum(1), 1e-9)
    two = np.linalg.solve(M[k].sum(1) + 1e-9 * np.eye(y.shape[1]), y[k].sum(1)[..., None])[..., 0].sum(1)
    (wa, ta), (wb, tb) = widen(den), widen(d)
    out = []
    for x in (one, two, two - one):
        lo, hi = np.percentile(x[1:], [2.5, 97.5])
        out.append((x[0], x[0] - (x[0] - lo) * max(ta, tb), x[0] + (hi - x[0]) * max(ta, tb)))
    return out, min(wa, wb)


def water(P, Q, kind="mean", n=4000, seed=5, first=0, sums=None):
    return judge(*tables(P, Q, kind, first, sums), n, seed)


def strangers(P, pool, n=2000, seed=0, hours=None):
    """likeness when one of each pair, by lot, is replaced by a whale of the same recorder, three days away or more, within 20 degrees of its bearing.
    hours: by one of the same recorder so many hours away and of another recording"""
    rng, by = np.random.default_rng(seed), {}
    for w in pool:
        by.setdefault(w["ear"], []).append(w)
    col = {k: {c: np.array([w[c] for w in v]) for c in ("day", "b", "h")} | {"z": np.array([drift(w) for w in v]), "rec": np.array([w["rec"] for w in v])} for k, v in by.items()}
    A, B = np.zeros((2, len(P), n))
    for i, p in enumerate(P):
        for side, out in ((0, A), (1, B)):
            stay, go = p[side], p[1 - side]
            c = col[go["ear"]]
            near = abs((c["b"] - go["b"] + 180) % 360 - 180) <= NEAR
            ok = near & (abs(c["day"] - go["day"]) >= FAR if hours is None else (abs(c["h"] - go["h"]) >= hours[0]) & (abs(c["h"] - go["h"]) <= hours[1]) & (c["rec"] != go["rec"]))
            if ok.any():
                k = rng.choice(np.flatnonzero(ok), n)
                out[i] = np.cos(np.radians(c["b"][k] - stay["b"])) * drift(stay) * c["z"][k]
    s = np.where(rng.random((len(P), n)) < 0.5, A, B)
    return s.sum(0) / np.maximum(abs(s).sum(0), 1e-9), int(((A == 0).all(1) & (B == 0).all(1)).sum())


def buoy(path):
    """measured current by the hour, east + i north in m/s, gaps left out"""
    r = [x for x in csv.DictReader(gzip.open(path, "rt")) if x["mean_east"] and x["mean_north"]]
    h = np.array([(np.datetime64(x["hour_utc"]) - np.datetime64("2020-01-01T00")) / np.timedelta64(1, "h") for x in r])
    return h, np.array([float(x["mean_east"]) + 1j * float(x["mean_north"]) for x in r]) / 100


def carried(W, current, times, rng):
    """each whale gets the turn of a whale of the same recorder three days away or more, and the measured current on top, so many times as strong. Outside the years of the buoy that of two years before"""
    t, c = current
    out = []
    for w in W:
        h = w["h"]
        for back in (0, 17544, 8784):
            k = np.searchsorted(t, h - back)
            if 0 < k < len(t) and t[k] - t[k - 1] <= 1:
                break
        else:
            continue
        f = h - back - t[k - 1]
        v, b = c[k - 1] * (1 - f) + c[k] * f, np.radians(w["true"])
        out.append(w | {"push": np.degrees((v.real * np.cos(b) - v.imag * np.sin(b)) / w["d"]) * 60 * times})
    by = {}
    for w in W:
        by.setdefault(w["ear"], []).append(w)
    by = {k: (np.array([w["day"] for w in v]), np.array([w["turn"] for w in v])) for k, v in by.items()}
    for w in out:
        day, turn = by[w["ear"]]
        w["turn"] = rng.choice(turn[abs(day - w["day"]) >= FAR]) + w["push"]
    return out


def tell(name, P, first=0, tide=0.0):
    if len(P) < 2:
        print(f"{name}: {len(P)} pairs")
        return None
    unit = stretches(P, first)
    m, lo, hi, worth = answer(*parts(P, unit, tide))
    print(f"{name}: {m:+.2f} ({lo:+.2f} to {hi:+.2f}), {len(P)} pairs on {len({a['date'] for a, _ in P})} dates in {unit.max() + 1} stretches worth {worth:.1f}")
    return m, lo


def load(table, pool, known):
    old = {(r["place"], r["date"]) for r in csv.DictReader(open(known))}
    new, before = read(table), read(pool)
    have = {(w["ear"], w["rec"], w["id"]) for w in new}
    return new, new + [w for w in before if (w["ear"], w["rec"], w["id"]) not in have], old


def readings(P, everyone):
    for place in NAME:
        tell(f"  {NAME[place]}", [p for p in P if p[0]["place"] == place])
    for ear in sorted({p[0]["ear"] for p in P}):
        tell(f"  {ear}", [p for p in P if p[0]["ear"] == ear])
    tell("  less than 90 degrees apart", [p for p in P if gap(*p) < 90])
    tell("  more than 90 degrees apart, where a turning recorder gives less than 0", [p for p in P if gap(*p) > 90])
    tell("  25 degrees apart or more", [p for p in P if gap(*p) >= 25])
    print("  every pair counts alike in a stretch and between stretches {:+.2f}".format((lambda n, d: n.sum() / d.sum())(*parts(P, stretches(P)))))
    num, den = parts(P, stretches(P))
    if len(num) > 2:
        print("  without the heaviest stretch {:+.2f} ({:+.2f} to {:+.2f})".format(*answer(np.delete(num, den.argmax()), np.delete(den, den.argmax()))))
        one = [answer(np.delete(num, i), np.delete(den, i), 10)[0] for i in range(len(num))]
        print(f"  without any one stretch {min(one):+.2f} to {max(one):+.2f}, stretches above 0: {(num > 0).sum()} of {(num != 0).sum()}")
    for first in range(1, 8):
        tell(f"  calendar weeks, start {first}", P, first)
    far = [p for p in P if all(w["d"] and w["true"] is not None for w in p)]
    for tide in (0, 0.5, 1.0):
        tell(f"  both with a distance, {tide} of the tide taken off", far, tide=tide)
    s, none = strangers(P, everyone, hours=(1.5, 12))
    print(f"  one of the two replaced by a whale of the same recorder 1.5 to 12 hours away: {s.mean():+.2f}, as high as the real pairs in {np.mean(s >= num.sum() / den.sum()):.1%}, {none} pairs without one")


def made_up(W, current, n=200):
    W = [w for w in W if w["d"] and w["true"] is not None]
    for times in (0, 1, 2, 3, 4):
        rng, got = np.random.default_rng(3), []
        for i in range(n):
            V = carried(W, current, times, rng)
            if not i:
                index = {id(w): j for j, w in enumerate(V)}
                P, Q = pairs(V), later(V)
                ip, iq = (np.array([[index[id(a)], index[id(b)]] for a, b in x]) for x in (P, Q))
                cp, cq = (np.array([np.cos(np.radians(gap(a, b))) for a, b in x]) for x in (P, Q))
            z = np.array([drift(w) for w in V])
            sums = cp * z[ip].prod(1), cq * z[iq].prod(1)
            got.append([water(P, Q, k, 400, i, sums=sums)[0] for k in ("mean", "mix")])
        g = np.array(got)
        print(f"{times} times the measured current: at the same moment {g[:, 0, 0, 0].mean():+.2f}, by the hours {g[:, 0, 1, 0].mean():+.2f}, by any mixture {g[:, 1, 1, 0].mean():+.2f}. "
              f"Water alone wrongly ruled out in {np.mean(g[:, 0, 2, 2] < 0):.1%} by the first, {np.mean(g[:, 1, 2, 2] < 0):.1%} by the second, {np.mean((g[:, :, 2, 2] < 0).all(1)):.1%} by both", flush=True)


def power(W, n=300):
    """stretches of whales already seen drawn as if they were new ones. thinned: a stretch keeps its likeness with this share, else it gets a sign by lot"""
    P, Q = pairs(W), later(W)
    A, B = tables(P, Q), tables(P, Q, "mix")
    rng = np.random.default_rng(1)
    for share in (1, 0.67, 0.5, 0):
        for m in (15, 20, 25, 30, 40, 50):
            hit, worth = [], []
            for i in range(n):
                k = rng.integers(len(A[0]), size=m)
                sign = np.where(rng.random(m) < share, 1, rng.choice([-1, 1], m))
                a, b = ([x[k] * (sign if j == 0 else 1) for j, x in enumerate(X)] for X in (A, B))
                (one, _, d), w = judge(*a, 400, i)
                (_, _, e), _ = judge(*b, 400, i)
                hit.append((one[1] > 0, max(d[2], e[2]) < 0)), worth.append(w)
            h = np.mean(hit, 0)
            print(f"{share:.0%} of the likeness, {m} stretches worth {np.median(worth):.0f}: test 1 held in {h[0]:.0%}, water alone ruled out in {h[1]:.0%}")


def say(P, Q, kind="mean", first=0, name=""):
    (a, b, d), worth = water(P, Q, kind, first=first)
    print(f"  {name or kind}: at the same moment {a[0]:+.2f} ({a[1]:+.2f} to {a[2]:+.2f}), by whales hours apart {b[0]:+.2f} ({b[1]:+.2f} to {b[2]:+.2f}), less {d[0]:+.2f} ({d[1]:+.2f} to {d[2]:+.2f}), worth {worth:.1f}, {len(Q)} pairs hours apart")
    return d[2]


def look(P, Q, whales, everyone):
    """what the plan names, no vote"""
    readings(P, everyone)
    for kind in ("top", "at_50", "at_200"):
        say(P, Q, kind)
    for first in range(1, 8):
        say(P, Q, first=first, name=f"calendar weeks, start {first}")
    for place in NAME:
        p, q = ([x for x in X if x[0]["place"] == place] for X in (P, Q))
        if len(p) > 5 and len(q) > 5:
            say(p, q, name=NAME[place])
    say(P, [x for x in Q if gap(*x) >= 25], name="hours apart and 25 degrees")
    for a, b in ((0.2, 1), (1, 2), (2, 3), (3, 4.5), (4.5, 8), (8, 11), (11, 14), (14, 17), (17, 21), (21, 23.5), (23.5, 26)):
        q = later(whales, (a, b))
        if len(q) > 20:
            tell(f"  {a} to {b} hours apart", q)


def main(what, *a):
    if what == "water":
        return made_up(read(a[0]), buoy(a[1]))
    if what == "power":
        return power(read(a[0]))
    if what == "known":
        W = fresh = everyone = read(a[0])
    else:
        new, everyone, old = load(*a)
        fresh = [w for w in new if (w["place"], w["date"]) not in old]
    P, Q = pairs(fresh), later(fresh)
    if what == "count":
        for place in NAME:
            w, f = ([x for x in X if x["place"] == place] for X in (new, fresh))
            print(f"{NAME[place]}: {len(w)} whales, {len(f)} on {len({x['date'] for x in f})} new dates, {sum(p[0]['place'] == place for p in P)} pairs at the same moment, {sum(p[0]['place'] == place for p in Q)} hours apart")
    worth = [0, 0]
    if len(P) > 1 and len(Q) > 1:
        worth = [answer(*parts(P, stretches(P)), 10)[3], water(P, Q, n=10)[1]]
    enough = [w >= e for w, e in zip(worth, ENOUGH)]
    print(f"stretches worth {worth[0]:.1f} for test 1 and {worth[1]:.1f} for test 2, needed {ENOUGH[0]} and {ENOUGH[1]}")
    if what == "known":
        print("EXPLORATORY: these whales chose the program, so what follows is no test")
    if what in ("score", "known"):
        if enough[0] or what == "known":
            m, lo = tell("TEST 1, whales heard together", P)
            s, none = strangers(P, everyone)
            n, d = parts(P, stretches(P))
            p = np.mean(s >= n.sum() / d.sum())
            print(f"  strangers {s.mean():+.2f}, as high as the real pairs in {p:.2%}, {none} pairs without one\n  BY THE RULE:", "HELD" if lo > 0 and p <= SURE else "NOT CONFIRMED")
        else:
            print("TEST 1: TOO FEW, not scored")
        if enough[1] or what == "known":
            print("TEST 2, can water that lasts for hours do it alone?")
            up = [say(P, Q, k, name=t) for k, t in (("mean", "current as measured"), ("mix", "any mixture of tide and steady current"))]
            print("  BY THE RULE:", "WATER THAT LASTS FOR HOURS RULED OUT" if max(up) < 0 else "IT STAYS POSSIBLE")
        else:
            print("TEST 2: TOO FEW, not scored")
    if what in ("after", "known"):
        look(P, Q, fresh, everyone)
    if what == "after":
        tell("new recordings on known dates", pairs([w for w in new if (w["place"], w["date"]) in old]))


if __name__ == "__main__":
    main(*sys.argv[1:])
