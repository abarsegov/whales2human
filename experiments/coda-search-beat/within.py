"""FL274. Is timing information confined to the three repeated tags?"""
from collections import Counter
from functools import cache
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import timing as tm


def isotonic(f, y, weights, sign):
    x, pos = np.unique(sign*f, return_inverse=True)
    total = np.bincount(pos, weights=weights)
    sums = np.bincount(pos, weights=weights*y)
    blocks = []
    for i, (a, b) in enumerate(zip(sums, total)):
        blocks.append((i, i+1, a, b))
        while len(blocks) > 1 and blocks[-2][2]*blocks[-1][3] > blocks[-1][2]*blocks[-2][3]:
            _, end, num, den = blocks.pop()
            start, _, prev, w = blocks.pop()
            blocks.append((start, end, num+prev, den+w))
    fitted = np.empty(len(x))
    for start, end, num, den in blocks:
        fitted[start:end] = num/den
    assert np.all(np.diff(fitted) >= -1e-13)
    loss = weights @ ((y-fitted[pos])**2)
    return float(loss), x, fitted


@cache
def partitions(n):
    # For each possible subset of the n-1 cuts, get block endpoints
    # at every data position to score the partition by prefix sums.
    cut = np.ones((1 << (n-1), n+1), dtype=bool)
    cut[:, 1:-1] = np.arange(len(cut))[:, None] & (1 << np.arange(n-1))
    a = np.maximum.accumulate(cut[:, :-1]*np.arange(n), axis=1)
    b = np.minimum.accumulate(np.where(cut[:, 1:], np.arange(1, n+1), n)[:, ::-1], axis=1)[:, ::-1]
    return a, b


def enumerate_loss(f, y, sign):
    order = np.argsort(sign*f)
    x, s = sign*f[order], y[order]
    a, b = partitions(len(y))
    cumulative = np.r_[0., np.cumsum(s)]
    est = (cumulative[b]-cumulative[a])/(b-a)
    dif = np.diff(est, axis=1)
    valid = np.all(np.where(np.diff(x) == 0, abs(dif) < 1e-12, dif >= -1e-12), axis=1)
    return float(np.min(np.mean((s-est[valid])**2, axis=1)))


def directions(f, y, w, verify=False):
    options = []
    for sign in (1, -1):
        loss, x, fitted = isotonic(f, y, w, sign)
        if verify:
            assert abs(loss-enumerate_loss(f, y, sign)) < 1e-12
        options.append((loss, sign, x, fitted))
    return options[int(options[1][0] < options[0][0])]


def prepare(x, dates, groups, targets):
    repeated = [k for k, n in sorted(Counter(dates).items()) if n > 1]
    assert [sum(dates == k) for k in repeated] == [9, 4, 12]
    group_ids = {k:np.unique(groups[dates == k]).item() for k in repeated}
    assert len(set(group_ids.values())) == 3
    held = tm.predict(x, dates, groups, targets, None, True)
    folds = []
    for date in repeated:
        test = np.flatnonzero(dates == date)
        select = groups != group_ids[date]
        # Outer date and any linked tag remain invisible throughout training.
        pred = tm.predict(x[select], dates[select], groups[select], targets[select], None, True)
        stages = []
        for other in repeated:
            if other == date:
                continue
            use = dates[select] == other
            idx = np.flatnonzero(dates == other)
            assert np.array_equal(idx, np.flatnonzero(select)[use])
            err = targets[idx]-pred[use]
            stages.append((idx, err-err.mean(axis=0)))
        train_idx = np.concatenate([j for j, _ in stages])
        assert set(groups[test]).isdisjoint(groups[train_idx])
        train_y = np.vstack([e for _, e in stages])
        folds.append((date, test, held[test], train_idx, train_y, tm.weights(dates[train_idx])))
    return folds


def errors(f, floor, targets, folds):
    values = []
    for _, idx, pred, tr, train_y, weights in folds:
        cols = []
        for j in range(targets.shape[1]):
            err = targets[idx, j]-pred[:, j]
            mse, _, _, _ = directions(f[idx], err, np.ones(len(idx))/len(idx), True)
            _, sign, knots, value = directions(f[tr], train_y[:, j], weights)
            shift = np.interp(sign*f[idx], knots, value)
            corrected = np.maximum(floor[idx], pred[:, j]+shift)
            cols.append([np.var(err), mse, np.mean(err**2), np.mean((targets[idx, j]-corrected)**2)])
        values.append(cols)
    return np.array(values)


def rmse(err):
    v = np.sqrt(err.mean(axis=0))
    return np.column_stack([v[:, 0], v[:, 1], v[:, 0]-v[:, 1],
                            v[:, 2], v[:, 3], v[:, 2]-v[:, 3]])


def show(label, score):
    print(label, *(f"{n:.7f}" for n in score))


def main(retag, clall, codas):
    assert __debug__
    x, f, y, d, g, _, rows, times, m = tm.sample(retag, clall, codas)
    for day in set(d):
        assert len({r["tag"] for r in rows if r["date"] == day}) == 1
    schedules = tm.rotations(rows, times, m, f)
    assert len(schedules) == 432
    targets = np.column_stack([y, np.zeros_like(y), .2*f])
    folds = prepare(x, d, g, targets)
    print("RMSE hindsight constant, monotone, gain | transfer history, corrected, gain")
    all_errors = np.array([errors(z, x[:, -2]-1, targets, folds) for z in schedules])
    base = all_errors[0]
    results = rmse(base)
    for key, vals in zip(("observed", "zero", "planted"), results):
        show(key, vals)
    for k, (day, *_) in enumerate(folds):
        for j, label in ((0, "observed"), (2, "planted")):
            show(label+" "+day, rmse(base[k:k+1])[j])
            show(label+" drop "+day, rmse(np.delete(base, k, axis=0))[j])
    gains = np.array([rmse(e)[:, [2, 5]] for e in all_errors])
    assert np.max(abs(gains[:, 1])) <= 1e-12
    beats = (gains < gains[0]-1e-12).sum(axis=0)
    for j, name in ((0, "observed"), (1, "zero"), (2, "planted")):
        print(name, "strictly beaten among rotations", *beats[j])
    passed = []
    for j, name in ((0, "observed"), (2, "planted")):
        criteria = [*list(gains[0, j] >= .01), np.all(base[:, j, 3] < base[:, j, 2]),
                    *list(beats[j] >= .95*len(gains))]
        print(name, "size x2, every transfer, rotation x2", *map(bool, criteria))
        passed.append(all(criteria))
    print("calibrated", passed[1], "joint", all(passed))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
