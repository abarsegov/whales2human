"""Implementation sensitivity on the same fixed inputs with simulated outcomes."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import read_inputs, cases_at, arrays
from predict import forecast, loss, saving, compare
from oracle import moments, minimize
from independent import check


def trial(original, y):
    data = original[:1] + (y,) + original[2:]
    g, c = data[3], data[2]
    fit = forecast(data)
    primary = loss(data, fit)[0].mean(1)
    g0 = saving(primary)
    by_day = np.array([saving(loss(data, fit, g == d)[0].mean(1)) for d in np.unique(g)])
    e, u = y - fit[0][:, 2], c - fit[1]
    a, b, s = moments(e, u, g)
    lam, v, steps, lower, upper = minimize(a, b, s)
    # Use the exact check at the decision boundary. Field bounds are all verified.
    if lower <= .010000001 and upper >= .009999999:
        upper, lower = check(e, u, g, lam, v)
    return (g0, g0 >= 1, g0 >= 1 and (by_day > 0).sum() >= 4,
            g0 >= 1 and primary[3] < min(primary[:2]) and (by_day > 0).sum() >= 4,
            lower >= .01, upper < .01, steps)


def fixtures(design):
    g, c = design[3], design[2]
    sign = np.where(np.isin(g, sorted(set(g))[:3]), 1., -1.)
    # Equal responses across coordinates here are deliberately rank one.
    # Use this fixture for the joint fit only.
    y = np.repeat((sign*(c-.5))[:, None], 4, axis=1)
    data = design[:1]+(y,)+design[2:]
    fit = forecast(data)
    compare(data, fit)
    print("opposed noiseless direct gain%", f"{saving(loss(data, fit)[0].mean(1)):.6f}")
    # Full-rank exact controls for the projection code. Identical errors, then
    # conflicting timing relationships on otherwise identical group moments.
    e = np.tile(np.eye(4), (6, 1))
    groups = np.repeat(list("abcdef"), 4)
    for tag, factor in [("parallel", np.ones(6)), ("opposed", np.array([1]*3+[-1]*3))]:
        u = np.repeat(factor, 4)
        lam, v, _, lo, hi = minimize(*moments(e, u, groups))
        ub, lb = check(e, u, groups, lam, v)
        assert (lb > .9999999 if tag == "parallel" else ub < 1e-9)
        print("certificate", tag, f"{lb:.8f}", f"{ub:.8f}")


def run(design):
    fixtures(design)
    rng = np.random.default_rng(4511)
    noise = rng.standard_normal((100, len(design[2]), 4))
    print("strength gain_pct_05_50_95 >=1% also_four also_baselines oracle_can oracle_cannot unresolved max_steps")
    for strength in (0, 1, 2):
        results = np.array([trial(design, z + strength*(design[2][:, None]-.5)) for z in noise])
        counts = results[:, 1:-1].sum(0).astype(int)
        print(strength, *[f"{v:.5f}" for v in np.percentile(results[:, 0], [5, 50, 95])],
              *counts, len(results)-sum(counts[-2:]), int(max(results[:, -1])))


if __name__ == "__main__":
    db = read_inputs.read(*sys.argv[1:])
    data, _ = arrays(db, cases_at(db)[0])
    run(data)
