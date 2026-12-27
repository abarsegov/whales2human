"""Independent date-held-out weighted ridge prediction for the turn-delay plan."""
import numpy as np


def predict(x, y, dates):
    """Return leave-one-date-out predictions using equally weighted training dates."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    dates = np.asarray(dates)
    if x.ndim != 2 or y.ndim != 1 or dates.ndim != 1 or len(x) != len(y) or len(y) != len(dates):
        raise ValueError("expected x (n, p), y (n,) and dates (n,)")
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("x and y must be finite")
    unique, inverse, counts = np.unique(dates, return_inverse=True, return_counts=True)
    if len(unique) < 2:
        raise ValueError("at least two dates are required")
    result = np.empty(len(y), dtype=float)
    p = x.shape[1]
    for held in range(len(unique)):
        train = inverse != held
        test = ~train
        w = 1.0 / ((len(unique) - 1) * counts[inverse[train]])
        xt = x[train]
        mean = np.sum(w[:, None] * xt, axis=0)
        sd = np.sqrt(np.sum(w[:, None] * (xt - mean) ** 2, axis=0))
        active = sd > 1e-12
        scale = np.where(active, sd, 1.0)
        ztrain = np.where(active, (xt - mean) / scale, 0.0)
        ztest = np.where(active, (x[test] - mean) / scale, 0.0)
        design = np.column_stack((np.ones(train.sum()), ztrain))
        penalty = np.zeros((p, p + 1))
        penalty[:, 1:] = np.sqrt(0.01) * np.eye(p)
        a = np.vstack((np.sqrt(w)[:, None] * design, penalty))
        b = np.concatenate((np.sqrt(w) * y[train], np.zeros(p)))
        coef = np.linalg.lstsq(a, b, rcond=None)[0]
        result[test] = np.column_stack((np.ones(test.sum()), ztest)) @ coef
    return result


def _self_test():
    rng = np.random.default_rng(4114)
    dates = np.repeat(np.arange(4), [3, 5, 7, 4])
    x = rng.normal(size=(len(dates), 3))
    x[:, 2] = 9.0
    y = 1.2 + x[:, 0] - 0.4 * x[:, 1] + rng.normal(size=len(dates)) * 0.1
    pred = predict(x, y, dates)
    assert np.isfinite(pred).all()
    assert np.allclose(predict(x, np.full(len(y), 2.75), dates), 2.75, atol=1e-12)
    for day in np.unique(dates):
        altered = y.copy()
        altered[dates == day] += 1000.0
        assert np.allclose(predict(x, altered, dates)[dates == day], pred[dates == day], atol=1e-12)
    assert np.allclose(pred, predict(x[:, :2], y, dates), atol=1e-12)
    # With only an intercept, unequal row counts still give equal weight to dates.
    intercept = predict(np.empty((len(y), 0)), y, dates)
    for day in np.unique(dates):
        expected = np.mean([y[dates == other].mean() for other in np.unique(dates) if other != day])
        assert np.allclose(intercept[dates == day], expected, atol=1e-12)
    print("tdh_verify: synthetic self-test passed")


if __name__ == "__main__":
    _self_test()
