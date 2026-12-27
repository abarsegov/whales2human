"""SCX-03. The endpoint check uses all midpoint bearings."""
import csv
import gzip

import numpy as np

from scx_rosters import influence
from size_contrast import ROOT, Tracks, panel, reference


def pr_check(t, mask, rng, expected):
    # Match the sequence of random draws in behind.py including sign draws.
    dates, ab = t.units([mask])
    n = len(dates)
    samples = ab[rng.integers(n, size=(4000, n))].sum(axis=1)
    lo, hi = np.percentile(samples[:, 0] / samples[:, 1], [2.5, 97.5])
    signs = rng.choice([-1., 1.], (20000, n))
    tail = np.mean(signs @ ab[:, 0] >= ab[:, 0].sum()-1e-9)
    print(f"  PR seed 6 interval=[{lo:+.6f},{hi:+.6f}] sign_tail={tail:.6f}")
    assert (round(lo, 2), round(hi, 2)) == expected


def behind():
    t, ref = Tracks("sideways"), reference()
    with gzip.open(ROOT / "two-ends" / "ends.csv.gz", "rt", newline="") as stream:
        ends = list(csv.DictReader(stream))
    e = [ends[i] for i in t.id]
    for r, s in zip(t.rows, e):
        assert (r["deployment"], r["file"]) == (s["deployment"], s["file"])

    def bearing(k):
        return np.arctan2([float(r["y"+k]) for r in e], [float(r["x"+k]) for r in e])

    def angle(delta):
        return np.rad2deg(np.arctan2(np.sin(delta), np.cos(delta)))

    start, end = bearing("0"), bearing("1")
    agree = np.mean(np.sign(angle(end-start)) == np.sign(t.raw))
    assert round(agree, 2) == .88
    print(f"sideways sign agreement={agree:.6f}")
    turn = angle(start[t.j]-end[t.i]) * np.sign(t.raw[t.i])
    ahead = t.other & (turn > 5) & (turn < 90)
    wide = t.other & (turn < -5) & (turn > -90)
    narrow = t.other & (turn < -12) & (turn > -90)
    rng = np.random.default_rng(6)
    for key, m, counts, score, bounds in (
        ("ahead5", ahead, (412, 275, 35), .36, (.16, .55)),
        ("behind5", wide, (291, 197, 27), .26, (0., .44)),
        ("behind12", narrow, (252, 177, 25), .19, (-.15, .41)),
    ):
        v = t.check(m, ref, "sideways_"+key)
        assert v[:3] == counts and round(v[3], 2) == score
        pr_check(t, m, rng, bounds)
        if key.startswith("behind"):
            d = panel(t, [m])
            panel(t, [m], runs=True)
            influence(t, [m], d)

    assert np.all(~narrow | wide)
    fringe = wide & ~narrow
    f = fringe[wide]
    original = t.terms(wide)
    totals = original.sum(axis=0)
    removed = original[f].sum(axis=0)
    remaining = original[~f].sum(axis=0)
    np.testing.assert_allclose(totals, removed + remaining)
    share = removed / totals
    w, fixed, new = t.point(wide)[3], remaining[0]/remaining[1], t.point(narrow)[3]
    a, b = set(t.j[fringe]), set(t.j[narrow])
    print(f"fringe [-12,-5) pairs={sum(f)} later={len(a)} dates={len(set(t.day[t.j[fringe]]))}"
          f" later_lost={len(a-b)} later_reweighted={len(a & b)}")
    for key, v in (("original", totals), ("removed", removed), ("fraction", share)):
        print(f"  {key} num={v[0]:+.6f} den={v[1]:.6f} weight={v[2]:.6f}")
    print(f"  wide={w:+.6f} no_fringe_frozen={fixed:+.6f} rebalanced={new:+.6f}"
          f" deletion={fixed-w:+.6f} reweight={new-fixed:+.6f} net={new-w:+.6f}")


if __name__ == "__main__":
    behind()
