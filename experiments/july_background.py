"""NJ-02. python -I july_background.py PATH_TO_NEAR_JOIN_CALLS_CSV PATH_TO_RAW_FLAC"""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import july_joins as nj

EXCLUDE = ((9.5, 12.6), (13.3, 15.1), (27.5, 29.8))


def background(c):
    withheld = np.zeros(len(c), bool)
    for a, b in EXCLUDE:
        withheld |= (a <= c[:, 0]) & (c[:, 0] <= b)
    return withheld


def possible(c):
    t, d = c[:, 0], c[:, 2]
    first = np.flatnonzero((-23 <= d) & (d < -20.5))
    last = np.flatnonzero((-20.5 <= d) & (d <= -17.5))
    delta = d[last] - d[first, None]
    i, j = np.where((1 <= delta) & (delta <= 3.5))
    x, y = first[i], last[j]
    return x, y, t[x], 1000*(t[y]-t[x])


def line(t, lag, offset=0):
    # Only evaluate pulse pairs that could meet the widest slope at the band limits.
    use = abs(lag-355-offset) <= 35+abs(t-20)+1.5+1e-8
    a, b = t[use]-20, lag[use]
    grid = np.arange(3200, 3901)/10+offset
    best = (1,)
    for si in range(-100, 101):
        slope = si/100
        error = abs((b - a*slope) - grid[:, None])
        mask = error <= 1.5+1e-8
        count = mask.sum(axis=1)
        k = np.flatnonzero(count == count.max())
        if count[k[0]] < -best[0]:
            continue
        total = (error[k]*mask[k]).sum(axis=1)
        win = np.argmin(total)
        best = min(best, (-int(count[k[win]]), round(float(total[win]), 8),
                          float(grid[k[win]]), slope))
    _, _, intercept, slope = best
    inliers = abs(lag-intercept-slope*(t-20)) <= 1.5+1e-8
    assert inliers.sum() == -best[0]
    return intercept, slope, inliers


def train(c):
    x, y, t, lag = possible(c[~background(c)])
    intercept, slope, inside = line(t, lag)
    assert np.unique(x[inside]).size == np.unique(y[inside]).size == inside.sum()
    n = int(inside.sum())
    span = np.ptp(t[inside]) if n else 0
    bins = np.unique(t[inside]//5)
    shifts = [i*100 for i in range(-6, 7) if i]
    controls = [int(line(t, lag, k)[2].sum()) for k in shifts]
    passed = n >= 8 and span >= 10 and len(bins) >= 4 and n > max(controls)
    print("fit %.2f ms at 20s, %+.3f ms/s" % (intercept, slope))
    print("pairs", n, "span-s %.3f" % span, "5s bins", len(bins), "support", passed)
    print("band shifts", " ".join(f"{k:+d}:{q}" for k, q in zip(shifts, controls)))
    print("inlier time:lag", " ".join(f"{s:.4f}:{g:.3f}" for s, g in zip(t[inside], lag[inside])))
    preds = []
    for b in bins:
        keep = t//5 != b
        r, u, _ = line(t[keep], lag[keep])
        preds.append(r + u*(np.array([10., 14., 29.])-20))
    if preds:
        print("drop each occupied fit bin, range at 10,14,29 s",
              " ".join("%.3f..%.3f" % (min(col), max(col)) for col in zip(*preds)))
    return intercept, slope, passed

def evaluate(c, target, calls, intercept, slope, supported):
    x, y, t, lag = possible(c)
    residual = lag - (intercept+slope*(t-20))
    hold = background(c)
    ok = hold[x] & hold[y]
    lookup = {}
    for a in {v for pair in target for v in pair}:
        d, marks = calls[a]
        seen = (abs(c[:, 0] - (marks[:, None]-nj.MIN)) <= .0006) & (abs(c[:, 2]-d) <= .3)
        assert np.all(seen.sum(axis=1) == 1)
        ids = np.where(seen)[1]
        assert np.all(hold[ids])
        lookup[a] = ids
    late = np.unique(np.concatenate([ids for a, ids in lookup.items() if calls[a][0] >= -20.5]))
    near_late = np.isin(y, late)
    # Compare to surrounding detections, even for a displaced control crossing a mask edge.
    def shifted(by):
        return int(np.count_nonzero(near_late & (abs(residual - by) <= 1.5+1e-8)))
    assert shifted(0) == (near_late & ok & (abs(residual) <= 1.5+1e-8)).sum()
    sham = [shifted(5*k) for k in range(-20, 21) if k]
    print("unique later-path clicks predicted", shifted(0), "/", len(late),
          "sham min/median/max", min(sham), np.median(sham), max(sham),
          "tying or beating", sum(q >= shifted(0) for q in sham), "/40")
    control = False
    for i, (a, b) in enumerate(target):
        u, v = sorted((a, b), key=lambda s: calls[s][0])
        early, late_ids = lookup[u], lookup[v]
        isearly, islate = np.isin(x, early), np.isin(y, late_ids)
        match = ok & (abs(residual) <= 1.5+1e-8)
        linked = match & isearly & islate
        number = int(linked.sum())
        passes = number >= max(3, .75*min(len(early), len(late_ids)))
        if not i:
            control = passes
        print("control" if not i else "join", a, b, "within", number,
              "tight", int((linked & (abs(residual) <= .75+1e-8)).sum()),
              "outside from early / to late", int((match & isearly & ~islate).sum()),
              int((match & islate & ~isearly).sum()), "qualifies", supported and control and passes)
        show = (match & (isearly | islate)) | (isearly & islate & (abs(residual) <= 5))
        for k in np.flatnonzero(show):
            print("  %.5f -> %.5f  lag %.3f  error %+.3f  sensors %.3f/%.3f" %
                  (t[k]+nj.MIN, c[y[k], 0]+nj.MIN, lag[k], residual[k], c[x[k], 2], c[y[k], 2]),
                  "inside" if isearly[k] and islate[k] else "outside",
                  "hit" if match[k] else "miss")


def main(csv_path, audio):
    pairs, calls = nj.inputs(csv_path)
    joins = [(s, t) for day, s, t, _ in pairs if day == nj.DAY
             and 2410 <= s < 2430 and .15 <= t-s < 1]
    assert len(joins) == 3
    c = nj.minute(audio)[1]
    evaluate(c, [nj.CONTROL]+joins, calls, *train(c))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
