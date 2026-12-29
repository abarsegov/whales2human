"""Post-score diagnostics fixed in challenge-plan.md. No rule selection."""
import math
import sys
from itertools import combinations, product
import numpy as np

from fl65_recount import recount
from model import errors, evaluate, forecast
from roster import build


def alternatives(z, cells, size):
    if size <= 10000:
        choices = [list(combinations(idx, int(z[idx].sum()))) for idx in cells]
        for assignment in product(*choices):
            alt = np.zeros_like(z)
            for ones in assignment:
                if ones:
                    alt[list(ones)] = 1
            yield alt
    else:
        rng = np.random.default_rng(6503)
        yield z.copy()
        for _ in range(999):
            alt = z.copy()
            for idx in cells:
                alt[idx] = rng.permutation(z[idx])
            yield alt


def main(args):
    rows = build(args, outcomes=True)
    d, g, tag, z, x, y = [np.asarray([getattr(r, k) for r in rows])
                         for k in ("date", "block", "tag", "other", "x", "y")]
    ycol = y[:, None]
    design = np.column_stack((x, z))
    p = forecast(x, ycol, d, g)[:, 0]
    q = forecast(design, ycol, d, g)[:, 0]
    alt = recount(args)
    assert set(alt) == {(r.tag, r.t) for r in rows}
    for i, r in enumerate(rows):
        uid, block, xx, zz, yy, a, b, clean = alt[r.tag, r.t]
        assert (uid, block, zz, clean) == (r.uid, r.block, r.other, r.clean)
        assert np.allclose(xx, r.x, rtol=0, atol=1e-8) and abs(yy - r.y) <= 1e-8
        assert abs(p[i] - a) <= 1e-7 and abs(q[i] - b) <= 1e-7
    print("independent features, responses, groups and both predictions matched", len(alt))
    ea, eb = np.abs(y - p), np.abs(y - q)
    dates = sorted(set(d))
    w = np.array([1 / (len(dates) * sum(d == v)) for v in d])
    delta = ea - eb
    print("date | reduction in MAE (m) after own, after non-wearer")
    for date in dates:
        print(date, *(f"{delta[(d==date)&(z==k)].mean():.6f}"
                      if np.any((d==date)&(z==k)) else "NA" for k in (0, 1)))
    print("label | equal-date MAE zero base full, signed prediction shift, contribution to overall reduction")
    for k in (0, 1):
        mask = z == k
        def avg(a):
            return np.mean([np.mean(a[mask & (d == date)]) for date in sorted(set(d[mask]))])
        print(k, *(f"{avg(a):.6f}" for a in (abs(y), ea, eb, q - p)),
              f"{w[mask] @ delta[mask]:.6f}")
    print("overall reduction", f"{w @ delta:.6f}")

    def fixed(keep):
        a, b = [np.mean([v[keep & (d == date)].mean() for date in sorted(set(d[keep]))])
                for v in (ea, eb)]
        return 1 - b / a

    def refit(keep):
        return evaluate(x, z, ycol, d, g, keep)[0]

    print("block | added coefficient m | without this block fixed and refitted gain")
    for block in sorted(set(g)):
        fit = g != block
        # A unit change to the raw indicator, with training data untouched.
        flipped = design.copy()
        flipped[~fit, -1] += 1
        diff = forecast(flipped, ycol, d, g)[~fit, 0] - q[~fit]
        assert np.ptp(diff) < 1e-9
        print(block, f"{diff.mean():.6f} {fixed(fit):.8f} {refit(fit):.8f}")
    ids = np.arange(len(d))
    gains = np.array([refit(ids != i) for i in ids])
    print("one-decision refits min max nonpositive below .05",
          f"{gains.min():.8f} {gains.max():.8f}", sum(gains <= 0), sum(gains < .05))
    best = int(np.argmax(w * delta))
    print("largest contribution m, deletion gain fixed and refit",
          f"{w[best]*delta[best]:.6f} {fixed(ids != best):.8f} {gains[best]:.8f}")
    cells = [np.flatnonzero((tag == t) & (x[:, -1] == k))
             for t in sorted(set(tag)) for k in (0, 1)]
    cells = [idx for idx in cells if len(idx)]
    size = math.prod(math.comb(len(idx), int(sum(z[idx]))) for idx in cells)
    movable = np.zeros(len(d), dtype=bool)
    for idx in cells:
        if len(set(z[idx])) == 2:
            movable[idx] = True
    print("assignments", size, "movable", sum(movable), "dates", len(set(d[movable])),
          "March 2", sum(movable & (d == "2015-03-02")))
    actual = fixed(ids >= 0)
    count = hits = 0
    for a in alternatives(z, cells, size):
        assert all(a[ix].sum() == z[ix].sum() for ix in cells)
        pred = forecast(np.column_stack((x, a)), ycol, d, g)
        gain = 1 - errors(ycol, pred, d).mean() / (w @ ea)
        hits += int(gain >= actual - 1e-12)
        count += 1
    assert count == (size if size <= 10000 else 1000)
    print("at least observed, including original", hits, count, f"{hits/count:.6f}")


if __name__ == "__main__":
    main(sys.argv[1:])
