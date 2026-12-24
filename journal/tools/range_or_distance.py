"""Does the likeness of the hunting depth belong to the distance between two whales, or to the difference of their ranges from the recorder?

An error of depth that grows with range would make whales at one range look alike, wherever they are. Exploratory, all seasons were seen before.

    python3 range_or_distance.py REPOSITORY          a checkout of main with experiments/depth-by-distance
    python3 range_or_distance.py REPOSITORY plant    made-up depths with nothing but such an error: what would the comparison show?"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(sys.argv[1]) / "experiments" / "depth-by-distance"))
import distance as D

SEASONS = {"Blake Escarpment 2018-2020": ("ble384", "ble705"), "Blake Escarpment 2017-2018": ("ble508", "ble501"), "Savannah and Wilmington": D.SEASONS["test"][2:]}
KM = (0, 0.8, 1.2, 1.6, 2, 2.5, 3, 20)                  # distance between two whales
UNLIKE = 0.5                                            # km between their ranges
REPS = 4000


def sums(season, strangers):
    """products, squares, weight and number of pairs by distance and by range alike or not, in every draw of days. The first draw is the data"""
    P = D.Pairs(season)
    d = P.W.strangers(P.W.plain()) if strangers else P.W.plain()
    n, rng = P.day.max() + 1, np.random.default_rng(1)
    draw = np.vstack([np.ones(n), [np.bincount(rng.integers(n, size=n), minlength=n) for _ in range(REPS)]])
    seen = np.isfinite(d[P.i]) & np.isfinite(d[P.j])
    out = np.zeros((len(KM) - 1, 2, 4, REPS + 1))
    for a in range(len(KM) - 1):
        for k in (0, 1):
            m = seen & (P.apart >= KM[a]) & (P.apart < KM[a + 1]) & ((P.unlike >= UNLIKE) == bool(k))
            for e, v in enumerate((d[P.i] * d[P.j], (d[P.i] ** 2 + d[P.j] ** 2) / 2, np.ones(len(P.i)))):
                out[a, k, e] = draw @ np.bincount(P.day[m], P.w[m] * v[m], n)
            out[a, k, 3] = m.sum()
    return out


def held(c, near, far):
    """likeness in one class less likeness in the other, the third thing held equal by weighting its classes alike"""
    a, b = c[near], c[far]
    w = a[:, 2] * b[:, 2] / (a[:, 2] + b[:, 2] + 1e-12)
    return ((a[:, 0] / (a[:, 1] + 1e-12) - b[:, 0] / (b[:, 1] + 1e-12)) * w).sum(0) / (w.sum(0) + 1e-12)


def planted(n=200):
    """an error of every day that grows with range, and an error of every recording alike within about 500 m of range. No common depth of the whales"""
    rng = np.random.default_rng(3)
    pairs = [D.Pairs(s) for s in SEASONS]

    def grows(W, share):
        day, r = np.unique(W.day, return_inverse=True)[1], (W.r - W.r.mean()) / W.r.std()
        return np.sqrt(share) * rng.normal(size=day.max() + 1)[day] * r + np.sqrt(1 - share) * rng.normal(size=len(r))

    def alike(W, share):
        d = np.zeros(len(W.r))
        for f in dict.fromkeys(W.file):
            k = np.flatnonzero(W.file == f)
            C = share * np.exp(-((W.r[k][:, None] - W.r[k]) / 500) ** 2) + (1 - share + 1e-6) * np.eye(len(k))
            d[k] = np.linalg.cholesky(C) @ rng.normal(size=len(k))
        return d

    for say, make in (("grows with range, new every day", grows), ("alike within about 500 m of range, new in every recording", alike)):
        for share in (0.5, 0.8):
            got = []
            for _ in range(n):
                c = np.zeros((len(KM) - 1, 2, 3, 1))
                for P in pairs:
                    d = make(P.W, share)
                    a, k = np.digitize(P.apart, KM[1:-1]), (P.unlike >= UNLIKE).astype(int)
                    for e, v in enumerate((d[P.i] * d[P.j], (d[P.i] ** 2 + d[P.j] ** 2) / 2, np.ones(len(P.i)))):
                        np.add.at(c[:, :, e, 0], (a, k), P.w * v)
                got.append((held(np.concatenate([c[:, 0], c[:, 1]]), slice(0, len(c)), slice(len(c), None))[0], c[:, :, 0].sum() / c[:, :, 1].sum()))
            x, y = np.array(got).T
            print(f"error that {say}, {share:.0%} of the spread: likeness of all pairs {np.median(y):+.2f}, ranges alike less not alike {np.median(x):+.2f} ({np.percentile(x, 2.5):+.2f} to {np.percentile(x, 97.5):+.2f})")


def text(v):
    return f"{v[0]:+.2f} ({np.percentile(v[1:], 2.5):+.2f} to {np.percentile(v[1:], 97.5):+.2f})"


if __name__ == "__main__":
    D.SEASONS.update(SEASONS)
    if sys.argv[2:] == ["plant"]:
        sys.exit(planted())
    for strangers in (False, True):
        C = {s: sums(s, strangers) for s in SEASONS}
        C["all together"] = sum(C.values())
        print("less other whales at the same spot" if strangers else "depth as it is")
        for s, c in C.items():
            alike, unlike = c[:, 0], c[:, 1]
            by_range = held(np.concatenate([alike, unlike]), slice(0, len(alike)), slice(len(alike), None))
            groups = np.stack([c[:4].sum(0), c[5:].sum(0)])                      # under 2 km, over 2.5 km; by range class
            by_km = held(np.concatenate([groups[0], groups[1]]), slice(0, 2), slice(2, None))
            n = c[:, :, 3, 0].sum(0)
            print(f"  {s} ({n[0]:.0f} pairs with ranges under 500 m apart, {n[1]:.0f} others)")
            print(f"      ranges alike less ranges not alike, at equal distance: {text(by_range)}")
            if c[5:, :, 3, 0].sum() >= 50:
                print(f"      under 2 km less over 2.5 km apart, at equal likeness of ranges: {text(by_km)}")
