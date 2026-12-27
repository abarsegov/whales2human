"""SCX-01. Run with Python and NumPy from any directory. See size-contrast-plan.md."""
import csv
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

import numpy as np

from scx_check import reference

ROOT = Path(__file__).resolve().parent
SEED = 383454
REPS = 20000


class Tracks:
    def __init__(self, outcome):
        with (ROOT / "two-sizes" / "ranged.csv").open(newline="") as src:
            rows = [r for r in csv.DictReader(src) if r["clear"] == "1" and r[outcome]]
        self.rows, self.outcome = rows, outcome

        def col(k, cast=float):
            return np.array([cast(r[k]) for r in rows])

        self.rec, self.day = col("recorder", str), col("date", str)
        stamp = col("file", lambda f: datetime.strptime(f, "%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc).timestamp())
        self.start, self.end = stamp + col("start"), stamp + col("end")
        self.raw, self.a = col(outcome), np.deg2rad(col("bearing"))
        self.id = col("row", int)
        assert len(np.unique(self.id)) == len(rows)
        km, s = col("range") / 1000, col("spacing")
        self.z = np.full(len(rows), np.nan)
        pairs = []
        for name in np.unique(self.rec):
            r = np.flatnonzero(self.rec == name)
            if len(r) < 20:
                continue
            y = self.raw[r]
            if outcome == "depth":
                x = np.log(s[r])
                x -= x.mean()
                design = np.array([np.ones(len(r)), np.cos(self.a[r]), np.sin(self.a[r]),
                                   x, x*x, km[r], km[r]**2]).T
                residual = y - design @ np.linalg.lstsq(design, y, rcond=None)[0]
                self.z[r] = residual / residual.std()
            else:
                self.z[r] = y / np.sqrt(np.mean(y*y))
            for j in r:
                wait = self.start[j] - self.end[r]
                pairs.extend((i, j) for i in r[(wait >= 60) & (wait < 2700)])
        self.i, self.j = i, j = np.asarray(sorted(pairs)).T
        assert np.isfinite(self.z[np.r_[i, j]]).all()
        self.gap = abs(s[i] - s[j])
        self.far = abs(np.rad2deg(np.angle(np.exp(1j*(self.a[i] - self.a[j]))))) > 60
        self.other = self.gap > 0.30
        size, angle = col("spacing", Decimal), col("bearing", Decimal)
        self.exact_gap = abs(size[i] - size[j])
        arc = abs(angle[i] - angle[j]) % 360
        self.exact_arc = np.minimum(arc, 360 - arc)
        assert all(Decimal(r[k]) == int(r[k]) for r in rows for k in ("start", "end"))

    def arms(self, exact=False):
        if exact:
            far = self.exact_arc > 60
            return (far & (self.exact_gap < Decimal("0.10")), far & (self.exact_gap > Decimal("0.30")))
        return (self.far & (self.gap < .10), self.far & self.other)

    def terms(self, mask):
        i, j = self.i[mask], self.j[mask]
        c = np.cos(self.a[i] - self.a[j]) if self.outcome == "sideways" else np.ones(len(j))
        w = 1 / np.bincount(j)[j]
        x, y = self.z[i], self.z[j]
        return np.column_stack((w*c*x*y, w*c*c*(x*x+y*y)/2, w))

    def point(self, mask):
        j = self.j[mask]
        a, b, w = self.terms(mask).sum(axis=0)
        assert abs(w - len(set(j))) < 1e-8
        return len(j), len(set(j)), len(set(self.day[j])), a/b

    def check(self, mask, ref, key):
        v = self.point(mask)
        assert v[:3] == ref[key][:3] and abs(v[3] - ref[key][3]) < 1e-8, (key, v, ref[key])
        print(f"{key} pairs={v[0]} later={v[1]} dates={v[2]} score={v[3]:+.8f}")
        return v

    def units(self, masks, runs=False):
        # Assignment by later track, zero contribution when one arm is absent.
        labels = self.day if not runs else (self.start // 86400).astype(int)
        names = np.unique(labels[self.j[np.logical_or.reduce(masks)]])
        groups = np.cumsum(np.r_[0, np.diff(names) > 1]) if runs else np.arange(len(names))
        matrix = np.zeros((int(groups[-1])+1, 2*len(masks)))
        for k, mask in enumerate(masks):
            u = groups[np.searchsorted(names, labels[self.j[mask]])]
            np.add.at(matrix[:, 2*k:2*k+2], u, self.terms(mask)[:, :2])
        return names[np.r_[True, np.diff(groups) > 0]], matrix


def statistic(m):
    with np.errstate(divide="ignore", invalid="ignore"):
        scores = m[..., ::2] / m[..., 1::2]
    return scores[..., -1] - scores[..., 0] if m.shape[-1] == 4 else scores[..., 0]


def panel(t, masks, runs=False):
    names, matrix = t.units(masks, runs)
    n = len(names)
    rng = np.random.default_rng(SEED)
    draw = np.concatenate([statistic(matrix[rng.integers(n, size=(1000, n))].sum(axis=1))
                           for _ in range(REPS // 1000)])
    finite = draw[np.isfinite(draw)]
    bad = len(draw) - len(finite)
    q = np.percentile(finite, [1.25, 2.5, 97.5, 98.75])
    total = matrix.sum(axis=0)
    drop = statistic(total - matrix)
    label = "run_start_day_since_epoch" if runs else "date"
    contrast = len(masks) == 2
    lo = q[0] if contrast else q[1]
    stable = bad <= .01*REPS and lo > 0 and np.isfinite(drop).all() and min(drop) > 0
    print(f"  {label} n={n} {'other-same' if contrast else 'score'}={statistic(total):+.6f}"
          f" 95%=[{q[1]:+.6f},{q[2]:+.6f}]" +
          (f" 97.5%=[{q[0]:+.6f},{q[3]:+.6f}]" if contrast else "") +
          f" invalid={bad}/{REPS} drop=[{drop.min():+.6f},{drop.max():+.6f}]"
          f" min_without={names[drop.argmin()]} max_without={names[drop.argmax()]} passes_panel={bool(stable)}")
    return names[drop.argmin()]


if __name__ == "__main__":
    ref = reference()
    for what, rounded, counts in [("depth", (.09, .25), (274, 174, 24)),
                                   ("sideways", (-.04, .32), (158, 110, 20))]:
        t = Tracks(what)
        same, other = t.arms()
        for a, kind, target in zip((same, other), ("same", "other"), rounded):
            v = t.check(a, ref, what+"_"+kind)
            assert round(v[3], 2) == target and (kind != "same" or v[:3] == counts)
        js, jo = t.j[same], t.j[other]
        print(f"  common_dates={len(set(t.day[js]) & set(t.day[jo]))} common_later={len(set(js) & set(jo))}")
        panel(t, (same, other))
        exact = t.arms(exact=True)
        print(f"  exact 60deg ties={sum(t.exact_arc == 60)} over all eligible waits")
        for a, e, kind, cutoff in zip((same, other), exact, ("same", "other"), ("0.10", "0.30")):
            ties = (t.exact_gap == Decimal(cutoff)) & (t.exact_arc > 60)
            assert not np.any(e & (ties | (t.exact_arc == 60)))
            print(f"  exact {kind} gap_ties_far={sum(ties)} removed={sum(a & ~e)} added={sum(e & ~a)}"
                  f" pairs={sum(e)} score={t.point(e)[3]:+.8f}")
        print(f"  exact other-same={t.point(exact[1])[3] - t.point(exact[0])[3]:+.6f}")
