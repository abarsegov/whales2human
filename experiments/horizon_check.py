import numpy as np


def reference(x, y, day, test):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    test = np.asarray(test, dtype=float)
    day = np.asarray(day)
    _, inv, counts = np.unique(day, return_inverse=True, return_counts=True)
    w = 1.0 / (len(counts) * counts[inv])
    xm = w @ x
    ym = w @ y
    sd = np.sqrt(w @ ((x - xm) ** 2))
    good = sd > 1e-12
    scale = np.where(good, sd, 1.0)
    z = (x - xm) / scale
    z[:, ~good] = 0.0
    ztest = (test - xm) / scale
    ztest[:, ~good] = 0.0
    p = x.shape[1]
    a = np.vstack((np.sqrt(w)[:, None] * z, np.sqrt(0.1) * np.eye(p)))
    b = np.vstack((np.sqrt(w)[:, None] * (y - ym), np.zeros((p, y.shape[1]))))
    coef = np.linalg.lstsq(a, b, rcond=None)[0]
    raw = ym + ztest @ coef
    # All intervals [a,b] at once. For each i take min over b >= i,
    # then max over a <= i. The diagonal indexes the fitted coordinates.
    n = raw.shape[1]
    prefix = np.column_stack((np.zeros(len(raw)), np.cumsum(raw, axis=1)))
    width = np.arange(n)[None, :] - np.arange(n)[:, None] + 1
    means = (prefix[:, None, 1:] - prefix[:, :-1, None]) / np.maximum(1, width)
    tails = np.minimum.accumulate(means[:, :, ::-1], axis=2)[:, :, ::-1]
    result = np.diagonal(np.maximum.accumulate(tails, axis=1), axis1=1, axis2=2)
    return np.clip(result, 0.0, 1.0)


def selfcheck():
    x = np.ones((3, 2))
    y = np.tile(np.linspace(0, 1, 30), (3, 1))
    out = reference(x, y, ['a', 'a', 'b'], np.array([[1., 1.], [5., -4.]]))
    assert np.allclose(out, y[0])
    y = np.tile(np.r_[1., 0., np.ones(28)], (3, 1))
    out = reference(x, y, ['a', 'a', 'b'], np.ones((1, 2)))
    assert np.allclose(out[0, :2], 0.5) and np.allclose(out[0, 2:], 1.)
    y = np.tile(np.linspace(-1., 2., 30), (3, 1))
    out = reference(x, y, ['a', 'a', 'b'], np.ones((1, 2)))
    assert np.allclose(out[0], np.clip(y[0], 0, 1))


if __name__ == '__main__':
    selfcheck()
