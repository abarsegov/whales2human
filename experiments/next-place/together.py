"""Written after the score, no vote: all seasons together, and the error of the forecast place with every number taken from 2018-2019.

    python3 together.py"""
import numpy as np

import next_place as N

R = N.read(N.FIRST + N.TEST)
L, P = N.stretches(R), N.pairs(R)
X, u = N.cases(R, P, L)
N.say("another whale, all seasons, 2018-2019 chose the measure", X, u)
a, g, _ = N.parts(X, u)
signs = np.random.default_rng(3).choice([-1.0, 1.0], size=(200000, len(g)))
print(f"  stretches turned round at random reach as much in {(abs(signs @ g) >= abs(g.sum())).mean():.2%}")
r = N.drawn(R, P, L, 200)
print(f"  velocities of other days: {r.mean():+.2f}, 97.5% below {np.percentile(r, 97.5):+.2f}")

F, T = N.read(N.FIRST), N.read(N.TEST)
A, s = N.cases(F, N.pairs(F), N.stretches(F))
B, t = N.cases(T, N.pairs(T), N.stretches(T))
c, h, stays = N.parts(A, s)
on, w = h.sum() / c.sum(), A[:, 6:]
only = (w * A[:, :2] * A[:, 2:4]).sum() / (w * A[:, 2:4] ** 2).sum()
miss = {"the middle": B[:, :2], "the place alone": B[:, :2] - only * B[:, 2:4], "place and movement": B[:, :2] - stays * B[:, 2:4] - on * B[:, 4:6]}
q = {k: np.bincount(np.unique(t, return_inverse=True)[1], B[:, 6] * (v ** 2).sum(1)) for k, v in miss.items()}
n = np.bincount(np.unique(t, return_inverse=True)[1], B[:, 6])
print(f"numbers of 2018-2019: place alone {only:.2f}; with movement, stays {stays:.2f}, goes on {on:.2f}")
print("error in the test seasons, km: " + ", ".join(f"{k} {np.sqrt(v.sum() / n.sum()):.2f}" for k, v in q.items()))
k = np.random.default_rng(0).integers(len(n), size=(4000, len(n)))
gain = 1 - q["place and movement"][k].sum(1) / q["the place alone"][k].sum(1)
print(f"squared error taken away by the movement: {1 - q['place and movement'].sum() / q['the place alone'].sum():+.1%} ({np.percentile(gain, 2.5):+.1%} to {np.percentile(gain, 97.5):+.1%})")
