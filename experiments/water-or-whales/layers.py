"""Does the water get stronger towards the whales? And two smaller questions from @sergey-nechaev on 2024.

    python3 layers.py TABLE.csv.gz CURRENT

The meter reaches from 610 to 1,240 m, the whales with an echo are 275 to 700 m deep. So: speed of the hourly current in layers, and how alike two layers are."""
import sys

import numpy as np

import beyond as B
import water


def main(table, folder):
    S = {}
    for a, b in ((620, 700), (700, 800), (800, 900), (900, 1000), (1000, 1100), (1100, 1200), (620, 800), (700, 1100)):
        water.TOP, water.BOTTOM = float(a), float(b)
        S[a, b] = water.current(folder)
    hours = sorted(set.intersection(*(set(s) for s in S.values())))
    V = {k: np.array([s[h] for h in hours]) for k, s in S.items()}
    print(f"{len(hours)} hours of 2024. Speed in m/s: middle, one of ten hours above. Likeness with the layer 620 to 700 m (1 is the same water)")
    for k, v in V.items():
        q, w = np.hypot(*v.T), V[620, 700]
        print(f"  {k[0]:5d} to {k[1]:5d} m  {np.median(q):.3f}  {np.percentile(q, 90):.3f}   {np.sum(v * w) / np.sqrt(np.sum(v ** 2) * np.sum(w ** 2)):.2f}")
    r, run = B.pairs([table], folder)
    c, ba, ea, da, bb, eb, db, u, v, na, nb, *_ = r.T
    y = B.rest(c, da, db, ea, eb, 0 * ba, 0 * bb)[-1]
    N = np.bincount(run, y)
    s = np.random.default_rng(1).choice([-1, 1], (200000, len(N)))
    print(f"Clayoquot Slope, 2024: whole runs of dates turned round or not at random reach the likeness in {(s @ N >= N.sum() - 1e-9).mean():.2%}, {len(N)} runs")


if __name__ == "__main__":
    main(*sys.argv[1:3])
