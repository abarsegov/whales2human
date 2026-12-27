"""How often does following a whale by its bearing over a pause end on another whale? Asked of the development year, where nothing is closed.

    python3 mixup.py WORK        WORK of 2021, as made by together.py track

Out of a stretch in which a whale is heard without a hole of 90 s a pause of 6 to 20 minutes is cut. The piece after it must come back to the piece before it. All other whales of the hour
stay as they are. A whale moves on in a real pause much as in a false one, but at the surface it may turn. So this is a lower limit."""
import pickle
import sys
from collections import Counter
from pathlib import Path

import numpy as np

import next_dive as N

if __name__ == "__main__":
    r = pickle.load(open(Path(sys.argv[1]) / "together.pkl", "rb"))
    parts = N.pieces(r)
    whales = N.follow(parts)
    rng, seen = np.random.default_rng(1), {}
    long = []
    for n, w in enumerate(whales):
        cut = np.flatnonzero(np.diff(w[:, 0]) > 90) + 1
        long += [(n, q) for q in np.split(w, cut) if np.ptp(q[:, 0]) >= 1500]
    print(f"{len(whales)} whales followed, {len(long)} stretches of 25 minutes or more without a hole")
    for pause in (360, 600, 900, 1200):
        got = Counter()
        for n, q in long:
            for _ in range(4):
                a = rng.uniform(q[0, 0] + 300, q[-1, 0] - 300 - pause) if np.ptp(q[:, 0]) > pause + 600 else None
                if a is None:
                    continue
                before, after = q[q[:, 0] < a], q[q[:, 0] > a + pause]
                if min(len(before), len(after)) < 8:
                    continue
                rest = [p for m, w in enumerate(whales) if m != n for p in np.split(w, np.flatnonzero(np.diff(w[:, 0]) > 90) + 1) if p[-1, 0] > a - 5400 and p[0, 0] < a + pause + 3600]
                heard = sum(p[-1, 0] > a - 1800 and p[0, 0] < a + pause and abs(float(N.turn(np.median(p[:, 1]) - np.median(before[:, 1])))) >= N.APART for p in rest) > 0
                out = N.follow(sorted([before, after] + rest, key=lambda p: p[0, 0]))
                i = next(k for k, w in enumerate(out) if (w[:, None] == before[-1]).all(2).any())
                j = next(k for k, w in enumerate(out) if (w[:, None] == after[0]).all(2).any())
                late = [p for p in rest if p[0, 0] > a and any((w[:, None] == p[0]).all(2).any() for w in out[i:i + 1])]
                got["others heard" if heard else "alone", "itself" if i == j else "another whale taken for it" if late else "lost"] += 1
        for who in ("others heard", "alone"):
            t = sum(v for (h, _), v in got.items() if h == who)
            print(f"pause {pause / 60:.0f} min, {who:12s}: {t} cuts, " + ", ".join(f"{k} {got[who, k] / max(t, 1):.1%}" for k in ("itself", "lost", "another whale taken for it")), flush=True)
