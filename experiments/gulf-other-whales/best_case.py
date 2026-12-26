"""How many pairs can a lot of one recording in six hours give? Counts only, nothing about which way anything moves

    python3 best_case.py distances.csv    # best-case.txt

@lemonleks hears new dates by lot, one recording in every six hours from June to November. Known dates are those on which our own search had found whales, and it had tried
the first 45 seconds of every hour. Here the known dates are heard again as thinly as that lot. New dates are poorer, so this is the best case, if they were as many and as rich."""
import collections
import sys

import numpy as np

import other_whales as O
from other_whales import S

W = S.read(sys.argv[1])
V = {(w["ear"], w["rec"], w["id"]): w for w in O.read(sys.argv[1])}
blocks = collections.defaultdict(set)
for w in W:
    blocks[w["ear"], w["date"], int(w["rec"][9:11]) // 6].add(w["rec"])


def worth(P):
    return S.answer(*S.parts(P, S.stretches(P)), 10)[3] if len(P) > 1 and sum(S.parts(P, S.stretches(P))[1]) > 0 else 0


for times in (1, 3, 18):
    rng, got = np.random.default_rng(1), []
    for _ in range(1 if times == 18 else 100):
        keep = set()
        for (ear, *_), r in blocks.items():
            r = sorted(r)
            for slot in rng.choice(18, times, replace=False):          # three recordings an hour, most of them without a whale
                if slot < len(r):
                    keep.add((ear, r[slot]))
        U = [w for w in W if (w["ear"], w["rec"]) in keep]
        P, L, F = S.pairs(U), S.later(U, S.LATER), O.split([V[k] for k in ((w["ear"], w["rec"], w["id"]) for w in U) if k in V])[0]
        got.append((len(U), worth(P), worth(L), len(F), worth(F)))
    g = np.median(np.array(got, float), 0)
    print(f"{times} of 18 recordings in six hours: {g[0]:.0f} whales | common course, needed {S.ENOUGH[0]}: {g[1]:.1f} | half a day later, needed {S.ENOUGH[1]}: {g[2]:.1f} | too far apart to be one, needed {O.ENOUGH}: {g[4]:.1f} from {g[3]:.0f} pairs")
