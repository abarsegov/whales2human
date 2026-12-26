"""Both marks side by side, and what could still fool them. After the scores, no vote

    python3 together.py distances.csv    # together.txt"""
import contextlib
import io
import sys

import numpy as np

import other_whales as O
from marks import kind, marked
from other_whales import S

with contextlib.redirect_stdout(io.StringIO()):
    from attacks import both

W = S.read(sys.argv[1])
V = {(w["ear"], w["rec"], w["id"]): w for w in O.read(sys.argv[1])}
W = [V.get((w["ear"], w["rec"], w["id"]), w) for w in W]
D, n = marked(W)
alone = {}
for w in W:
    alone[w["ear"], w["rec"]] = alone.get((w["ear"], w["rec"]), 0) + 1


def place(a, b):
    """1 can be one whale by place, -1 cannot, 0 no distance"""
    if not (a["d"] and b["d"]):
        return 0
    return -1 if O.between(a, b) > O.SPEED * 3600 * abs(a["h"] - b["h"]) else 1


later = [(a, b) for a, b in S.later(W, O.HOURS) if a["rec"] != b["rec"]]
wide = [p for p in later if S.gap(*p) >= S.APART]
k, q = (np.array([f(*p) for p in wide]) for f in (lambda a, b: kind(D, n, a, b), place))
pick = lambda m: [p for p, x in zip(wide, m) if x]

print("-- both marks")
two = pick((k == -1) | ((q == -1) & (k != 1)))
S.tell("two whales by either mark, one whale by neither", two)
S.tell("two by place, spacing does not tell", pick((q == -1) & (k == 0)))
S.tell("two by place, one by spacing", pick((q == -1) & (k == 1)))
S.tell("one by spacing, and by place it can be", pick((q == 1) & (k == 1)))
own = pick((k == 1) & (q != -1))
s, none = S.strangers(two, W)
print(f"strangers for the first line {s.mean():+.2f}, {np.mean(s >= S.parts(two, S.stretches(two))[0].sum() / S.parts(two, S.stretches(two))[1].sum()):.2%} as high")
num, den = S.parts(two, S.stretches(two))
print("without the heaviest stretch {:+.2f} ({:+.2f} to {:+.2f})".format(*S.answer(np.delete(num, den.argmax()), np.delete(den, den.argmax()))[:3]))
one = [S.answer(np.delete(num, i), np.delete(den, i), 10)[0] for i in range(len(num))]
print(f"without any one stretch {min(one):+.2f} to {max(one):+.2f}, stretches above 0: {(num > 0).sum()} of {(num != 0).sum()}")
for a in S.NAME:
    S.tell(f"  {S.NAME[a]}", [p for p in two if p[0]["place"] == a])
for a, b in ((0.2, 0.5), (0.5, 1), (1, 1.5)):
    S.tell(f"  {a} to {b} hours", [p for p in two if a <= abs(p[0]["h"] - p[1]["h"]) < b])
for t in (0.5, 1.0):
    S.tell(f"  {t} of the tide taken off, both with a distance", [p for p in two if p[0]["d"] and p[1]["d"]], tide=t)

print("-- can one whale be read as two?")
for name, X in (("each alone in its recording, within 5 degrees and 0.5 hours", [p for p in S.later(W, (0.1, 0.5)) if p[0]["rec"] != p[1]["rec"] and S.gap(*p) <= 5 and all(alone[w["ear"], w["rec"]] == 1 for w in p)]),
                ("each alone in its recording, 12 degrees apart or more, can be one by place", [p for p, x in zip(wide, q) if x == 1 and all(alone[w["ear"], w["rec"]] == 1 for w in p)])):
    r = np.array([kind(D, n, *p) for p in X])
    print(f"{name}: one spacing {np.sum(r == 1)}, two {np.sum(r == -1)}, {np.sum(r == -1) / max(np.sum(r != 0), 1):.0%} two, neither {np.sum(r == 0)}")

print("-- a recorder that turns: less and more than 90 degrees apart added, 0 for a turn")
less, more = [p for p in two if S.gap(*p) < 90], [p for p in two if S.gap(*p) > 90]
S.tell("  less than 90 degrees apart", less)
S.tell("  more than 90 degrees apart", more)
print("  added {:+.2f} ({:+.2f} to {:+.2f})".format(*both(less, more)))
P = S.pairs(W)
print("  with whales heard together {:+.2f} ({:+.2f} to {:+.2f})".format(*both(less + [p for p in P if S.gap(*p) < 90], more + [p for p in P if S.gap(*p) > 90])))

print("-- one whale less two whales, from the same stretches")
half, O.HALF = O.HALF, 1.0
print("  {:+.2f} ({:+.2f} to {:+.2f})".format(*O.against_half(own, two)))
O.HALF = half
