"""Attacks on the score, thought of after it. No vote

    python3 attacks.py distances.csv    # attacks.txt"""
import sys

import numpy as np

import other_whales as O
from other_whales import S

W = O.read(sys.argv[1])
other, rest = O.split(W)
by = {}
for w in W:
    by.setdefault((w["ear"], w["rec"]), []).append(w)


def one(a, b):
    """can the two be one whale, by the limits of both distances? Any bearing"""
    return O.between(a, b) <= O.SPEED * 3600 * abs(a["h"] - b["h"])


def stands_in(a, b):
    """another whale of b's recording that can be a, heard at the same time as b for two minutes and 12 degrees away from it"""
    return any(c is not b and S.gap(b, c) >= S.APART and min(b["hi"], c["hi"]) - max(b["lo"], c["lo"]) >= S.TOGETHER and one(a, c) for c in by[b["ear"], b["rec"]])


def both(X, Y, n=4000, seed=5):
    """likeness of X plus that of Y, from the same stretches drawn again, widened. A turn of the recorder gives 0 for pairs less and more than 90 degrees apart, a common way more"""
    unit = S.stretches(X + Y)
    m = unit.max() + 1
    x, y = S.even(*S.parts(X, unit[:len(X)], n=m)), S.even(*S.parts(Y, unit[len(X):], n=m))
    wide = max(S.widen(z[1])[1] for z in (x, y))
    k = np.concatenate([np.arange(m)[None], np.random.default_rng(seed).integers(m, size=(n, m))])
    v = sum(z[0][k].sum(1) / np.maximum(z[1][k].sum(1), 1e-9) for z in (x, y))
    lo, hi = np.percentile(v[1:], [2.5, 97.5])
    return v[0], v[0] - (v[0] - lo) * wide, v[0] + (hi - v[0]) * wide


print("-- one whale taken for two because of a wrong distance")
S.tell("the first whale can be another one of the second recording, heard beside the second", [p for p in other if stands_in(*p)])
S.tell("the second whale can be another one of the first recording, heard beside the first", [p for p in other if stands_in(p[1], p[0])])
either = [p for p in other if stands_in(*p) or stands_in(p[1], p[0])]
S.tell("either of the two", either)
S.tell("neither", [p for p in other if not (stands_in(*p) or stands_in(p[1], p[0]))])
same = S.answer(*S.parts(rest, S.stretches(rest)), 10)[0]
mid = S.answer(*S.parts(other, S.stretches(other)), 10)[0]
print(f"share of our pairs that would have to be one whale to make all of it, if one whale is as alike as the rest ({same:+.2f}): {mid / same:.0%}, or as {0.45:+.2f}, the most in any part of the rest: {mid / 0.45:.0%}")
for wrong in (0.014, 0.05, 0.1):
    n = wrong / (1 - wrong) * len(rest)
    print(f"  if {wrong:.1%} of all pairs of one whale got such a wrong distance, and all of the rest are one whale, {n:.0f} of our {len(other)} pairs are, and the others have {(mid - n / len(other) * 0.45) / (1 - n / len(other)):+.2f}")

print("-- a recorder that turns")
near, far = [p for p in other if S.gap(*p) < 90], [p for p in other if S.gap(*p) > 90]
S.tell("less than 90 degrees apart", near)
S.tell("more than 90 degrees apart", far)
print("the two added, 0 for a turn: {:+.2f} ({:+.2f} to {:+.2f})".format(*both(near, far)))
P = S.pairs(W)
pn, pf = [p for p in P if S.gap(*p) < 90], [p for p in P if S.gap(*p) > 90]
print("  the same for whales heard together: {:+.2f} ({:+.2f} to {:+.2f})".format(*both(pn, pf)))
print("  the same for both kinds of pairs: {:+.2f} ({:+.2f} to {:+.2f})".format(*both(near + pn, far + pf)))

print("-- the older look, by which whale is ahead")
for name, X in (("too far apart to be one", other), ("can be one whale", rest)):
    for word, sign in (("ahead", 1), ("behind", -1)):
        S.tell(f"{name}, the later one is {word}", [(a, b) for a, b in X for u, v in [(a, b) if a["h"] < b["h"] else (b, a)] if np.sign((v["b"] - u["b"] + 180) % 360 - 180) * np.sign(u["turn"]) == sign])

print("-- how long does it last")
for a, b in ((0.2, 0.35), (0.35, 0.5), (0.5, 0.75), (0.75, 1.5)):
    S.tell(f"{a} to {b} hours, too far apart", O.split(W, hours=(a, b))[0])
print("hours between the two: middle {:.2f}, nine in ten up to {:.2f}".format(*np.percentile([abs(a["h"] - b["h"]) for a, b in other], [50, 90])))
print("kilometres between the two by their distances: middle {:.1f}, nine in ten from {:.1f}".format(*np.percentile([O.between(a, b, False) / 1000 for a, b in other], [50, 10])))
