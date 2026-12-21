"""Partition the #465 end cue by the previous wearer end. See turn-origin-plan.md."""
from bisect import bisect_right
import hashlib
from pathlib import Path
import runpy
import sys

import numpy as np


def input465(source, dates, calls):
    digest = "d73c77da9378a46945499b3e4249a9c9f0ff28e1b477ae43cbd198c5f4b0cf47"
    if hashlib.sha256(source.read_bytes()).hexdigest() != digest:
        raise ValueError("Expected #465 own_cycle.py at 82356744")
    a = runpy.run_path(str(source))

    class Inputs:
        def __truediv__(self, name):
            return {a["S01"]: dates, a["S19A"]: calls}[name]

    rows = a["load"](Inputs(), a["manifest"]())
    days = a["tag_dates"](rows)
    flagged = a["flag_duplicates"](rows, days)
    intervals, why, ctx = a["build"](rows, days, flagged)
    assert len(intervals) == 996 and len(flagged) == 457
    print("interval exclusions and retentions", sorted(why.items()))
    a["series"] = {tag: [r["clicks"] for r in c["group"]
                         if r["focal"] == 0 and r["complete"]] for tag, c in ctx.items()}
    other = {}
    own = {}
    for tag, c in ctx.items():
        other[tag] = [(r["start"], r["end"]) for r in c["group"]
                      if r["focal"] == 0 and r["complete"]]
        own[tag] = sorted(r["end"] for r in c["group"] if r["focal"] == 1
                          and r["complete"] and r["line"] not in flagged)
    return a, intervals, other, own


def flags(origin, records):
    """Fresh, bridging, past. One or more can be true before precedence."""
    return (any(start > origin for start, _ in records),
            any(start <= origin < last for start, last in records),
            any(last <= origin for _, last in records))


