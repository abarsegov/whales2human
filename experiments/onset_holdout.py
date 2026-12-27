"""OPC-02 and OPC-03. Withhold complete linked groups and refit label controls."""
import os
import sys
from itertools import product

os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

import opc_pressure_check as onset_check
from onset_curve import load, weights, NAMES


def history(windows, direction, placebo):
    def interval(k):
        _, v, a, z = np.moveaxis(windows[:, :, k, :], -1, 0)
        return [v, abs(v), a, z]

    i = 0 if placebo else 1
    cols = [windows[:, :, i, 0], *interval(0)]
    if not placebo:
        cols += interval(1) + [direction]
    return np.stack(cols, axis=-1).reshape(-1, len(cols))


def fit(x, y, w, test):
    assert abs(w.sum()-1) < 1e-12
    mu = w@x
    scale = np.sqrt(w@((x-mu)**2))
    scale[scale < 1e-12] = 1.
    z = (x-mu)/scale
    avg = w@y
    beta = np.linalg.solve(z.T@(z*w[:, None]) + .01*np.eye(z.shape[1]), z.T@(w*(y-avg)))
    prediction = np.maximum(0., avg+((test-mu)/scale)@beta)
    independent = onset_check.forecast(x, y, w, test)
    assert np.max(abs(independent-prediction)) < 1e-9
    return prediction, beta[-1]/scale[-1]


def score(data, endpoint=2, omit=None, swaps=(), fixture=None):
    day, group, _, windows, direction = data
    used = np.ones(len(day), bool) if omit is None else group != omit
    y = windows[:, :, endpoint, 3].ravel()
    cue = np.tile([1., 0.], len(day))
    if fixture == "flat":
        y = np.full(len(cue), 2.)
    elif fixture == "plant":
        y = 2. - cue
    flip = np.repeat(np.isin(group, list(swaps)), 2)
    indicator = np.where(flip, 1.-cue, cue)
    x = history(windows, direction, endpoint == 1)
    probe = windows.copy()
    probe[:, :, endpoint:, :] = np.nan
    assert np.array_equal(history(probe, direction, endpoint == 1), x)
    augmented = np.column_stack([x, indicator])
    naive = windows[:, :, 0 if endpoint == 1 else 1, 3].ravel()
    result = []
    for name in sorted(set(group[used])):
        held = used & (group == name)
        other = used & ~held
        assert set(day[held]).isdisjoint(day[other])
        train, test = np.repeat(other, 2), np.repeat(held, 2)
        w = np.repeat(weights(day, group, other)/2, 2)[train]
        check, _ = fit(x[train], y[train], w, x[test])
        prediction, slope = fit(augmented[train], y[train], w, augmented[test])
        wt = np.repeat(weights(day, group, held)/2, 2)[test]
        losses = [wt@((y[test]-p)**2) for p in (naive[test], check, prediction)]
        result.append([*losses, slope])
    return np.asarray(result)


def gain(rows):
    return 100*(1-rows[:, 2].mean()/rows[:, 1].mean())


def report(label, rows):
    print(label, "repeat, history, plus_cue, saving_pct, wins, negative_slopes",
          *(f"{x:.9f}" for x in rows[:, :3].mean(axis=0)), f"{gain(rows):+.8f}",
          sum(rows[:, 2] < rows[:, 1]), sum(rows[:, 3] < 0))


def primary(data):
    rows = score(data)
    report("F", rows)
    print("held repeat history plus_cue raw_slope saving_pct remove_refit_pct")
    refits = []
    for name, row in zip(NAMES, rows, strict=True):
        refits.append(gain(score(data, omit=name)))
        print(name, *(f"{x:.8f}" for x in row), f"{gain(row[None, :]):+.8f}", f"{refits[-1]:+.8f}")
    gate = (gain(rows) >= 1 and rows[:, 2].mean() < rows[:, 0].mean() and
            np.all(rows[:, 3] < 0) and sum(rows[:, 2] < rows[:, 1]) >= 5 and min(refits) > 0)
    print("OPC-02 prediction conditions", bool(gate))
    report("placebo", score(data, endpoint=1))
    print("PASS group and date separation, masked targets, independent augmented fits")


def challenge(data):
    flat = score(data, fixture="flat")
    planted = score(data, fixture="plant")
    assert np.max(abs(flat[:, 1:3])) < 1e-20
    assert gain(planted) >= 90 and np.all(planted[:, 3] < 0)
    print(f"controls zero error on flat, planted saving_pct {gain(planted):.8f}")
    rows = score(data)
    placebo = score(data, endpoint=1)
    earlier, later = [score(data, endpoint=i) for i in (3, 4)]
    for k, q in zip(("primary", "placebo", "minus_half", "plus_half"), (rows, placebo, earlier, later)):
        report(k, q)
    swaps = []
    for flags in product((False, True), repeat=len(NAMES)):
        swap = [name for name, flag in zip(NAMES, flags) if flag]
        swaps.append(gain(score(data, swaps=swap)))
    assert np.allclose(swaps, swaps[::-1], rtol=0, atol=1e-10)
    same = sum(abs(x-gain(rows)) <= 1e-10 for x in swaps)
    better = sum(x > gain(rows)+1e-10 for x in swaps)
    print("swaps total better tied min median max", len(swaps), better, same,
          *(f"{v:+.8f}" for v in (min(swaps), np.median(swaps), max(swaps))))
    passed = (min(gain(earlier), gain(later)) > 0 and gain(rows) > gain(placebo)
              and same == 2 and better == 0)
    print("OPC-03 control conditions", bool(passed))
    print("PASS all 64 complete refits, complements, independent augmented predictions and fixtures")


if __name__ == "__main__":
    assert __debug__
    base, source, stage = sys.argv[1:]
    {"primary": primary, "controls": challenge}[stage](load(base, source))
