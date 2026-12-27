"""UM-01. Held-group risk forecasts on paired recording clocks."""
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.special import expit

import minute_check

FILES = ("experiments/listing-motion/recount.py", "experiments/listing-share/inputs.sha256",
         "experiments/behaviour-labels/deployments.csv", "tools/s06.py")
PIN = "b61706278012f7cc223ad0c00a3d09294ce902e322939171b1ad08790d5da364"


class Files:
    def __init__(self, csv, roots):
        self.csv = csv
        self.roots = roots

    def __truediv__(self, name):
        if name == "S06":
            return self
        if name == "S19A.csv":
            return self.csv
        return next(folder/name for folder in self.roots if (folder/name).is_file())


def restore(parent, csv, roots):
    code = b"".join(sha256((parent/p).read_bytes()).digest() for p in sorted(FILES))
    assert sha256(code).hexdigest() == PIN
    q = runpy.run_path(str((parent/FILES[0]).resolve()))
    records, calls = q["read_data"](Files(csv, roots))
    assert set(records) == set(q["origin"]) and len(records) == 11
    totals = Counter()
    for tag in records:
        totals.update(q["pressure"](tag, records, calls)[0])
    check = [totals[k] for k in ("hit", "miss", "Y", "ascents")]
    assert check == [225, 83, 0, 11]
    print("Parent hits, misses, crossings, ascents", *check)
    return records, calls, q["origin"]


def crossings(p, lo, hi):
    hits = np.flatnonzero((p[lo:hi-1] < 30) & (p[lo+1:hi] >= 30))+lo+1
    return np.array([j for j in hits if j+30 < hi and np.min(p[j:j+31]) >= 30
                     and p[j+30] >= p[j]+10], dtype=int)


def in_window(ends, time, before=0, length=60):
    k = np.searchsorted(ends, time-before, side="right")
    return (k > np.searchsorted(ends, time-before-length, side="right")).astype(int)


def features(p, stamps, ends):
    passed = np.maximum.accumulate(np.where(p >= 10, np.arange(len(p)), -10000))
    return np.column_stack([p[stamps]/30, (p[stamps]-p[stamps-30])/3,
                            (p[stamps]-p[stamps-120])/10,
                            np.log1p(np.minimum(300, stamps-passed[stamps])/60),
                            in_window(ends, stamps, 120, 180)])


