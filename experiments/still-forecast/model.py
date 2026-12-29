"""Date-balanced ridge, independent augmented least squares, fixed tag rotations."""
import numpy as np


def forecast(x, y, dates, groups, verify=False):
    """Fit once per held-out component, columns of y are separate outcome vectors."""
    if len(set(groups)) < 2:
        return np.full_like(y, np.nan)
    out = np.empty_like(y)
    for g in sorted(set(groups)):
        left = groups == g
        train = ~left
        d = dates[train]
        keys, ix, n = np.unique(d, return_inverse=True, return_counts=True)
        w = 1.0 / (len(keys) * n[ix])
        a = x[train]
        center = w @ a
        sd = np.sqrt(w @ ((a - center) ** 2))
        z = (x - center) / np.where(sd > 1e-10, sd, np.inf)
        b = y[train]
        mu = w @ b
        cross = z[train].T * w
        beta = np.linalg.solve(cross @ z[train] + .25 * np.eye(x.shape[1]), cross @ (b - mu))
        out[left] = mu + z[left] @ beta
        if verify:
            # Separate design, scale and intercept. Fit uncentered responses by SVD.
            unique = sorted(set(d))
            weights = np.array([1 / (len(unique) * sum(d == v)) for v in d])
            mean = np.average(a, axis=0, weights=weights)
            scale = np.sqrt(np.average((a - mean) ** 2, axis=0, weights=weights))
            good = scale > 1e-10
            mat = np.column_stack((np.ones(len(x)), x[:, good] / scale[good]))
            sw = np.sqrt(weights)[:, None]
            penalty = .5 * np.eye(mat.shape[1])[1:]
            rhs = np.vstack([b * sw, np.zeros((len(penalty), y.shape[1]))])
            lhs = np.vstack([mat[train] * sw, penalty])
            alt = np.linalg.lstsq(lhs, rhs, rcond=None)[0]
            assert np.allclose(out[left], mat[left] @ alt, atol=1e-7, rtol=1e-8)
    return out


def errors(y, pred, dates):
    return np.stack([np.mean(np.abs(y[dates == d] - pred[dates == d]), axis=0)
                     for d in sorted(set(dates))])


def gain(a, b):
    return 1 - np.divide(b, a, out=np.full_like(a, np.nan), where=a > 0)


def evaluate(x, z, y, dates, groups, take):
    xx, zz, yy, dd, gg = [v[take] for v in (x, z, y, dates, groups)]
    if len(set(gg)) < 2:
        return np.full(y.shape[1], np.nan)
    a = errors(yy, forecast(xx, yy, dd, gg, True), dd)
    b = errors(yy, forecast(np.column_stack((xx, zz)), yy, dd, gg, True), dd)
    return gain(a.mean(0), b.mean(0))


def shifted(z, tags):
    rng = np.random.default_rng(6501)
    for _ in range(199):
        alt = z.copy()
        for tag in sorted(set(tags)):
            where = np.flatnonzero(tags == tag)
            if len(where) > 1:
                alt[where] = np.roll(z[where], rng.integers(1, len(where)))
        yield alt


def scenarios(x, z, tags, dates):
    rng = np.random.default_rng(6502)
    ud, di = np.unique(dates, return_inverse=True)
    ut, ti = np.unique(tags, return_inverse=True)
    null = []
    for _ in range(100):
        v = (x[:, 3] + 1.5 * rng.standard_normal(len(ud))[di]
             + 1.5 * rng.standard_normal(len(ut))[ti] + 3 * rng.standard_normal(len(z)))
        null.append(v)
    panel = np.stack(null, axis=1)
    return np.column_stack((panel, panel + 3 * z[:, None]))
