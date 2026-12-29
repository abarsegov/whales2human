"""Algebraic sensitivity of the fixed FL65 predictions to role extrapolation."""
import sys

import numpy as np
from model import forecast
from roster import build

NAMES = ("depth", "change5", "change15", "change30", "range", "total_travel",
         "age", "duration", "clicks", "gap", "recent5", "recent30", "own30",
         "other30", "previous_other")


def fit(rows, detail=False):
    d, g, x, z, y = [np.asarray([getattr(r, k) for r in rows])
                     for k in ("date", "block", "x", "other", "y")]
    dates = sorted(set(d))
    w = np.array([1 / (len(dates) * np.sum(d == v)) for v in d])
    p = forecast(x, y[:, None], d, g, True)[:, 0]
    q = forecast(np.column_stack((x, z)), y[:, None], d, g, True)[:, 0]
    h = forecast(x, z.astype(float)[:, None], d, g, True)[:, 0]
    b = np.zeros_like(h)
    parts = np.zeros_like(x)
    for group in sorted(set(g)):
        test = g == group
        train = ~test
        weights = w[train] / w[train].sum()
        # Reconstruct both raw slopes from training data only.
        for role_model in (False, True):
            a = x if role_model else np.column_stack((x, z))
            target = z if role_model else y
            mean = weights @ a[train]
            sd = np.sqrt(weights @ ((a[train] - mean) ** 2))
            sd[sd <= 1e-10] = np.inf
            design = (a - mean) / sd
            cross = design[train].T * weights
            intercept = weights @ target[train]
            coef = np.linalg.solve(cross @ design[train] + .25 * np.eye(a.shape[1]),
                                   cross @ (target[train] - intercept))
            if role_model:
                parts[test] = design[test] * coef
                assert np.max(abs(intercept + parts[test].sum(1) - h[test])) < 1e-7
            else:
                b[test] = coef[-1] / sd[-1]
    err = np.max(np.abs(q - p - b * (z - h)))
    assert err < 1e-7
    capped = p + b * (z - np.clip(h, 0, 1))
    base, full, cap = [np.abs(y - a) for a in (p, q, capped)]
    outside = (h < 0) | (h > 1)
    if detail:
        print("identity passed for all", len(rows))
        print("date | credit | n | min h max h | below zero above one")
        for day in dates:
            for k in (0, 1):
                m = (d == day) & (z == k)
                if m.any():
                    print(day, k, sum(m), f"{min(h[m]):.6f} {max(h[m]):.6f}",
                          sum(h[m] < 0), sum(h[m] > 1))
        print("credit | original MAE reduction contributions in/out | capped MAE by credit")
        for k in (0, 1):
            m = z == k
            within = [w @ ((base - full) * m * (outside == v)) for v in (0, 1)]
            e = np.mean([np.mean(cap[m & (d == day)]) for day in sorted(set(d[m]))])
            print(k, *(f"{v:.6f}" for v in (*within, e)))
        for day in dates:
            print(day, "capped reduction", f"{(base-cap)[d==day].mean():.6f}")
        i = int(np.argmax(abs(h - np.clip(h, 0, 1))))
        j = int(np.argmax(abs(parts[i])))
        v = x[g != g[i], j]
        distance = abs(x[i, j] - np.clip(x[i, j], v.min(), v.max()))
        print("extreme h, largest term, contribution, train min max, distance beyond")
        print(f"{h[i]:.6f}", NAMES[j], *(f"{v:.6f}" for v in (parts[i,j], v.min(), v.max(), distance)))
        print("capped MAE", f"{w @ cap:.6f}", "fraction of gain removed",
              f"{(w @ (cap-full)) / (w @ (base-full)):.6f}")
    return (w @ (base - full)) / (w @ base), (w @ (base - cap)) / (w @ base)


if __name__ == "__main__":
    rows = build(sys.argv[1:], outcomes=True)
    print("original and capped gain", *(f"{v:.8f}" for v in fit(rows, True)))
    for group in sorted({r.block for r in rows}):
        gains = fit([r for r in rows if r.block != group])
        print("omit", group, *(f"{v:.8f}" for v in gains))
