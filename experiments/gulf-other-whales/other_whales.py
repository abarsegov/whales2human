"""Inside the Gulf of Maine whales up to an hour or two apart still swim the same way. Different whales, or one whale heard again? See plan.md

    python3 other_whales.py count TABLE                     pairs and stretches of dates. Nothing about which way anything moves
    python3 other_whales.py power TABLE                     made-up whales at the real places and times: what can the test see?
    python3 other_whales.py score TABLE                     the planned score
    python3 other_whales.py after TABLE                     what the plan names, no vote
    ... POOL known-dates.csv after TABLE                    new whales only: dates that nobody had looked at. POOL gives more strangers

TABLE: distances.csv of @lemonleks. Rules for a whale, a pair and a stretch of dates are those of ../gulf-course-new-dates/same_way.py"""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gulf-course-new-dates"))
import same_way as S  # noqa: E402

HOURS, SPEED = (0.2, 1.5), 2.0          # hours between two whales, m/s that no whale keeps up for that long
ENOUGH, HALF = 12, 0.5                  # least worth of the stretches, share of the likeness of whales heard together


def read(path):
    limits = {(r["recorder"], r["recording"], r["whale"]): r for r in csv.DictReader(open(path))}
    out = []
    for w in S.read(path):
        r = limits[w["ear"], w["rec"], w["id"]]
        if w["d"]:
            out.append(w | {"low": float(r["low"] or r["distance"]), "high": float(r["high"] or "inf"), "sure": r["sure"] == "yes"})
    return out


def between(a, b, least=True):
    """metres between two whales. least: the smallest that the limits of both distances allow"""
    c = np.cos(np.radians(S.gap(a, b)))
    if not least:
        return float(np.sqrt(max(a["d"] ** 2 + b["d"] ** 2 - 2 * a["d"] * b["d"] * c, 0)))
    # an empty "high" is no upper limit. The least is reached with one of the two at its lower limit and the other as near to it as its own limits allow
    x, y = np.array([a["low"], np.clip(b["low"] * c, a["low"], a["high"])]), np.array([np.clip(a["low"] * c, b["low"], b["high"]), b["low"]])
    return float(np.sqrt(np.maximum(x * x + y * y - 2 * x * y * c, 0)).min())


def sturdy(a, b):
    """still too far apart to be one whale if either of the two distances is thrown away, whichever it is"""
    free = {"low": 0.0, "high": float("inf")}
    return min(between(a | free, b), between(a, b | free)) > SPEED * 3600 * abs(a["h"] - b["h"])


def split(W, speed=SPEED, least=True, hours=HOURS):
    """pairs of different recordings: too far apart to be one whale, and the rest"""
    P = [(a, b) for a, b in S.later(W, hours) if a["rec"] != b["rec"] and S.gap(a, b) >= S.APART]
    far = np.array([between(a, b, least) > speed * 3600 * abs(a["h"] - b["h"]) for a, b in P], bool)
    return [p for p, f in zip(P, far) if f], [p for p, f in zip(P, far) if not f]


def against_half(A, P, n=4000, seed=5):
    """likeness of the first pairs less half of that of the second, 95% from the same stretches of dates drawn again, widened"""
    unit = S.stretches(A + P)
    m = unit.max() + 1
    a, p = S.parts(A, unit[:len(A)], n=m), S.parts(P, unit[len(A):], n=m)
    wide = max(S.widen(S.even(*x)[1])[1] for x in (a, p))
    (na, da), (np_, dp) = S.even(*a), S.even(*p)
    k = np.concatenate([np.arange(m)[None], np.random.default_rng(seed).integers(m, size=(n, m))])
    x = na[k].sum(1) / np.maximum(da[k].sum(1), 1e-9) - HALF * np_[k].sum(1) / np.maximum(dp[k].sum(1), 1e-9)
    lo, hi = np.percentile(x[1:], [2.5, 97.5])
    return x[0], x[0] - (x[0] - lo) * wide, x[0] + (hi - x[0]) * wide


def made_up(W, common, rng):
    """whales at the real places and times that go 1 m/s: this share of them on one way for the whole encounter of their recorder, the others anywhere"""
    out, last, way = [], {}, {}
    for w in sorted(W, key=lambda w: (w["ear"], w["h"])):
        if w["h"] - last.get(w["ear"], -99) > 6:
            way[w["ear"]] = rng.uniform(0, 2 * np.pi)
        last[w["ear"]] = w["h"]
        go = way[w["ear"]] if rng.random() < common else rng.uniform(0, 2 * np.pi)
        out.append(w | {"turn": np.degrees(np.sin(go - np.radians(w["b"])) / w["d"]) * 60 + rng.normal() * w["e"]})
    return out


