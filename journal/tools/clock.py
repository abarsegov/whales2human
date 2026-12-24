"""Does a click train keep time like a machine? Needs numpy.

    python3 -I clock.py TIMES.csv       one train per line: click times in seconds, comma separated

A whale's intervals wander: put its own intervals in another order and the clicks stray from an even grid about as far or less.
A machine errs around a fixed grid, so its clicks stay much closer to it than its own intervals in random order would.
A train counts as a clock if it is closer than 99% of 200 random orders. Missed clicks are allowed: a gap counts as several cycles."""
import sys

import numpy as np


def even(t, r, orders=200):
    """period (s), distance of the clicks from the best even grid (s, sd), the same for random orders: middle and 1% point"""
    def off(u, k):
        A = np.c_[k, np.ones(len(k))]
        c = np.linalg.lstsq(A, u, rcond=None)[0]
        return c[0], (u - A @ c).std()
    g = np.diff(t)
    P = np.median(g[g < 1.5 * np.median(g)])
    for _ in range(5):
        m = np.maximum(np.round(g / P), 1)
        p, d = off(t, np.r_[0, np.cumsum(m)])
        if abs(p / P - 1) < 1e-6:
            break
        P = p
    q = [off(np.r_[0, np.cumsum(g[o])], np.r_[0, np.cumsum(m[o])])[1] for o in (r.permutation(len(g)) for _ in range(orders))]
    return p, d, np.median(q), np.quantile(q, .01)


if __name__ == "__main__":
    r = np.random.default_rng(1)
    print("clicks,period_s,off_ms,shuffled_ms,shuffled_1pc_ms,clock")
    for line in open(sys.argv[1]):
        t = np.array([float(x) for x in line.split(",") if x.strip()])
        if len(t) >= 25:
            p, d, m, lo = even(t, r)
            print(f"{len(t)},{p:.4f},{d * 1e3:.1f},{m * 1e3:.1f},{lo * 1e3:.1f},{int(d < lo)}")
