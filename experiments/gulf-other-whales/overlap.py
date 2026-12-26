"""How much of the two tests had been asked before, by T-2311 and its second look? No vote, a correction

    python3 overlap.py distances.csv    # overlap.txt

T-2311 (../who/way.py, 23 December 2026) told whales apart by their pulses, 0.2 to 1.5 hours apart, on the same recorders. A pair counts as asked before
if both whales had a drift and a clear spacing there and way.py took them for two whales, from 0.5 ms as planned or from 0.3 ms as in its check."""
import contextlib
import io
import sys

import numpy as np

import other_whales as O
from marks import SEASONS, kind, marked
from other_whales import S

import way
import who

W = S.read(sys.argv[1])
D, n = marked(W)
old, asked, before = {}, {}, set()
for name, ear in SEASONS.items():
    d = way.load(name)
    r = who.relate(d)
    for gap in (0.5, 0.3):
        i, j, k = way.pick(d, way.strict([d], [r], gap)[0], who.EARLIER)
        asked[ear, gap] = {frozenset((a, b)) for a, b, x in zip(i, j, k) if x == -1}
    dates = {str(x).split(".")[-1][:len("20230101")] for x in d["rec"]}
    old[ear] = dates
print("pairs that T-2311 or its second look had taken for two whales, on these five recorders, any bearing:",
      ", ".join(f"{sum(len(asked[e, g]) for e in SEASONS.values())} from {g} ms" for g in (0.5, 0.3)))
with contextlib.redirect_stdout(io.StringIO()):
    later = [(a, b) for a, b in S.later(W, O.HOURS) if a["rec"] != b["rec"] and S.gap(a, b) >= S.APART]
V = O.read(sys.argv[1])
Dv, nv = marked(V)
sets = {"test 1, too far apart to be one whale": (O.split(V)[0], nv, Dv), "test 2, two whales by their pulses": ([p for p in later if kind(D, n, *p) == -1], n, D)}
for name, (P, m, E) in sets.items():
    for gap in (0.5, 0.3):
        seen = np.array([id(a) in m and id(b) in m and frozenset((m[id(a)], m[id(b)])) in asked[a["ear"], gap] for a, b in P])
        print(f"{name}: {seen.sum()} of {len(P)} pairs asked before, from {gap} ms")
    S.tell("  asked before (0.3 ms)", [p for p, x in zip(P, seen) if x])
    S.tell("  not asked before", [p for p, x in zip(P, seen) if not x])
    k = np.array([kind(E, m, a, b) for a, b in P])
    if name.startswith("test 1"):
        S.tell("  the pulses cannot say", [p for p, x in zip(P, k) if x == 0])