def matrix(a, intervals, other, own, local=False):
    U = a["U"]
    cues = {k: sorted(v, key=lambda p: p[1]) for k, v in other.items()}
    stops = {k: [p[1] for p in v] for k, v in cues.items()}
    starts = {k: sorted(p[0] for p in v) for k, v in other.items()}
    rs = a["risk_sets"](intervals, local=local)
    dates, at, flat = [], [], []
    for i, risk, elapsed in rs:
        dates.append(intervals[i]["date"])
        at.append(len(flat))
        # The first row in each set is the observed event.
        for j in [i] + [q for q in risk if q != i]:
            tag = intervals[j].get("stem", intervals[j]["tag"])
            e = intervals[j]["E"]
            t = e + elapsed
            ends = stops[tag]
            lo = bisect_right(ends, t - 2 * U)
            near = cues[tag][lo:bisect_right(ends, t)]
            lag = cues[tag][lo:bisect_right(ends, t - a.get("quarter", U // 4))]
            onset = bisect_right(starts[tag], t) > bisect_right(starts[tag], t - U)
            z, older, wearer = a["covariates"](t, ends, own[tag])
            assert z == bool(near)
            flat.append((*flags(e, near), *flags(e, lag), older, wearer, onset,
                         z, any(s == e for s, _ in near), any(b == e for _, b in near),
                         any(b == t for _, b in near)))
    return np.asarray(flat, float), np.array(at), np.array(dates)


def exclusive(x):
    out = x.copy()
    out[x[:, 0] > 0, 1:] = 0
    out[x[:, 1] > 0, 2] = 0
    return out


class Model:
    """Conditional choice with a unit ridge. Collapse identical alternatives per start."""
    def __init__(self, x, at):
        self.n = len(at)
        self.observed = x[at]
        self.size = np.diff(np.r_[at, len(x)])
        index = np.repeat(np.arange(self.n), self.size)
        rows, self.m = np.unique(np.c_[index, x], axis=0, return_counts=True)
        self.group, self.x = rows[:, 0].astype(int), rows[:, 1:]

    def sums(self, value):
        return np.bincount(self.group, value, minlength=self.n)

    def den(self, b):
        mass = self.m * np.exp(self.x @ b)
        return mass, self.sums(mass)

    def logp(self, b):
        return self.observed @ b - np.log(self.den(b)[1])

    def fit(self, keep):
        x = self.x
        b = np.zeros(x.shape[1])
        obs = self.observed[keep].sum(axis=0)
        for _ in range(40):
            mass, den = self.den(b)
            w = mass * (keep / den)[self.group]
            avg = np.stack([self.sums(col * w) for col in x.T], axis=1)
            score = obs - avg.sum(axis=0) - b
            info = np.eye(len(b)) + x.T @ (x * w[:, None]) - avg.T @ avg
            delta = np.linalg.solve(info, score)
            b += delta
            if np.abs(delta).max() < 1e-10:
                return b
        raise RuntimeError("fit failed")


def assess(name, x, at, dates, detail=False):
    full = Model(x, at)
    null = Model(x[:, 1:], at)
    days = np.unique(dates)
    b = full.fit(np.ones(len(at), bool))
    drops, gains = [], []
    for d in days:
        keep = dates != d
        bf, bn = full.fit(keep), null.fit(keep)
        g = (full.logp(bf) - null.logp(bn))[~keep]
        drops.append(bf)
        gains.append(float(g.sum()))
        if detail:
            print("date", d, len(g), "observed", *full.observed[~keep, :3].sum(0).astype(int),
                  "mean gain", round(g.mean(), 8), "HR omit", round(np.exp(bf[0]), 6))
    se = np.sqrt((len(days) - 1) * np.var(drops, axis=0))
    gain = np.array(gains) / np.array([(dates == d).sum() for d in days])
    print(name, "HR", np.exp(b[:3]), "F 95%", np.exp(b[0] + np.array([-1, 1])*1.96*se[0]),
          "gain", round(sum(gains)/len(at), 9), "+/-/tie", (gain > 1e-10).sum(),
          (gain < -1e-10).sum(), (abs(gain) <= 1e-10).sum(), "omit largest",
          round(np.exp(drops[np.argmax([(dates == d).sum() for d in days])][0]), 6))
    if detail:
        print("post hoc equal-date mean gain", round(gain.mean(), 9))
        print("F support", sum(np.ptp(r) > 0 for r in np.split(x[:, 0], at[1:])),
              "varying sets. Omit ranges", np.exp(np.min(drops, axis=0)[:3]),
              np.exp(np.max(drops, axis=0)[:3]))
        print("95% lower, upper", np.exp(b[:3]-1.96*se[:3]), np.exp(b[:3]+1.96*se[:3]))
    return b, gain

def check(data, primary=True):
    np.set_printoptions(precision=7, suppress=True)
    a, intervals, other, own = data
    for local in (False, True):
        rows, at, dates = matrix(a, intervals, other, own, local)
        f = exclusive(rows[:, :3])
        assert np.array_equal(f.sum(1), rows[:, 9])
        hist = rows[:, 6:8]
        x = np.c_[f, hist]
        if local:
            assess("within cluster", x, at, dates)
            continue
        ok = np.ones(len(dates), bool)
        pool = Model(np.c_[rows[:, 9], hist], at)
        base = Model(hist, at)
        hr = np.exp(pool.fit(ok)[0])
        rates = np.exp(hist @ base.fit(ok))
        den = np.add.reduceat(rates, at)
        expected = np.add.reduceat(f, at, axis=0)/pool.size[:, None]
        weighted = np.add.reduceat(f * rates[:, None], at, axis=0) / den[:, None]
        scores = f[at] - weighted
        print("pool", len(intervals), len(at), len(rows), hr, f[at].sum(), expected.sum())
        if primary:
            assert len(at) == 959 and len(rows) == 100493 and f[at].sum() == 135
            assert round(expected.sum(), 2) == 157.54 and abs(hr - 0.780942) < 1e-6
        print("counts F/B/P", f[at].sum(0), "unweighted", expected.sum(0))
        print("weighted", weighted.sum(0), "scores", scores.sum(0))
        mixed = rows[:, :3].sum(axis=1) > 1
        print("mixed", mixed.sum(), mixed[at].sum(), "start=e/end=e/end=t all and at events",
              rows[:, 10:].sum(0), rows[at, 10:].sum(0))
        for day in np.unique(dates):
            j = dates == day
            print("score", day, *np.round(scores[j].sum(0), 5), "unweighted",
                  *np.round(expected[j].sum(0), 5))
        assess("primary", x, at, dates, True)
        assess("recent onset", np.c_[x, rows[:, 8]], at, dates)
        assess("multi", np.c_[rows[:, :3], hist], at, dates)
        assess("250ms lag", np.c_[exclusive(rows[:, 3:6]), hist], at, dates)


if __name__ == "__main__":
    assert flags(10, [(11, 15), (10, 11), (9, 10)]) == (True, True, True)
    assert flags(10, []) == (False, False, False)
    assert exclusive(np.eye(3)).sum() == 3
    assert exclusive(np.array([[1, 1, 1], [0, 1, 1]])).tolist() == [[1, 0, 0], [0, 1, 0]]
    check(input465(*map(Path, sys.argv[1:])))
