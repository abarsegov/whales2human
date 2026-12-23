"""Does the click pace of hunting whales foretell how many are heard in the next three hours?    python3 leaving.py hours.csv development|test [--count | --plant]

Each station-hour with whales: log(1 + whales heard in an hour, mean of the next three hours) on the mean pace of this hour, with the count of this hour, of the
hour before and of the two before that, noise, loudness, time of day and deployment held. A minus sign: fewer whales after slow clicks.
Backward: the same with time turned round, the three hours before given this hour and the next three. If the slow pace only goes with small or short visits,
both are alike. Blocks of two days of one station are drawn with replacement.  --plant: the paces are shuffled within each deployment, then a part of
what the counts leave open is added, so that the true value is known."""
import csv
import sys

import numpy as np

REPS = 4000


def read(path, part):
    out = []
    r = [q for q in csv.DictReader(open(path)) if (q["season"] == "2018-2019") == (part == "development")]
    for u in sorted({(q["season"], q["station"], q["recorder"]) for q in r}):
        x = np.array([[float(q[k]) for k in ("hour", "count", "pace", "noise", "loudness")] for q in r if (q["season"], q["station"], q["recorder"]) == u])
        lo = int(x[0, 0]) - 12
        n = np.zeros(int(x[-1, 0]) - lo + 13)
        n[x[:, 0].astype(int) - lo] = x[:, 1]
        for h, c, *z in x[(x[:, 0] >= x[0, 0] + 12) & (x[:, 0] <= x[-1, 0] - 12)]:
            k = int(h) - lo
            out.append(("/".join(u), h, c, *z, n[k - 1], n[k - 3:k - 1].mean(), n[k - 3:k].mean(), n[k + 1], n[k + 2:k + 4].mean(), n[k + 1:k + 4].mean()))
    unit = np.array([o[0] for o in out])
    X = dict(zip("hour count pace noise loudness b1 b2 before a1 a2 after".split(), np.array([o[1:] for o in out]).T))
    block = np.unique([f"{u}{h // 48}" for u, h in zip(unit, X["hour"])], return_inverse=True)[1]
    return unit, X, block


def design(unit, X, ahead):
    h, l = X["hour"] * np.pi / 12, np.log1p
    near, far = ("b1", "b2") if ahead else ("a1", "a2")
    A = np.c_[(unit[:, None] == np.unique(unit)).astype(float), np.sin(h), np.cos(h), l(X["count"]), l(X[near]), l(X[far]), X["noise"], X["loudness"]]
    return A, l(X["after" if ahead else "before"])


def slope(A, y, z, block, reps):
    """least squares, last coefficient, for the data and for every draw of blocks"""
    B, total = np.c_[A, z], block.max() + 1
    order = np.argsort(block)
    cut = np.searchsorted(block[order], np.arange(total))
    G, g = (np.add.reduceat(v[order], cut) for v in (B[:, :, None] * B[:, None], B * y[:, None]))
    n = np.random.default_rng(0).multinomial(total, np.full(total, 1 / total), size=reps).astype(float)
    n[0] = 1
    M, m = np.tensordot(n, G, 1), n @ g
    return np.linalg.solve(M + 1e-9 * np.eye(M.shape[1]), m[:, :, None])[:, -1, 0]


def show(name, v):
    print(f"  {name:34s}{v[0]:+.3f} ({np.percentile(v[1:], 2.5):+.3f} to {np.percentile(v[1:], 97.5):+.3f})")


if __name__ == "__main__":
    unit, X, block = read(*sys.argv[1:3])
    print(sys.argv[2], "·", len(unit), "station-hours with whales,", block.max() + 1, "blocks of two days")
    if "--count" in sys.argv:
        for u in np.unique(unit):
            print(f"  {u:30s} {(unit == u).sum()}")
    elif "--plant" in sys.argv:
        (A, y), (B, w) = design(unit, X, True), design(unit, X, False)
        rest = y - A @ np.linalg.lstsq(A, y, rcond=None)[0]
        for size in (0, -.03, -.06):
            hit = []
            for seed in range(100):
                rng = np.random.default_rng(seed)
                z = X["pace"].copy()
                for u in np.unique(unit):
                    z[unit == u] = rng.permutation(z[unit == u])
                later = y + size * z                                              # the counts of later hours fall with a pace that is chance
                f, b = slope(A, later, z, block, 1000), slope(B, w, z, block, 1000)
                hit.append((f[0], np.percentile(f[1:], 97.5) < 0, (f - b)[0], np.percentile((f - b)[1:], 97.5) < 0))
            m = np.mean(hit, 0)
            print(f"  planted {size:+.2f}: forward {m[0]:+.3f}, below 0 in {m[1]:.0%}; forward less backward {m[2]:+.3f}, below 0 in {m[3]:.0%} of 100 runs")
    else:
        f, b = (slope(*design(unit, X, d), X["pace"], block, REPS) for d in (True, False))
        show("next three hours", f)
        show("three hours before", b)
        show("forward less backward", f - b)
