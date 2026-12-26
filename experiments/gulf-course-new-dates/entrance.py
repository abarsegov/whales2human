"""Does the method of test 2 see a tide that is known to be there? Whales at the entrance of the Gulf, already seen, no vote

    python3 entrance.py distances.csv"""
import sys

import numpy as np

import same_way as s

s.PLACE.clear()
s.PLACE.update({"2022": "entrance", "2023": "entrance", "2024": "entrance"})
s.NAME.clear()
s.NAME["entrance"] = "entrance"
W = s.read(sys.argv[1])
P = s.pairs(W)
print(f"{len(W)} whales at the entrance")
s.tell("heard together", P)
for lag in ((3, 26), (3, 75), (3, 400)):
    Q = s.later(W, lag)
    s.say(P, Q, "mix", name=f"{lag[0]} to {lag[1]} hours, any mixture of tide and steady current")
    h = np.array([abs(a["h"] - b["h"]) for a, b in Q])
    wave = np.cos(2 * np.pi * h / s.HOURS["M2"])
    unit = s.stretches(Q)
    print("    tide alone {:+.3f} ({:+.3f} to {:+.3f})".format(*s.answer(*s.parts(Q, unit, rho=wave))))
for a, b in ((0.2, 1), (1, 2), (2, 3), (3, 4.5), (4.5, 8), (8, 11), (11, 14), (14, 17), (17, 21), (21, 23.5), (23.5, 26)):
    s.tell(f"  {a} to {b} hours apart", s.later(W, (a, b)))
