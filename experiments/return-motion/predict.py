"""Prediction test. All moments for standardization come from training groups only."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import arrays, cases_at, read_inputs
from independent import crossfit


def ridge(x, y, train):
    z = x[train]
    sd = z.std(axis=0)
    keep = sd >= 1e-9
    t = ((x[:, keep] - z.mean(axis=0)[keep]) / sd[keep])
    t0, t1 = t[train], t[~train]
    mu = y[train].mean(axis=0)
    gram = t0.T @ t0 + (0.1 * len(z)) * np.eye(t.shape[1])
    beta = np.linalg.solve(gram, t0.T @ (y[train] - mu))
    return mu + t1 @ beta


def forecast(data):
    x, y, cue, g = data[:4]
    n = len(g)
    forecasts = np.empty((n, 4, 4))
    p = np.empty(n)
    variance = np.empty_like(y)
    for group in np.unique(g):
        test = g == group
        train = ~test
        forecasts[test, 0] = y[train].mean(0)
        forecasts[test, 1] = ridge(x[:, :21], y, train)
        joint = ridge(x, np.column_stack((y, cue)), train)
        forecasts[test, 2] = joint[:, :4]
        p[test] = joint[:, 4].clip(0, 1)
        forecasts[test, 3] = ridge(np.column_stack((x, cue)), y, train)
        variance[test] = y[train].var(axis=0)
    if np.min(variance) <= 0 or not np.isfinite(forecasts).all():
        raise ValueError("Unresolved movement support")
    return forecasts, p, variance


def compare(data, fit):
    forecasts, p, _ = fit
    check = crossfit(*data[:4])
    for a, b in zip((forecasts[:, 2], p, forecasts[:, 3]), check):
        np.testing.assert_allclose(a, b, rtol=0, atol=1e-8)


def average(x, g):
    return np.mean([x[g == k].mean(0) for k in np.unique(g)], axis=0)


def saving(loss):
    return 100*(1-loss[3]/loss[2])


def loss(data, fit, keep=None):
    _, y, _, g = data[:4]
    forecasts, _, variance = fit
    raw = (y[:, None, :] - forecasts)**2
    keep = np.ones(len(g), bool) if keep is None else keep
    return average((raw / variance[:, None, :])[keep], g[keep]), average(raw[keep], g[keep])


def numbers(row):
    return " ".join(f"{x:.7f}" for x in row)


def show(label, data, fit, keep=None):
    g, c = data[3], data[2]
    if keep is None:
        keep = np.ones(len(g), bool)
    value = loss(data, fit, keep)[0].mean(axis=1)
    print(label, len(set(g[keep])), sum(keep), int(c[keep].sum()), numbers(value), f"{saving(value):+.5f}%")
    return value


def rotations(data, observed, draws=999):
    x, y, c, g, a, t, _ = data
    rng = np.random.default_rng(405945)
    ordered = []
    for k in sorted(set(a)):
        ii = np.flatnonzero(a == k)
        idx = ii[np.argsort(t[ii])]
        assert np.all(np.diff(t[idx]) >= 60000)
        ordered.append(idx)
    gains = []
    # Each refit leaves the unaltered shared model and training scales unchanged.
    for j in range(draws):
        z = c.copy()
        for idx in ordered:
            z[idx] = np.roll(c[idx], rng.integers(len(idx)))
        pred = np.empty_like(y)
        for k in sorted(set(g)):
            train = g != k
            pred[~train] = ridge(np.column_stack((x, z)), y, train)
        rot = average((y-pred)**2 / observed[2], g).mean()
        gains.append(rot)
    return np.asarray(gains)


def rows(data, ix):
    return tuple(x[ix] for x in data)


def run(db):
    main, issued, _ = cases_at(db)
    data, dropped = arrays(db, main)
    x, y, c, g, a, t, copies = data
    adequate = (len(set(g)) == 6 and min(np.bincount(c, minlength=2)) >= 100 and
                sum(min(np.bincount(c[g == k], minlength=2)) >= 5 for k in set(g)) >= 4)
    print("Issued", len(issued), "missing joint outcomes by C", dropped, "adequate", adequate)
    print("scenario groups rows early training-mean B shared with-C gain")
    fit = forecast(data)
    compare(data, fit)
    primary = show("primary", data, fit)
    by_group = [show(k, data, fit, g == k) for k in sorted(set(g))]
    excluded = []
    for k in sorted(set(g)):
        sub = rows(data, g != k)
        training = forecast(sub)
        compare(sub, training)
        excluded.append(show("refit-"+k, sub, training))
    clear = show("clear", data, fit, copies == "clear")
    past, lost = arrays(db, main, pre=True)
    assert not lost and np.array_equal(t, past[5]) and np.array_equal(a, past[4])
    before = forecast(past)
    compare(past, before)
    past_loss = show("past", past, before)
    alt, issues, _ = cases_at(db, 30000)
    delayed, lost = arrays(db, alt)
    altfit = forecast(delayed)
    compare(delayed, altfit)
    guard = show("30-second", delayed, altfit)
    print("30 s issued", len(issues), "lost at follow-up", len(issues)-len(alt), "missing movement by C", lost)
    print("coordinate training-mean B shared with-C gain")
    std, raw = loss(data, fit)
    for typ, arr in (("training-variance units", std), ("native squared units", raw)):
        print(typ)
        for k, result in zip(("depth", "pitch", "log-odba", "absolute-turn"), arr.T):
            print(k, numbers(result), f"{saving(result):+.5f}%")
    null = rotations(data, fit)
    n = np.count_nonzero(null <= primary[3])
    print("rotations at least as good", n, "of", len(null), "add-one", f"{(1+n)/1000:.3f}")
    print("rotation gain 5/50/95 percentiles", numbers(np.percentile(100*(1-null/primary[2]), [5, 50, 95])))
    p = (saving(primary) >= 1 and primary[3] < min(primary[:2]) and
         sum(saving(v) > 0 for v in by_group) >= 4 and min(map(saving, excluded)) > 0 and n <= 49)
    checks = (len(set(g[copies == "clear"])) >= 4 and saving(clear) > 0 and
              len(set(delayed[3])) >= 4 and saving(guard) > 0 and saving(primary) > saving(past_loss))
    print("Independent least squares matches within 1e-8")
    print("adequate", adequate, "forecast criteria", p, "guards", checks)


if __name__ == "__main__":
    run(read_inputs.read(*sys.argv[1:]))