def power(W, n=200):
    index = {id(w): i for i, w in enumerate(sorted(W, key=lambda w: (w["ear"], w["h"])))}
    A, P = split(W)[0], S.pairs(W)
    ia, ip = ([(index[id(a)], index[id(b)]) for a, b in X] for X in (A, P))
    for common in (0, 0.3, 0.45, 0.6, 0.75):
        rng, got = np.random.default_rng(2), []
        for i in range(n):
            V = made_up(W, common, rng)
            a, p = ([(V[j], V[k]) for j, k in X] for X in (ia, ip))
            m, lo, hi, _ = S.answer(*S.parts(a, S.stretches(a)), 400, i)
            t = S.answer(*S.parts(p, S.stretches(p)), 10)[0]
            got.append((m, lo > 0, against_half(a, p, 400, i)[2] < 0, t))
        g = np.array(got, float)
        print(f"{common:.0%} of the whales on one way that lasts: together {g[:, 3].mean():+.2f}, other whales later {g[:, 0].mean():+.2f} | LASTS in {g[:, 1].mean():.0%}, LESS THAN HALF in {g[:, 2].mean():.0%}", flush=True)
    rng, got = np.random.default_rng(3), []
    for i in range(n):                                        # together on one way, but each recording has a way of its own
        V, way = made_up(W, 0, rng), {}
        for v in V:
            go = way.setdefault((v["ear"], v["rec"]), rng.uniform(0, 2 * np.pi))
            if rng.random() < 0.6:
                v["turn"] = np.degrees(np.sin(go - np.radians(v["b"])) / v["d"]) * 60 + rng.normal() * v["e"]
        a, p = ([(V[j], V[k]) for j, k in X] for X in (ia, ip))
        m, lo, hi, _ = S.answer(*S.parts(a, S.stretches(a)), 400, i)
        t = S.answer(*S.parts(p, S.stretches(p)), 10)[0]
        got.append((m, lo > 0, against_half(a, p, 400, i)[2] < 0, t))
    g = np.array(got, float)
    print(f"60% on a way that changes from recording to recording: together {g[:, 3].mean():+.2f}, other whales later {g[:, 0].mean():+.2f} | LASTS in {g[:, 1].mean():.0%}, LESS THAN HALF in {g[:, 2].mean():.0%}")


def main(what, table, pool=None, known=None):
    W = everyone = read(table)
    if pool:
        old = {(r["place"], r["date"]) for r in csv.DictReader(open(known))}
        have = {(w["ear"], w["rec"], w["id"]) for w in W}
        everyone = W + [w for w in read(pool) if (w["ear"], w["rec"], w["id"]) not in have]
        W = [w for w in W if (w["place"], w["date"]) not in old]
    other, rest = split(W)
    P = S.pairs(W)
    if what == "count":
        for name, X in (("too far apart to be one whale", other), ("the others", rest), ("heard together", P)):
            worth = S.answer(*S.parts(X, S.stretches(X)), 10)[3] if len(X) > 1 else 0
            print(f"{name}: {len(X)} pairs of {len({id(w) for p in X for w in p})} whales on {len({a['date'] for a, _ in X})} dates, stretches worth {worth:.1f}" + "".join(f", {S.NAME[k]} {sum(a['place'] == k for a, _ in X)}" for k in S.NAME))
        return
    if what == "power":
        return power(W)
    if what == "score":
        num, den = S.parts(other, S.stretches(other)) if len(other) > 1 else (np.zeros(1), np.ones(1))
        if S.answer(num, den, 10)[3] < ENOUGH:
            return print("TOO FEW, not scored")
        m, lo = S.tell("other whales, 0.2 to 1.5 hours apart", other)
        S.tell("whales heard together", P)
        together = S.answer(*S.parts(P, S.stretches(P)), 10)[3] if len(P) > 1 else 0
        half = against_half(other, P) if together >= ENOUGH else (np.nan,) * 3                       # with too few heard together nothing is said about half
        s, none = S.strangers(other, everyone)
        p = float(np.mean(s >= num.sum() / den.sum()))
        print(f"  strangers {s.mean():+.2f}, as high as the real pairs in {p:.2%}, {none} pairs without one\n  less half of the likeness of whales heard together {half[0]:+.2f} ({half[1]:+.2f} to {half[2]:+.2f})")
        a, b = lo > 0 and p <= S.SURE, half[2] < 0
        print("  BY THE RULE:", "THE WAY LASTS BEYOND ONE WHALE" + (", BY LESS THAN HALF" if b else "") if a else "OTHER WHALES GO THEIR WAY BY LESS THAN HALF AS MUCH" if b else "OPEN")
        return
    S.tell("  pairs that can be one whale", rest)
    for speed in (1.5, 2.5, 3.0):
        S.tell(f"  too far apart at {speed} m/s", split(W, speed)[0])
    S.tell("  too far apart by the distance itself, not by the least one", split(W, least=False)[0])
    S.tell("  both distances sure", [p for p in other if p[0]["sure"] and p[1]["sure"]])
    S.tell("  both up to 4.6 km, as tested with ships", [p for p in other if max(p[0]["d"], p[1]["d"]) <= 4600])
    S.tell("  still too far apart if either distance is wrong by any amount", [p for p in other if sturdy(*p)])
    S.tell("  one whale if one of the distances is wrong enough", [p for p in other if not sturdy(*p)])
    for place in S.NAME:
        S.tell(f"  {S.NAME[place]}", [p for p in other if p[0]["place"] == place])
    for ear in sorted({p[0]["ear"] for p in other}):
        S.tell(f"  {ear}", [p for p in other if p[0]["ear"] == ear])
    S.tell("  60 degrees apart or more", [p for p in other if S.gap(*p) >= 60])
    S.tell("  more than 90 degrees apart, where a turning recorder gives less than 0", [p for p in other if S.gap(*p) > 90])
    for a, b in ((0.2, 0.5), (0.5, 1), (1, 1.5), (1.5, 2), (2, 3)):
        x, y = split(W, hours=(a, b))
        S.tell(f"  {a} to {b} hours, too far apart", x)
        S.tell(f"  {a} to {b} hours, can be one whale", y)
    for tide in (0.5, 1.0):
        S.tell(f"  {tide} of the tide taken off", other, tide=tide)
    for first in range(1, 8):
        S.tell(f"  calendar weeks, start {first}", other, first)
    num, den = S.parts(other, S.stretches(other))
    print("  without the heaviest stretch {:+.2f} ({:+.2f} to {:+.2f})".format(*S.answer(np.delete(num, den.argmax()), np.delete(den, den.argmax()))))
    print("  every pair counts alike {:+.2f}".format(num.sum() / den.sum()))


if __name__ == "__main__":
    main(*sys.argv[1:])
