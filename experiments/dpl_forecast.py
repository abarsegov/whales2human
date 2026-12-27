"""DPL-02/03. Past dates only, excluding every group linked to the test day."""
import os
import sys

os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

import dpl_check
from deadline_depth import load, folds, GROUP


def weights(days, groups):
    w = np.zeros(len(days))
    ids = np.unique(groups)
    for g in ids:
        choices = np.unique(days[groups == g])
        for day in choices:
            mask = days == day
            assert (groups[mask] == g).all()
            w[mask] = 1/(len(ids)*len(choices)*mask.sum())
    assert np.isclose(w.sum(), 1)
    return w


def predict(train, y, w, test):
    mu, avg = w@train, w@y
    scale = np.sqrt(w@((train-mu)**2))
    scale[scale < 1e-12] = 1.
    z = (train-mu)/scale
    beta = np.linalg.solve(z.T@(w[:, None]*z)+.01*np.eye(z.shape[1]), z.T@(w*(y-avg)))
    out = avg+((test-mu)/scale)@beta
    check = dpl_check.forecast(train, y, w, test)
    assert np.max(abs(out-check)) < 1e-8
    return np.maximum(0, out), beta[-1]/scale[-1]


def score(rows, cue, *, window=0, fixture=None, common=False):
    days = np.array([r.day for r in rows])
    groups = np.array([r.group for r in rows])
    x = np.array([r.features for r in rows])
    assert x.shape[1] == 21
    z = np.column_stack([x, cue])
    target = np.array([r.targets for r in rows])
    y = target[:, window]
    ok = np.isfinite(target).all(axis=1) if common else np.isfinite(y)
    if fixture == "constant":
        y = np.full_like(y, 2.)
    if fixture == "planted":
        y = 2.-cue
    losses = np.full((len(rows), 3), np.nan)
    coefficients = {}
    for day in folds(rows, ok):
        held = (days == day) & ok
        if not held.any():
            continue
        group = GROUP[day % 1000]
        train = (days < day) & (groups != group) & ok
        assert days[train].max() < day and set(groups[held]).isdisjoint(groups[train])
        assert len(set(days[train])) >= 3 and len(set(groups[train])) >= 2
        assert train.sum() >= 50 and min(np.bincount(cue[train].astype(int), minlength=2)) >= 10
        w = weights(days[train], groups[train])
        hist, _ = predict(x[train], y[train], w, x[held])
        extra, coef = predict(z[train], y[train], w, z[held])
        coefficients[day] = coef
        # 1 depth, 3 sets of (v, |v|, a, z), two log-gap terms and six counts.
        pred = np.column_stack([x[held, 12], hist, extra])
        losses[held] = (pred-y[held, None])**2
    return days, groups, losses, coefficients


def average(result, keep=None):
    days, groups, losses, _ = result
    use = np.isfinite(losses).all(axis=1)
    if keep is not None:
        use &= keep
    return weights(days[use], groups[use])@losses[use]


def gain(loss):
    return 100*(1-loss[2]/loss[1])


def line(label, losses):
    print(label, *(f"{v:.9f}" for v in losses), f"{gain(losses):+.8f}")


def primary(rows):
    bit = np.array([r.bit for r in rows])
    result = score(rows, bit)
    days, groups, losses, coefficients = result
    use = np.isfinite(losses).all(axis=1)
    tested = np.unique(groups[use])
    assert (sum(use), len(tested), len(coefficients), sum(bit[use])) == (819, 5, 10, 540)
    print("label repeat history plus_bit saving_pct")
    main = average(result)
    line("primary", main)
    line("equal rows", losses[use].mean(axis=0))
    print("group n history plus_bit saving_pct omit_pct")
    changes, deletion = [], []
    for g in tested:
        here = average(result, groups == g)
        changes.append(gain(here))
        deletion.append(gain(average(result, groups != g)))
        print(g, sum(use & (groups == g)), f"{here[1]:.8f} {here[2]:.8f}",
              f"{changes[-1]:+.8f} {deletion[-1]:+.8f}")
    print("day test_n raw_bit_coefficient")
    for d, c in coefficients.items():
        print(d, sum(use & (days == d)), f"{c:+.8f}")
    wins = sum(c > 0 for c in changes)
    passed = gain(main) >= 1 and main[2] < main[0] and wins*4 >= 3*len(tested) and min(deletion) > 0
    print("wins", wins, "of", len(tested), "DPL-02 gate", bool(passed))
    print("PASS standardization, chronology, group separation and augmented least squares")


def controls(rows):
    cue = np.array([r.bit for r in rows])
    tags = np.array([r.tag for r in rows])
    earlier = np.array([r.early for r in rows])
    constant = average(score(rows, cue, fixture="constant"))
    planted = gain(average(score(rows, cue, fixture="planted")))
    assert max(constant[1:]) < 1e-20 and planted >= 90
    print(f"constant zero, planted saving_pct {planted:.8f}")
    main = score(rows, cue)
    days, groups, losses, _ = main
    valid = np.isfinite(losses[:, 1])
    original = gain(average(main))
    print("label repeat history plus_bit saving_pct")
    tests = []
    for j, name in enumerate(("common", "minus_half", "plus_half")):
        loss = average(score(rows, cue, window=j, common=True))
        tests.append(gain(loss))
        line(name, loss)
    loss = average(score(rows, earlier))
    tests.append(gain(loss))
    line("10ms_earlier", loss)
    print("10ms changes on test", sum((cue != earlier) & valid))
    single = [d for d in set(days[valid]) if len(set(tags[(days == d) & valid])) == 1]
    select = np.isin(days, single)
    print("single-tag rows dates groups", sum(select & valid), len(single), len(set(groups[select & valid])))
    line("single-tag", average(main, select))
    order = [sorted(np.flatnonzero(tags == tag), key=lambda i: (rows[i].gap, rows[i].issue, rows[i].line))
             for tag in sorted(set(tags))]
    rivals = []
    for j in range(1, 20):
        alt = cue.copy()
        for idx in order:
            alt[idx] = np.roll(cue[idx], j*len(idx)//20)
        other = score(rows, alt)
        assert np.allclose(main[2][:, :2], other[2][:, :2], rtol=0, atol=1e-12, equal_nan=True)
        rivals.append(gain(average(other)))
    print("rotated saving_pct", *(f"{v:+.6f}" for v in rivals))
    print("at least original", sum(x >= original for x in rivals), "of", len(rivals))
    print("DPL-03 gate", bool(min(tests) > 0 and original > max(rivals)))
    print("PASS complete refits, chronological transformations and unchanged history scores")


if __name__ == "__main__":
    assert __debug__
    base, folder, stage = sys.argv[1:]
    rows, _ = load(base, folder)
    {"primary": primary, "controls": controls}[stage](rows)
