"""Sensitivity of fixed 2729 held-out gains to corrections of net displacement."""
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
DAYS = ("078", "090", "091")
EPS = 1e-10
TOL = 2e-12
names = ("motion", "borrowed", "omit_motion", "omit_borrowed")
bounds = runpy.run_path(str(HERE / "ntr_verify.py"))["bounds"]


class Roots:
    def __init__(self, csvdir, matdir):
        self.dirs = {".csv": Path(csvdir), ".mat": Path(matdir)}

    def __truediv__(self, name):
        return self.dirs[Path(name).suffix] / Path(name).name


def record(folder):
    with (folder / "results" / "batch-02.csv").open(newline="") as f:
        row, = (r for r in csv.DictReader(f) if int(r["global_id"]) == 2729)
    assert row["support"] == "True"
    return row


def check(x, y, tol=TOL):
    np.testing.assert_allclose(x, y, atol=tol, rtol=0, equal_nan=False)


def contrasts(panel, dates, drop=""):
    y, p, a, b, c = panel
    for key in names:
        w = np.zeros(len(y))
        for day in DAYS:
            if day == drop:
                continue
            ix = np.flatnonzero(dates == day)
            if day == "078" and key.startswith("omit"):
                ix = ix[:2]
            w[ix] = 1 / ((3 - bool(drop)) * len(ix))
        check(w.sum(), 1)
        r, s = (p, p) if key.endswith("motion") else (b, c)
        yield key, np.array([y, a, r, s, w])


def recover(deps, root):
    study = HERE / "net-rise"
    orig = runpy.run_path(str(study / "run.py"))
    order = deps / "donor-order" / "run.py"
    assert sha256(order.read_bytes()).hexdigest() == orig["ORDER"]
    prepare = runpy.run_path(str(order))["prepare"]
    donor, fit, data, variants, *_ = prepare(
        deps / "cue-split" / "run.py", deps / "motion-donor" / "run.py",
        deps / "paired_rowreset.py", root)
    dates = np.asarray(data[1])
    assert [sum(dates == d) for d in DAYS] == [3, 41, 24] and len(dates) == 68
    pred, unsupported = donor["forecast"](fit, data, 2, variants)
    # Index 728 is batch 2's zero-based upward travel column, ID 2729.
    assert not unsupported[728]
    j, sec = 36, 3
    paths = [data[8], data[6], pred["authentic"], pred["near"], pred["far"]]
    signed, upward = [], []
    for i, path in enumerate(paths):
        up, rise = orig["targets"](path)
        ix = 0 if i < 2 else j
        v = -path.reshape(len(path), -1, 4, 5)[:, ix, 3, sec]
        check(np.maximum(v, 0), rise[:, ix, sec], EPS)
        signed.append(v)
        upward.append(up[:, ix, sec])
    assert np.isfinite(signed).all() and np.isfinite(upward).all()
    panel = np.array([signed[0], *np.maximum(signed[1:], 0)])
    ref, gross = record(study), record(order.parent)
    for values, table, keys in [(upward, gross, {"borrowed": "L", "omit_borrowed": "omit_L"}),
                                (panel, ref, dict(zip(names, names)))]:
        for key, (y, a, b, c, w) in contrasts(values, dates):
            if key not in keys:
                continue
            z = y.clip(min=0)
            gain = w @ ((abs(b-z) + abs(c-z))/2 - abs(a-z))
            check(gain, float(table[keys[key]]), EPS)
            check(gain, bounds(list(zip(y, a, b, c, w)), 0, "free"))
            print("2729", keys[key], "gain_mm", f"{gain*1000:.7f}")
    print("dates 078/090/091, rows 3/41/24, support yes")
    return panel, dates


