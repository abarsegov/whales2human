"""Would a recorder that turns be told from a common way by adding the pairs less and more than 90 degrees apart? Made-up turns, no vote

    python3 turns.py distances.csv    # turns.txt, some minutes

Each whale gets the drift of a whale of the same recorder three days away or more, so nobody shares anything. Then every recording turns by an amount of its own,
or the recorder keeps one sense for an encounter, by so much that the pairs together are about as alike as the real ones."""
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
W = sorted((V.get((w["ear"], w["rec"], w["id"]), w) for w in W), key=lambda w: (w["ear"], w["h"]))
D, n = marked(W)
index = {id(w): i for i, w in enumerate(W)}
two = []
for a, b in S.later(W, O.HOURS):
    if a["rec"] != b["rec"] and S.gap(a, b) >= S.APART:
        k = kind(D, n, a, b)
        far = bool(a["d"] and b["d"]) and O.between(a, b) > O.SPEED * 3600 * abs(a["h"] - b["h"])
        if k == -1 or far and k != 1:
            two.append((index[id(a)], index[id(b)]))
two = np.array(two)
gap = np.array([S.gap(W[a], W[b]) for a, b in two])
ear, day, turn, h, e = (np.array([w[k] for w in W]) for k in ("ear", "day", "turn", "h", "e"))
pool = [np.flatnonzero((ear == ear[i]) & (abs(day - day[i]) >= S.FAR)) for i in range(len(W))]
visit = np.cumsum(np.r_[True, (ear[1:] != ear[:-1]) | (np.diff(h) > 6)]) - 1

real = [(W[a], W[b]) for a, b in two]
x = both([p for p, g in zip(real, gap) if g < 90], [p for p, g in zip(real, gap) if g > 90])
print(f"real whales: {len(two)} pairs, the two parts added {x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f})")
print(f"middle size of a drift {np.median(abs(turn)):.2f}, root mean square {np.sqrt(np.mean(turn ** 2)):.2f} degrees a minute")
for size in (0, 0.2, 0.4, 0.6, 0.9, 1.3):
    rng, got = np.random.default_rng(6), []
    own = np.sqrt(max(1 - size ** 2 / np.mean(turn ** 2), 0))                # what was heard has the turn in it already (../turn-once)
    for i in range(200):
        t = own * np.array([turn[rng.choice(p)] for p in pool]) + (rng.normal(size=visit.max() + 1) * size)[visit]
        U = [w | {"turn": v} for w, v in zip(W, t)]
        P = [(U[a], U[b]) for a, b in two]
        s = S.answer(*S.parts(P, S.stretches(P)), 10)[0]
        y = both([p for p, g in zip(P, gap) if g < 90], [p for p, g in zip(P, gap) if g > 90], 400, i)
        got.append((s, y[0], y[1] > 0, y[0] >= x[0]))
    g = np.array(got, float)
    print(f"each visit turns by {size} degrees a minute, own part x{own:.2f}: likeness {g[:, 0].mean():+.2f}, added {g[:, 1].mean():+.2f}, above 0 in {g[:, 2].mean():.1%}, as high as the real pairs in {g[:, 3].mean():.1%}; "
          f"likeness and the sum both as high in {np.mean((g[:, 0] >= 0.23) & (g[:, 3] == 1)):.1%}", flush=True)
