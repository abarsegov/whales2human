"""RH-02. Cross-fitted probability of the next listed start by seconds 1..30."""
from math import fsum
import sys

import numpy as np

import horizon_check
from return_horizon import WEARER, display, extrema, restore, weights


def pav(raw):
    sums, sizes = [], []
    for value in raw:
        sums.append(value)
        sizes.append(1)
        while len(sums) > 1 and sums[-1]*sizes[-2] < sums[-2]*sizes[-1]:
            total = sums.pop()
            size = sizes.pop()
            sums[-1] += total
            sizes[-1] += size
    return np.clip(np.repeat(np.array(sums)/sizes, sizes), 0., 1.)


def train(x, y, days, test, check):
    w = weights(days)
    mean, offset = w@x, w@y
    sd = np.sqrt(w@((x-mean)**2))
    ok = sd > 1e-12
    a = (x[:, ok]-mean[ok])/sd[ok]
    u = (test[:, ok]-mean[ok])/sd[ok]
    matrix = (a.T*w)@a+np.eye(a.shape[1])*.1
    beta = np.linalg.solve(matrix, (a.T*w)@(y-offset))
    prediction = np.array([pav(row) for row in offset+u@beta])
    if check:
        other = horizon_check.reference(x, y, days, test)
        np.testing.assert_allclose(prediction, other, rtol=0, atol=1e-10)
    return prediction


def forecast(designs, y, day, fold, check=False):
    output = np.zeros((len(y), len(designs)+1, 30))
    for g in sorted(set(fold)):
        held = fold == g
        fit = ~held
        assert fit.any() and set(day[fit]).isdisjoint(day[held])
        def predict(target, audit):
            margin = weights(day[fit])@target[fit]
            block = [np.tile(margin, (int(held.sum()), 1))]
            for x in designs:
                block.append(train(x[fit], target[fit], day[fit], x[held], audit))
            return np.stack(block, axis=1)
        output[held] = predict(y, check)
        if check:
            changed = y.copy()
            changed[held] = 1-changed[held]
            np.testing.assert_array_equal(output[held], predict(changed, False))
    assert np.isfinite(output).all()
    assert output.min() >= -1e-12 and output.max() <= 1+1e-12
    assert np.diff(output, axis=2).min() >= -1e-12
    return output


def scores(pred, y, day, check=False):
    sq = (pred-y[:, None, :])**2
    result = weights(day)@sq.mean(axis=2)
    if check:
        # Independently average over dates without constructing row weights.
        dates = sorted(set(day))
        for k in range(pred.shape[1]):
            v = []
            for d in dates:
                idx = np.flatnonzero(day == d)
                v.append(fsum((pred[i, k, j]-y[i, j])**2 for i in idx for j in range(30))/(len(idx)*30))
            assert abs(fsum(v)/len(v)-result[k]) < 1e-12
    return result


def main(*args):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    horizon_check.selfcheck()
    np.testing.assert_allclose(pav([.2, .8, .4, 1.2]), [.2, .6, .6, 1.])
    p, cases, day, flag = restore(*args)
    wearer = np.array([WEARER[d] for d in day])
    spans = np.array([x.wait if x.wait is not None else np.inf for x in cases])
    y = (spans[:, None] <= np.arange(1, 31)).astype(float)
    assert y[:, -1].sum() == 182
    base = np.array([x.base for x in cases])
    costs = np.array([x.costs for x in cases])
    designs = [base[:, :5], base]+[np.column_stack([base, c]) for c in costs.T]
    labels = ('marginal', 'clock', 'base', *p['ALIGNMENTS'])
    assert labels[3] == "123"
    full = forecast(designs, y, day, wearer, True)
    primary = scores(full, y, day, True)
    print("Mean Brier through 30 seconds", *labels)
    print("grouped", display(primary))
    print("second 30 only", display(weights(day)@((full[:, :, -1]-y[:, -1, None])**2)))
    print("date folds", display(scores(forecast(designs, y, day, day), y, day)))
    by_day = []
    print("Day issued clock base aligned, advantage vs clock and base")
    for d in sorted(set(day)):
        m = day == d
        losses = scores(full[m], y[m], day[m])
        by_day.append(losses)
        print(d, int(m.sum()), display(losses[1:4]), display(losses[1:3]-losses[3]))
    np.testing.assert_allclose(primary, np.mean(by_day, 0), rtol=0, atol=1e-12)
    means = []
    stable = True
    print("Omit wearer, refit: clock base aligned, advantage vs clock and base")
    for w in sorted(set(wearer)):
        m = wearer != w
        means.append(scores(full[~m], y[~m], day[~m]))
        output = forecast([x[m] for x in designs[:3]], y[m], day[m], wearer[m])
        losses = scores(output, y[m], day[m])
        print(w, display(losses[1:4]), display(losses[1:3]-losses[3]))
        stable &= bool((losses[1:3] > losses[3]).all())
    balanced = np.mean(means, 0)
    print("equal wearers (equal dates within)", display(balanced))
    stable &= bool((balanced[1:3] > balanced[3]).all())
    print("Rival, unknown count, lower and upper margin of aligned at 5 percent")
    for k in (1, 2):
        for mask in (flag == 'absent', flag != 'return'):
            lo, hi = extrema(full[:, k], full[:, 3], y, mask, weights(day), .95, True)
            print(labels[k], int(mask.sum()), display([lo, hi]))
            if mask.sum() == 27:
                stable &= lo > 0
    print("Improvement against clock and base (percent)", display(100*(1-primary[3]/primary[1:3])))
    rivals = np.r_[primary[0], primary[4:]]
    passed = stable and primary[3] <= .95*min(primary[1:3]) and primary[3] < min(rivals)
    print("planned criterion", bool(passed))
    print("Held-label, direct score, independent ridge and projection checks passed.")


if __name__ == '__main__':
    main(*sys.argv[1:])
