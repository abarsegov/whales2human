"""Paired net-rise forecasts, from the frozen paired-rise-plan.md."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paired_rise as p


def responses(rows, pressure):
    out = {}
    for r in rows:
        s = pressure[r.b]
        start = p.depth(s, r.bt)
        assert start == r.features[4]
        end = p.depth(s, r.bt+60*p.S)
        if not np.isfinite(end):
            continue
        # Independent endpoint difference using the central order statistics.
        j = int(r.bt*10//p.S)
        seqs = [np.sort(s[i-9:i+1]) for i in (j, j+600)]
        diff = ((seqs[0][4]-seqs[1][4])+(seqs[0][5]-seqs[1][5]))/2
        assert abs(diff-(start-end)) < 1e-9
        if (r.b, r.t) in out:
            assert out[r.b, r.t] == start-end
        out[r.b, r.t] = start-end
    return out


def fit(x, y, w, train):
    wt = w[train]/w[train].sum()
    mean = wt @ x[train]
    sd = np.sqrt(wt @ (x[train]-mean)**2)
    sd[sd < 1e-10] = 1
    z = (x-mean)/sd
    avg = wt @ y[train]
    k = x.shape[1]
    a = z[train]*np.sqrt(wt)[:, None]
    b = (y[train]-avg)*np.sqrt(wt)
    slope = np.linalg.solve(a.T @ a+.01*np.eye(k), a.T @ b)
    pred = avg + z @ slope
    # Alternative fit with explicit unpenalized intercept and no centering of y.
    h = np.column_stack((np.ones(len(z)), z))
    ref = np.linalg.lstsq(np.vstack((h[train]*np.sqrt(wt)[:, None], .1*np.eye(k+1)[1:])),
                          np.r_[y[train]*np.sqrt(wt), np.zeros(k)], rcond=None)[0]
    np.testing.assert_allclose(h @ ref, pred, atol=1e-7, rtol=0)
    return pred, slope[-1]/sd[-1]


def arrays(rows, out):
    counts = Counter((r.b, r.t) for r in rows)
    dates = np.array([r.day for r in rows])
    nd = Counter(b[:-1] for b, t in counts)
    weights = np.array([1/(counts[r.b, r.t]*nd[r.day]) for r in rows])
    for day in nd:
        assert abs(weights[dates == day].sum()-1) < 1e-10
    y = np.array([out[r.b, r.t] for r in rows])
    x = np.array([r.features for r in rows])
    paused = np.array([r.paused for r in rows])
    stale = np.array([r.stale for r in rows])
    return dates, weights, y, [x, np.column_stack((x, paused)), np.column_stack((x, stale))]


def score(label, rows, out, days, verbose=False):
    rows = [r for r in rows if r.day in days and (r.b, r.t) in out]
    assert {r.day for r in rows} == set(days) and len(days) >= 2
    d, w, y, inputs = arrays(rows, out)
    costs, coefs = [], []
    for day in days:
        test = d == day
        fits = [fit(x, y, w, ~test) for x in inputs]
        loss = np.array([w[test] @ (pred[test]-y[test])**2 for pred, _ in fits])
        beta = fits[1][1]
        costs.append(loss)
        coefs.append(beta)
        if verbose:
            print("fold", day, "mse", loss, "gain %", round(100*(1-loss[1]/loss[0]), 5),
                  "slope m", round(beta, 5))
    base, update, stale = np.mean(costs, axis=0)
    wins = sum(l[1] < l[0] for l in costs)
    gain = 100*(1-update/base)
    passed = (gain >= 1 and update < stale and wins > len(days)/2 and min(coefs) > 0)
    print(label, "days", len(days), "n", len(rows), "pause rows", sum(r.paused for r in rows),
          "MSE", np.round([base, update, stale], 6), "gain %", round(gain, 6),
          "wins", wins, "slope range", np.round([min(coefs), max(coefs)], 4), "pass", passed)
    return gain


def main(file, *paths):
    p.check()
    clicks, pressure = p.read(file, paths)
    full = p.enroll(clicks, pressure)
    primary = [r for r in full if not r.collision]
    days = p.support(primary)
    if len(days) < 3:
        print("Insufficient enrollment")
        return
    assert len(primary) == 1161 and len(days) == 5
    assert len({(r.b, r.t) for r in primary}) == 1139
    out = responses(primary, pressure)
    print("endpoints present", len(out))
    score("main", primary, out, days, True)
    for d in days:
        score("omit "+d, primary, out, [t for t in days if t != d])
    variants = {"unfiltered": full, "not-rising": [r for r in primary if not r.rising]}
    for name, phase, shift in [("phase15", 15, 0), ("A-2", 0, -2), ("A+2", 0, 2)]:
        variants[name] = [r for r in p.enroll(clicks, pressure, phase, shift) if not r.collision]
    for name, rows in variants.items():
        print("challenge", name)
        eligible = p.support(rows)
        common = [d for d in days if d in eligible]
        if len(common) < 3:
            print("Insufficient common support", name)
            continue
        if common != days:
            score("matched "+name, primary, out, common)
        score(name, rows, responses(rows, pressure), common)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
