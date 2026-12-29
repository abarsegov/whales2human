"""REF29-01. Exact moments, crossed weights, and training-day uncertainty."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from cases import roster, counts
from joint import Design, TERMS

LABELS = ("RR", "RD", "DR", "DD", "fit", "score", "fit-score", "interaction")
DIAGONAL = {"A": (6.67151, .49527), "B": (5.57106, -1.83380)}


def bins(labels):
    names, ix, n = np.unique(labels, return_inverse=True, return_counts=True)
    return names, ix, n[ix]


def moments(rec, day, mean, var):
    """One product-distribution second moment per forecast, then sums per day."""
    dates, di, dn = bins(day)
    rn = bins(rec)[2]
    q = mean[:, :, None] * mean[:, None, :]
    q[:, 2, 2] += var[:, 0]
    q[:, 3, 3] += var[:, 1]
    assert np.isfinite(q).all() and (var >= -1e-6).all()
    m = np.zeros((len(dates), 2, 5, 5))
    for u, n in enumerate((rn, dn)):
        np.add.at(m[:, u], di, q / n[:, None, None])
    return dates, m


def from_cases(cases):
    mean = np.array([[x.own, x.change, x.e.mean(), x.c.mean(), x.y] for x in cases])
    var = np.array([[x.e.var(), x.c.var()] for x in cases])
    return moments([x.rec for x in cases], [x.day for x in cases], mean, var)


def weights(m):
    """m is replicate x weighting x feature x feature, outcome in last position."""
    out = []
    for width in (3, 4):
        gram = m[:, :, :width, :width]
        assert np.all(np.linalg.matrix_rank(gram) == width), "rank failure"
        b = np.linalg.solve(gram, m[:, :, :width, 4:5])[..., 0]
        v = np.zeros(m.shape[:2] + (5,))
        v[..., :width], v[..., 4] = b, -1.
        out.append(v)
    return np.stack(out, axis=2)


def results(train, test):
    """Axis order is replicate, training weight, scoring weight, model."""
    v = weights(train)
    mse = np.einsum("nami,nbij,namj->nabm", v, test, v)
    assert np.all(mse > 0)
    g = 100 * (1 - mse[..., 1] / mse[..., 0])
    return g.reshape(-1, 4), v[:, :, 1, 3]


def parts(g):
    rr, rd, dr, dd = g.T
    fit = ((rr - dr) + (rd - dd)) / 2
    score = ((rr - rd) + (dr - dd)) / 2
    np.testing.assert_allclose(fit + score, rr - dd, atol=1e-9)
    np.testing.assert_allclose(fit - score, rd - dr, atol=1e-9)
    return np.column_stack((g, fit, score, fit - score, rr - dr - rd + dd))


def direct(dev, test):
    """Cross-check by solving weighted least squares over the Cartesian products."""
    out = []
    evals = [Design(test, unit) for unit in ("rec", "day")]
    for u in ("rec", "day"):
        fit = Design(dev, u)
        cols = [TERMS[k] for k in ("OE", "OEC")]
        coefs = [fit.fit(k) for k in cols]
        for e in evals:
            a, b = [e.loss(k, coef).sum() for k, coef in zip(cols, coefs)]
            out.append(100 * (1 - b / a))
    return out


def draws(rng, n):
    return np.array([np.bincount(x, minlength=n)
                     for x in rng.integers(n, size=(4000, n))])


def report():
    rng = np.random.default_rng(2904486)
    a, b = draws(rng, 18), draws(rng, 26)
    for kind in ("A", "B"):
        dev, test = (roster(split, kind) for split in ("development", "test"))
        assert counts(dev) == (698, 96, 18) and counts(test) == (1551, 138, 26)
        d, x = from_cases(dev)
        t, y = from_cases(test)
        if kind == "A":
            saved = (list(d), list(t))
        assert saved == (list(d), list(t))
        point, beta = results(x.sum(0, keepdims=True), y.sum(0, keepdims=True))
        np.testing.assert_allclose(point[0], direct(dev, test), rtol=0, atol=1e-8)
        np.testing.assert_allclose(point[0, [0, 3]], DIAGONAL[kind], rtol=0, atol=5e-6)
        g, coefs = results(np.einsum("rd,duij->ruij", a, x), np.einsum("rd,duij->ruij", b, y))
        print(kind, "estimate, paired refit 2.5% and 97.5% (4000 draws)")
        vals = np.column_stack((parts(point), beta))
        repl = np.column_stack((parts(g), coefs))
        for name, est, dist in zip(LABELS + ("beta-R", "beta-D"), vals[0], repl.T):
            q = np.percentile(dist, [2.5, 97.5])
            print(f"  {name:12s} {est:+.6f} {q[0]:+.6f} {q[1]:+.6f}")
        print("  RR draws above 1%, DD draws above 1%", *(g[:, [0, 3]] > 1).sum(0))
        print("  Fit dominance rule", vals[0, 6] > 1 and np.percentile(repl[:, 6], 2.5) > 0)
    print("All direct estimates match and all fits have full rank.")


if __name__ == "__main__":
    report()
