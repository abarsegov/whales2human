"""Is a stop easier to notice once another whale has stopped, because its stray clicks are gone? Beams without a whale, as far from the whale that stops as the listener is, on its other side.

    python3 empty_beams.py WORK

Clicks there in five minutes before and after the stop, and how often a listener would have counted as silent with them."""
import sys

import numpy as np

import after_silence as A

SPANS = ((-600, -300), (-300, 0), (1, 301), (300, 600))                      # s from the stop


def beam(q, way, lo, hi):
    c = [q.s.one(k) for k in range(np.searchsorted(q.at, lo - 300), np.searchsorted(q.at, hi))]
    c = np.concatenate(c) if c else np.zeros((0, 2))
    c = c[(c[:, 0] >= lo) & (c[:, 0] < hi)]
    t = np.sort(c[abs(q.N.turn(c[:, 1] - way)) < q.N.BEAM, 0]) if len(c) else c[:, 0]
    return int(np.r_[True, np.diff(t) > 0.12].sum()) if len(t) else 0


def main(work):
    q, rows = A.Whales(work), []
    near = lambda e, much: [m for m, (x, _) in enumerate(q.w) if x[0] - much <= e <= x[-1] + much]                 # noqa: E731
    for n in range(len(q.w)):
        for e in q.stops(n):
            if q.covered(e - 900, e + 900) < 0.95:
                continue
            for m in near(e, 60):
                d = float(q.N.turn(q.way(m, e) - q.way(n, e)))
                if m == n or abs(d) < A.APART or not q.clicks(m, e):
                    continue
                way = q.way(n, e) - d
                if all(abs(q.N.turn(way - q.way(z, e))) >= A.APART for z in near(e, 900)):
                    limit = A.DROP * len(q.times(m, e - A.STEADY, e)) / A.STEADY * A.QUIET
                    rows.append((abs(d), limit, *(beam(q, way, e + a, e + b) for a, b in SPANS)))
    r = np.array(rows, float)
    for lo, hi in ((8, 20), (20, 45), (45, 181)):
        m = (r[:, 0] >= lo) & (r[:, 0] < hi)
        if m.sum() >= 5:
            print(f"{lo} to {min(hi, 180)} degrees, {m.sum()} beams. Middle number of clicks {np.median(r[m, 2:], axis=0).astype(int).tolist()}. Quiet enough "
                  + ", ".join(f"{(r[m, k + 2] < r[m, 1]).mean():.0%}" for k in range(4)) + " (10 to 5 min before, 5 to 0 before, 0 to 5 after, 5 to 10 after)")


if __name__ == "__main__":
    main(sys.argv[1])
