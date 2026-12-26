"""Independent, aggregate-only reconstruction and second-optimizer audit for DP-04."""

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit


def verify(D, R, K, parent_rows, dev, lat, expected):
    rows = []
    for tag, reference in parent_rows.items():
        z = np.asarray(D[tag][0], dtype=float)
        codas = R[tag]
        starts = np.asarray([r['t'] for r in codas], dtype=float)
        detections = np.sort(np.asarray(K[tag], dtype=float)[:, 0])
        keep = np.ones(len(detections), dtype=bool)
        for r in codas:
            keep &= ~((detections >= r['t'] - .05) &
                      (detections <= r['t'] + r['dur'] + .05))
        clicks = detections[keep]
        rebuilt = []
        if len(starts):
            for t in range(120, len(z) - 30, 5):
                if not (starts.min() <= t <= starts.max() and z[t] >= 100):
                    continue
                shallow = np.flatnonzero(z[:t + 1] <= 10)
                if not len(shallow):
                    continue
                ds = shallow[-1]
                previous = clicks[clicks <= t]
                if not len(previous):
                    continue
                last = previous[-1]
                if not (last > ds and 10 <= t - last <= 600):
                    continue
                upcoming = clicks[(clicks > t) & (clicks <= t + 30)]
                recent = [r for r in codas if t - 10 < r['t'] <= t]
                own = int(any(r['own'] for r in recent))
                other = int(any(not r['own'] for r in recent))
                count = np.count_nonzero((clicks > t - 120) & (clicks <= t))
                maximum = np.max(z[ds:t + 1])
                x = [z[t] / 100, (z[t] - z[t - 10]) / 10,
                     np.log(t - ds), np.log(t - last), np.log1p(count),
                     np.log(maximum), other]
                middle = count >= 20 and z[t] >= .8 * maximum
                five = any(np.all((np.diff(upcoming[i:i + 5]) >= .3) &
                                  (np.diff(upcoming[i:i + 5]) <= 2))
                           for i in range(max(0, len(upcoming) - 4)))
                rebuilt.append((t, last, int(len(upcoming) > 0), own, x))
                rows.append((tag, t, last, int(len(upcoming) > 0), own, x, middle, five))
        assert len(rebuilt) == len(reference), 'row count mismatch'
        for actual, wanted in zip(rebuilt, reference):
            assert np.allclose(np.asarray(actual[:4], float), np.asarray(wanted[:4], float),
                               rtol=0, atol=1e-7), 'row mismatch'
            assert np.allclose(actual[4], wanted[4], rtol=1e-7, atol=1e-7), 'feature mismatch'

    development = [r for r in rows if r[0][:8] in dev]
    later = [r for r in rows if r[0][:8] in lat]
    assert development and later and not (dev & lat), 'invalid split'

    def first_exposed(source, screen=False):
        found = {}
        for r in source:
            if r[5][6] and (not screen or r[6]):
                found.setdefault((r[0], r[2]), r)
        return list(found.values())

    first = first_exposed(later)
    middle_first = first_exposed(later, True)
    counts = (len(first), sum(r[3] for r in first), len(middle_first),
              sum(r[3] for r in middle_first), sum(r[7] for r in first),
              sum(r[7] for r in middle_first))
    assert counts == tuple(expected[:6]), 'aggregate exposure counts mismatch'

    def extract(source):
        features = np.array([r[5][:6] + [r[4]] for r in source], dtype=float)
        h = np.array([r[5][6] for r in source], dtype=float)
        y = np.array([r[3] for r in source], dtype=float)
        return features, h, y

    train_x, train_h, train_y = extract(development)
    test_x, test_h, test_y = extract(later)
    mean = train_x.mean(axis=0)
    scale = train_x.std(axis=0)
    scale[scale == 0] = 1
    train_x = (train_x - mean) / scale
    test_x = (test_x - mean) / scale

    def fit_and_loss(full):
        a = np.column_stack((np.ones(len(train_x)), train_x, train_h)) if full else np.column_stack((np.ones(len(train_x)), train_x))
        b = np.column_stack((np.ones(len(test_x)), test_x, test_h)) if full else np.column_stack((np.ones(len(test_x)), test_x))

        def objective(coef):
            eta = a @ coef
            loss = np.logaddexp(0, eta).sum() - train_y @ eta + .5 * (coef[1:] @ coef[1:])
            grad = a.T @ (expit(eta) - train_y)
            grad[1:] += coef[1:]
            return loss, grad

        fit = minimize(objective, np.zeros(a.shape[1]), jac=True, method='L-BFGS-B',
                       options={'ftol': 1e-14, 'gtol': 1e-9, 'maxiter': 5000, 'maxls': 50})
        assert fit.success or np.max(np.abs(fit.jac)) < 1e-5, 'optimizer failed'
        eta = b @ fit.x
        return np.logaddexp(0, eta) - test_y * eta

    gains = fit_and_loss(False) - fit_and_loss(True)
    pause_gains = {}
    for r, gain in zip(later, gains):
        pause_gains.setdefault((r[0], r[2]), []).append(gain)
    total = float(np.sum(gains))
    equal_pause = float(np.mean([np.mean(v) for v in pause_gains.values()]))
    assert abs(total - expected[6]) <= 2e-4, 'grid gain mismatch'
    assert abs(equal_pause - expected[7]) <= 1e-6, 'pause gain mismatch'
    print('DP-04 aggregate verification passed')
