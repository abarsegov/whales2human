"""OOR-02. Complex regression using only earlier dates outside known links."""
import sys

import onset_order as data
import numpy as np

MODELS = ([], [0, 1, 2], [0, 1, 2, 3, 4], [0, 1, 2, 3, 4, 6], [0, 1, 2, 3, 4, 5])


def weights(day, group):
    w = np.zeros(len(day))
    groups = np.unique(group)
    for g in groups:
        dates = np.unique(day[group == g])
        for d in dates:
            sel = day == d
            assert (group[sel] == g).all()
            w[sel] = 1/(len(groups)*len(dates)*sel.sum())
    assert abs(w.sum()-1) < 1e-11
    return w


def predict(x, y, w, test):
    # A coefficient is shared across axes. Each vector contributes its squared norm.
    dim = x.shape[1]
    a = x.transpose(0, 2, 1).reshape(-1, dim)
    b = y.ravel()
    v = np.repeat(w, 3)
    gram = a.conj().T@(v[:, None]*a)
    coef = np.linalg.solve(gram+.03*np.eye(dim), a.conj().T@(v*b))
    matrix = np.vstack([np.sqrt(v)[:, None]*a, np.sqrt(.03)*np.eye(dim)])
    target = np.r_[np.sqrt(v)*b, np.zeros(dim)]
    other = np.linalg.lstsq(matrix, target, rcond=None)[0]
    assert np.max(abs(coef-other)) < 1e-9
    return np.einsum("rkj,k->rj", test, coef)


def score(rows, sensor, eligible, *, swap=(), plant=False, rotation=None):
    day = np.array([r.day for r in rows])
    group = np.array([r.group for r in rows])
    x = np.stack([r.x[sensor] for r in rows])
    y = x[:, 5].copy() if plant else np.stack([r.y[sensor] for r in rows])
    if rotation is not None:
        x, y = x@rotation, y@rotation
    sel = np.isin(group, swap)
    x[sel, 5:7] = x[sel, 5:7][:, ::-1]
    losses = np.full((len(day), len(MODELS)), np.nan)
    for d in eligible:
        test = day == d
        if not test.any():
            continue
        train = (day < d) & (group != data.GROUP[d % 1000])
        assert train.any() and not set(group[test]).intersection(group[train])
        w = weights(day[train], group[train])
        for i, indices in enumerate(MODELS):
            if not indices:
                pred = np.zeros_like(y[test])
            else:
                z = x[:, indices]
                pred = predict(z[train], y[train], w, z[test])
            losses[test, i] = np.sum(abs(pred-y[test])**2, axis=1)
    good = np.isfinite(losses).all(axis=1)
    assert np.array_equal(good, np.isin(day, tuple(eligible)))
    return day[good], group[good], losses[good]


def average(result, keep=None):
    day, group, loss = result
    if keep is None:
        keep = np.ones(len(day), dtype=bool)
    return weights(day[keep], group[keep])@loss[keep]


def gains(loss):
    return 100*(1-loss[4]/loss[2:4])


def line(name, n, loss):
    print(name, n, *(f"{v:.8f}" for v in loss), *(f"{g:+.5f}" for g in gains(loss)))


def report(rows):
    dates = tuple(data.folds(rows))
    print("panel n zero recent endpoints reversed actual vs_end_pct vs_rev_pct")
    gates = []
    for sensor, label in enumerate("AM"):
        r = score(rows, sensor, dates)
        day, group, loss = r
        groups = np.unique(group)
        main = average(r)
        line(label, len(day), main)
        line(label+"_row", len(day), loss.mean(axis=0))
        wins = omissions = 0
        for g in groups:
            part = group == g
            here, omit = average(r, part), average(r, ~part)
            line(label+"_group_"+str(g), part.sum(), here)
            line(label+"_omit_"+str(g), (~part).sum(), omit)
            wins += int(min(gains(here)) > 0)
            omissions += int(min(gains(omit)) > 0)
        print(label, "joint_group_wins", wins, "omit_both_wins", omissions)
        if sensor == 0:
            gates.append(len(day) >= 80 and len(dates) >= 5 and len(groups) >= 3
                         and min(gains(main)) >= 1 and main[4] < min(main[:2])
                         and 4*wins >= 3*len(groups) and omissions == len(groups))
        else:
            gates.append(min(gains(main)) > 0)
    print("acceleration magnetic", *gates)
    print("PASS ridge vs augmented least squares, group exclusion, dates ordered")


if __name__ == "__main__":
    assert __debug__
    report(data.load(*sys.argv[1:]))