class Envelope:
    def __init__(self, panel, mode):
        self.rows = [tuple(map(float, row)) for row in panel.T]
        self.y, self.a, self.b, self.c, self.w = panel
        self.mode = mode
        x = np.stack([self.y*0, self.a, self.b, self.c])
        self.knots = x - self.y
        self.limit = float(np.max(abs(self.knots))) + 1
        if mode == "common":
            self.knots = np.unique(self.knots)[:, None]
        self.original = self.contributions(0)

    def contributions(self, t):
        z = np.maximum(0, self.y+t)
        return self.w * ((abs(self.b-z) + abs(self.c-z))/2 - abs(self.a-z))

    def minimum(self, r):
        # Include zero first so a flat region need not move the label.
        s = np.ones_like(self.knots[:1])
        trials = np.vstack([s*0, -r*s, r*s, self.knots.clip(-r, r)])
        losses = self.contributions(trials)
        if self.mode == "common":
            t = np.full(len(self.y), trials[losses.sum(axis=1).argmin(), 0])
        else:
            t = trials[losses.argmin(axis=0), np.arange(len(self.y))]
            if self.mode == "single":
                i = (self.contributions(t) - self.original).argmin()
                t = t * (np.arange(len(t)) == i)
        return self.contributions(t).sum(), t

    def verified(self, r):
        gain, t = self.minimum(r)
        assert max(abs(t)) <= r
        check(gain, bounds(self.rows, r, self.mode))
        return gain

    def radius(self):
        lo, hi = 0., self.limit
        if self.verified(lo) <= EPS:
            return 0.
        if self.verified(hi) > EPS:
            return np.inf
        while hi-lo > 1e-12:
            mid = (hi+lo)/2
            if self.minimum(mid)[0] > EPS:
                lo = mid
            else:
                hi = mid
        # Independently check both sides, allowing for floating point ties.
        assert self.verified(max(0., lo-1e-9)) >= EPS-TOL
        assert self.verified(hi+1e-9) <= EPS+TOL
        check(self.verified(hi), EPS, 3e-12)
        return hi


def evaluate(panel, dates, mode, drop=""):
    results = []
    for key, x in contrasts(panel, dates, drop):
        e = Envelope(x, mode)
        grid = [e.verified(mm/1000) for mm in (0, 10, 25, 50, 100)]
        r = e.radius()
        # Each row is 2-Lipschitz and total weight is one.
        assert r >= (grid[0]-EPS)/2 - TOL
        print(mode, drop or "all", key, "gains_mm", *(f"{g*1000:.6f}" for g in grid),
              "first_failure_mm", f"{r*1000:.7f}")
        results.append((r, key, e, grid[1]))
    r, key, e, _ = min(results, key=lambda v: v[0])
    passed = all(g > EPS for _, _, _, g in results)
    print("all four survive 10 mm:", passed)
    if np.isfinite(r):
        _, t = e.minimum(r)
        changed = e.contributions(t)
        print("first", key, "by date: weighted gain before/after mm, moved count, min/max shift mm")
        for day in DAYS:
            ix = (dates == day) & (e.w > 0)
            if ix.any():
                print(day, f"{1000*e.original[ix].sum():.6f}",
                      f"{1000*changed[ix].sum():.6f}", int((abs(t[ix]) > TOL).sum()),
                      f"{1000*t[ix].min():.6f}", f"{1000*t[ix].max():.6f}")


if __name__ == "__main__":
    deps, csvdir, matdir, mode = sys.argv[1:]
    assert mode in ("support", "primary", "stress")
    panel, dates = recover(Path(deps), Roots(csvdir, matdir))
    if mode == "support":
        print("Support and parent losses verified.")
    else:
        print("Gain grid: 0, 10, 25, 50, 100 mm. Drop field excludes a date from scores only.")
        if mode == "primary":
            for drop in ("", *DAYS):
                evaluate(panel, dates, "free", drop)
        else:
            for case in ("single", "common"):
                evaluate(panel, dates, case)
        print("Independent scalar envelope and bracket checks passed.")