def panel(records, calls, origin):
    rows, matrix = {}, []
    marks = {b: np.sort([s+d for s, d, n in calls[b] if n >= 2 and d > 0 and
                        records[b][0] <= s and s+d < records[b][1]]) for b in records}
    for b in sorted(records):
        lo, hi, p, *_ = records[b]
        other = sorted(a for a in records if a != b and a[:3] == b[:3])
        up = np.flatnonzero((p[lo:hi-1] >= 30) & (p[lo+1:hi] < 30))+lo+1
        stamps = np.arange(((lo+309)//10)*10, hi, 10)
        last = np.r_[-1, up][np.searchsorted(up, stamps, side="right")]
        use = ((last >= 0) & (stamps-last >= 30) & (p[stamps] < 30) &
               (p[stamps]-p[stamps-30] < 3) & (in_window(marks[b], stamps) == 0))
        clocks = {}
        for a in other:
            times = np.floor(stamps+(origin[a]-origin[b])).astype(int)
            use &= (times >= records[a][0]+300) & (times < records[a][1])
            clocks[a] = times
        t, last = stamps[use], last[use]
        if not len(t):
            continue
        aux = [features(records[a][2], clocks[a][use], marks[a]) for a in other]
        movement = np.column_stack([np.ones(len(t)), features(p, t, marks[b]),
                                    np.mean(aux, axis=0), np.log1p((t-last)/60),
                                    in_window(marks[b], t, 60)])
        at = np.sort(np.concatenate([marks[a]+(origin[b]-origin[a]) for a in other]))
        recent, stale = in_window(at, t), in_window(at, t, 60)
        # Future samples enter only the endpoint and its coverage indicator.
        dives = crossings(p, lo, hi)
        y = np.searchsorted(dives, t+120, side="right") > np.searchsorted(dives, t, side="right")
        for k, v in enumerate(t):
            rows[b, int(v)] = (int(last[k]), int(recent[k]), int(stale[k]),
                               int(y[k]) if v+150 < hi else None)
            # Prefix check. Recompute timing flags and baseline predictors on truncated histories.
            ends = at[:bisect_right(at, v)]
            assert recent[k] == int(any(z > v-60 for z in ends[-1:]))
            assert stale[k] == int(any(v-120 < z <= v-60 for z in ends))
        for k in sorted({0, len(t)//2, len(t)-1}):
            for tag, j, sample in [(b, t[k], movement[k, 1:6])]+[
                    (a, clocks[a][use][k], aux[i][k]) for i, a in enumerate(other)]:
                trimmed = marks[tag][marks[tag] <= j]
                np.testing.assert_allclose(features(records[tag][2][:j+1], np.array([j]), trimmed)[0],
                                           sample, rtol=0, atol=1e-12)
        matrix.append(movement)
    assert rows and len(rows) == sum(len(x) for x in matrix)
    return rows, np.vstack(matrix)


def logistic(x, y):
    if len(np.unique(y)) != 2:
        raise ValueError("Training labels lack variation")
    reg = np.eye(x.shape[1])
    reg[0, 0] = 0
    beta = np.zeros(x.shape[1])
    beta[0] = np.log(y.mean()/(1-y.mean()))

    def loss(b):
        return np.logaddexp(0, (1-2*y)*(x@b)).sum()+np.dot(b[1:], b[1:])/2

    for _ in range(80):
        f = expit(x@beta)
        gradient = x.T@(f-y)+reg@beta
        if np.max(abs(gradient)) < 1e-7:
            break
        step = np.linalg.solve(x.T@((f*(1-f))[:, None]*x)+reg, gradient)
        scale = 1.
        while loss(beta-scale*step) > loss(beta)+1e-11:
            scale *= .5
            assert scale > 1e-9
        beta -= scale*step
    else:
        raise ValueError("No convergence")
    return beta


def crossfit(x, group, y):
    pred = np.zeros(len(y))
    for value in (False, True):
        train = (group != value) & np.isfinite(y)
        held = group == value
        pred[held] = expit(x[held]@logistic(x[train], y[train]))
    assert np.all((0 < pred) & (pred < 1))
    return pred

def describe(values):
    return " ".join(f"{x:+.9f}" for x in values)


def summary(roster, x):
    keys = list(roster)
    day = np.array([k[0][:3] for k in keys])
    connected = day == "133"
    ascent, r, s, y = np.array(list(roster.values()), dtype=float).T
    r, s = r.astype(bool), s.astype(bool)
    full = np.isfinite(y)
    q = crossfit(x, connected, y)
    for g in (False, True):
        test = connected == g
        altered = y.copy()
        altered[test & full] = 1-altered[test & full]
        training = ~test & full
        np.testing.assert_array_equal(q[test], expit(x[test]@logistic(x[training], altered[training])))
    # Columns are improvements over unchanged movement and the preceding minute.
    def estimates(labels):
        loss = np.square(q-labels)
        recent = np.square(np.where(r, 2*q/3, q)-labels)
        stale = np.square(np.where(s, 2*q/3, q)-labels)
        result = np.column_stack((loss-recent, stale-recent))
        check = (5*q*q/9-2*q*labels/3)[:, None]*np.column_stack((r, r.astype(int)-s.astype(int)))
        np.testing.assert_allclose(result, check, atol=1e-13, rtol=0)
        return result
    delta = estimates(y)
    a, b = (estimates(np.where(full, y, v)) for v in (0., 1.))
    dates = sorted(set(day))
    print("Date issued missing scored dives R-issued R-missing R-scored R-dives",
          "S-scored S-dives R-ascents R-disjoint first-R-scored first-R-dives")
    complete, low, high = [], [], []
    firsts, last = set(), {}
    disjoint, first = np.zeros((2, len(y)), dtype=bool)
    for i, (tag, t) in enumerate(keys):
        if not r[i]:
            continue
        group = (tag, ascent[i])
        if group not in firsts:
            firsts.add(group)
            first[i] = True
        if full[i] and t >= last.get(tag, -1000)+150:
            last[tag], disjoint[i] = t, True
    coverage = []
    for d in dates:
        which = day == d
        seen = which & full
        touched = {(keys[i][0], ascent[i]) for i in np.flatnonzero(seen & r)}
        coverage.append(len(touched))
        print(d, which.sum(), sum(which & ~full), seen.sum(), int(y[seen].sum()),
              sum(which & r), sum(which & r & ~full), sum(seen & r), int(y[seen & r].sum()),
              sum(seen & s), int(y[seen & s].sum()), len(touched), sum(which & disjoint),
              sum(seen & first), int(y[seen & first].sum()))
        assert seen.any()
        complete.append(delta[seen].mean(axis=0))
        low.append(np.minimum(a[which], b[which]).mean(axis=0))
        high.append(np.maximum(a[which], b[which]).mean(axis=0))
    complete, low, high = map(np.array, (complete, low, high))
    print("Date gain vs movement and stale, lower pair, upper pair,",
          "R-only and S-only score contributions vs stale, first-R vs movement")
    for j, d in enumerate(dates):
        sel = (day == d) & full
        contributions = [delta[sel & v, 1].sum()/sel.sum() for v in (r & ~s, s & ~r)]
        assert abs(sum(contributions)-complete[j, 1]) < 1e-13
        initial = delta[sel & first, 0]
        print(d, describe([*complete[j], *low[j], *high[j], *contributions]),
              describe([initial.mean()]) if len(initial) else "NA")
    omissions = np.array([np.delete(complete, j, axis=0).mean(axis=0) for j in range(len(dates))])
    print("equal-date, bounds", describe([*complete.mean(0), *low.mean(0), *high.mean(0)]))
    print("date omissions min, max", describe([*omissions.min(0), *omissions.max(0)]))
    robust = complete.mean(0).min() >= .0001 and omissions.min() > 0 and low.mean(0).min() > 0
    for g in (False, True):
        mask = (np.array(dates) == "133") == g
        n = np.array(coverage)[mask].sum()
        group_gain = complete[mask].mean(0)
        print("held", np.array(dates)[mask].tolist(), "recent ascents", n, describe(group_gain))
        robust &= n >= 5 and group_gain.min() > 0
    print("planned criterion", bool(robust))


def main(parent, csv, *roots):
    if not __debug__:
        raise ValueError("Enable assertions")
    minute_check.selfcheck()
    p = np.r_[np.ones(121)*20, np.linspace(30, 40, 31)]
    assert list(crossings(p, 0, len(p))) == [121]
    assert not len(crossings(p, 0, len(p)-1))
    assert list(in_window(np.array([60.]), np.array([60, 119, 120]))) == [1, 1, 0]
    rec, calls, origin = restore(parent, csv, roots)
    roster, x = panel(rec, calls, origin)
    separate = minute_check.independent(rec, calls, origin)
    assert roster == separate
    assert np.isfinite(x).all()
    summary(roster, x)
    print("Boundary, roster, prefix, held-label and score checks passed.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
