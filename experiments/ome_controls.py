"""OME-03. Refit with earlier lags reassigned together inside each deployment."""
from collections import Counter
import sys

import onset_memory as base
import ome_forecast as models
import numpy as np


def moved(d, rng):
    out = d.lag.copy()
    for date in sorted(set(d.day)):
        ix = np.flatnonzero(d.day == date)
        shift = rng.integers(1, len(ix)) if len(ix) > 1 else 0
        out[ix] = np.roll(d.lag[ix], shift, axis=0)
        assert Counter(map(tuple, out[ix])) == Counter(map(tuple, d.lag[ix]))
    return out


def costs(study, lag, targets):
    # Fit the three outcomes in parallel. They retain separate coefficients.
    d = study.d
    features = base.templates(d, lag, 0)
    result = []
    for width in (12, 3):
        bank = d.bank[:, 0, :width]
        x = np.concatenate([bank, features], axis=1)
        k = x.shape[1]
        loss = np.full((len(x), targets.shape[2]), np.nan)
        for train, test, w, _ in study.folds:
            a = x[train].transpose(0, 2, 1).reshape(-1, k)
            b = targets[train].reshape(-1, targets.shape[2])
            scale = np.sqrt(np.repeat(w, 3))[:, None]
            aa = np.vstack([scale*a, np.sqrt(.03)*np.eye(k)])
            bb = np.vstack([scale*b, np.zeros((k, b.shape[1]))])
            coef = np.linalg.lstsq(aa, bb, rcond=None)[0]
            pred = np.einsum("rkj,kh->rjh", x[test], coef)
            loss[test] = np.sum(abs(pred-targets[test])**2, axis=1)
        assert np.array_equal(np.isfinite(loss).all(axis=1), study.held)
        result.append(study.weights@loss[study.held])
    return np.stack(result, axis=1)


def direct(study, targets):
    return np.array([study.weights@study.score(0, y=target) for target in targets.transpose(2, 0, 1)])


def report(d):
    study = models.Study(d)
    pair = base.templates(d, d.lag, 0)
    targets = np.stack([d.y[:, 0], pair.mean(axis=1), d.bank[:, 0, [3, 9]].mean(axis=1)], axis=2)
    original = direct(study, targets)
    assert np.max(abs(original[:, [5, 3]]-costs(study, d.lag, targets))) < 1e-9
    baseline = original[:, [4, 2]]
    observed = 100*(1-original[:, [5, 3]]/baseline)
    assert np.max(abs(observed[0]-[5.58708, 6.70073])) < 1e-5
    rng = np.random.Generator(np.random.PCG64(731027))
    scores = []
    for j in range(199):
        lag = moved(d, rng)
        shifted = costs(study, lag, targets)
        if j == 0:
            check = direct(models.Study(d._replace(lag=lag)), targets)
            assert np.max(abs(check[:, [4, 2]]-baseline)) < 1e-10
            assert np.max(abs(check[:, [5, 3]]-shifted)) < 1e-9
        scores.append(100*(1-shifted/baseline))
    scores = np.stack(scores)
    assert scores.shape == (199, 3, 2) and np.isfinite(scores).all()
    ordered = np.sort(scores, axis=0)
    print("target comparison observed_pct median_pct rank190_pct max_pct at_least_of_199")
    for i, name in enumerate(("real", "pair_mean", "fixed_mean")):
        for j, comparison in enumerate(("minute", "median")):
            values = ordered[:, i, j]
            actual = observed[i, j]
            print(name, comparison, *(f"{v:+.6f}" for v in (actual, values[99], values[189], values[-1])),
                  (values >= actual).sum())
    print("both_rank positive_fixture timing_free_fixture",
          bool((observed[0] > ordered[189, 0]).all()),
          observed[1, 0] >= 10 and observed[1, 0] > ordered[-1, 1, 0], observed[2, 0] < 1)
    print("PASS paired counts and multi-target refit against separate full pipelines")


if __name__ == "__main__":
    assert __debug__
    report(base.load(*sys.argv[1:]))
