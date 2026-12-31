"""FL273. Does the first interval add information at the second click?"""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from hashlib import sha1
from itertools import product
import math
from pathlib import Path
from statistics import median
import subprocess
import sys
from types import ModuleType

import numpy as np

PIN = "6a4dfeee4d2a58659550c25a79d2cbf96cd82f4e"


def parent():
    b = subprocess.check_output(["git", "cat-file", "blob", PIN])
    assert sha1(b"blob %d\0" % len(b)+b).hexdigest() == PIN
    m = ModuleType("parent")
    m.__file__ = "recheck-coda-first-search-beat/score.py"
    exec(compile(b, m.__file__, "exec"), vars(m))
    m.self_test()
    return m


def blocks(m, tags, file):
    names = defaultdict(set)
    for row in m.rows(file):
        tag = row["Tag"].strip()
        if tag in m.DATES:
            names[tag].add(row["Name"].strip().upper())
    assert set(names) == set(m.DATES) and all(len(v) == 1 and "" not in v for v in names.values())
    labels = {k:k for k in names}
    for i, j in product(names, repeat=2):
        if m.DATES[i] == m.DATES[j] or names[i] == names[j]:
            take, drop = sorted([labels[i], labels[j]])
            labels = {k:take if v == drop else v for k, v in labels.items()}
    assert labels["sw091b"] == labels["sw091a"] == labels["sw097a"]
    return np.array([labels[k] for k in tags])


def sample(retag, clall, codas):
    m = parent()
    source, raw = m.load(retag, clall, codas)
    cases, _ = m.audit(source, raw)
    eligible = sorted((c for c in cases if "real" in c),
                      key=lambda c:(c["tag"], c["event"]["q"], c["row"]))
    assert len(cases) == 36 and len(eligible) == 29
    assert all(c["real"]["witness"] and "control" not in c and "lead" not in c for c in eligible)
    times = {k:[r[0] for r in v] for k, v in raw.items()}
    names, dates, features, fraction, outcome, guard = [], [], [], [], [], []
    for c in eligible:
        tag, data = c["tag"], c["event"]
        seq = times[tag]
        a, b, q = (data[k] for k in ("a", "b", "q"))
        period, z, speed, _ = data["features"]
        pre = sorted(set(x for x in seq if x < a))[-5:]
        gaps = np.diff(pre)
        t = min(x for x in seq if x > q)
        assert len(pre) == 5 and pre[-1] == b < a < q < b+period
        assert median(gaps) == period and (t-b)/period == c["real"]["returns_cycles"][0]
        phase = (q-b)/period
        features.append([*(gaps/period-1), math.log(period), z/100, speed, phase, phase**2])
        fraction.append((q-a)/(q-b))
        outcome.append((t-b)/period-1)
        dates.append(c["date"])
        names.append(tag)
        guard.append(c["source_concern"] is None and c["real"]["stress_eligible"]
                     and not c["real"]["collision"]["0.05"])
    assert sum(guard) == 14 and len(set(dates)) == 7
    groups = blocks(m, names, retag)
    return (np.array(features), np.array(fraction), np.array(outcome),
            np.array(dates), groups, np.array(guard), eligible, times, m)


def rotations(eligible, times, m, frac):
    pieces = []
    counts = []
    cursor = 0
    for tag, size in sorted(Counter(c["tag"] for c in eligible).items()):
        seq = times[tag]
        unique = sorted(set(seq))
        part = eligible[cursor:cursor+size]
        assert all(c["tag"] == tag for c in part)
        def valid(c, value):
            q, b = c["event"]["q"], c["event"]["b"]
            a = q-value*(q-b)
            concern = tag in m.PARTNER_EXCLUSIONS or (tag == "sw090b" and 28480 <= a <= 28500)
            j = bisect_left(unique, a)
            return (b < a < q and q-a <= 1 and j >= 5 and unique[j-1] == b
                    and unique[j-5] >= a-10 and bisect_right(unique, q) == j
                    and m.parent_gate(seq, a) and concern == (c["source_concern"] is not None))
        vals = frac[cursor:cursor+size]
        allowed = []
        for i in range(size):
            z = np.roll(vals, i)
            if all(valid(c, v) for c, v in zip(part, z)):
                allowed.append(z)
        assert np.array_equal(allowed[0], vals)
        counts.append((size, len(allowed)))
        pieces.append(allowed)
        cursor += size
    print("tag sizes and admissible rotations", counts)
    schedules = np.array([np.concatenate(v) for v in product(*pieces)])
    assert np.array_equal(schedules[0], frac)
    print("schedules, unique", len(schedules), len(np.unique(schedules, axis=0)))
    return schedules


def weights(dates):
    n = Counter(dates)
    return np.array([1/(len(n)*n[d]) for d in dates])


def solve(x, targets, w, check):
    # Separate scaling for every candidate and fold. Stack targets by column.
    mu = w @ x
    sd = np.sqrt(w @ ((x-mu)**2))
    scaled = np.where(sd < 1e-10, 0., (x-mu)/np.maximum(sd, 1e-10))
    z = np.column_stack([np.ones(len(w)), scaled])
    penalty = np.diag([0.]+[.5]*x.shape[1])
    coeff = np.linalg.solve((z.T*w) @ z+penalty**2, (z.T*w) @ targets)
    if check:
        train = w > 0
        design = np.vstack([np.sqrt(w[train, None])*z[train], penalty])
        responses = np.vstack([np.sqrt(w[train, None])*targets[train],
                               np.zeros((z.shape[1], targets.shape[1]))])
        alt = np.linalg.lstsq(design, responses, rcond=None)[0]
        np.testing.assert_allclose(coeff, alt, atol=1e-11, rtol=1e-11)
    return z @ coeff


def predict(x, dates, groups, targets, extra, verify=False):
    pred = np.full_like(targets, np.nan)
    features = x if extra is None else np.column_stack([x, extra])
    for block in sorted(set(groups)):
        leave = groups == block
        w = np.zeros(len(dates))
        w[~leave] = weights(dates[~leave])
        assert not set(dates[~leave]) & set(dates[leave])
        pred[leave] = solve(features, targets, w, verify)[leave]
    assert np.isfinite(pred).all()
    return np.maximum(pred, x[:, -2, None]-1)


def fit(x, dates, groups, targets, extra):
    a = predict(x, dates, groups, targets, None, True)
    b = predict(x, dates, groups, targets, extra, True)
    return np.stack([np.zeros_like(a), a, b], axis=-1)


def rmse(dates, targets, fit):
    err = (fit-targets[:, :, None])**2
    return np.sqrt(np.einsum("i,ijk->jk", weights(dates), err))


def show(label, vals):
    a, b, c = vals
    print(label, *(f"{x:.7f}" for x in [a, b, c, a-c, b-c]))


def main(retag, clall, codas):
    assert __debug__
    x, f, y, d, g, safe, rows, times, m = sample(retag, clall, codas)
    assert len(set(d[safe])) == 3
    print("candidates, eligible, dates, grouped folds, guarded, guarded dates",
          36, len(rows), len(set(d)), len(set(g)), sum(safe), len(set(d[safe])))
    schedules = rotations(rows, times, m, f)
    targets = np.column_stack([y, np.zeros(len(y)), .20*f])
    values = fit(x, d, g, targets, f)
    scores = rmse(d, targets, values)
    print("RMSE/cycle beat history added, savings vs beat and history")
    for label, score in zip(("recorded", "constant", "planted"), scores):
        show(label, score)
    guarded = rmse(d[safe], targets[safe], values[safe])[0]
    show("guarded", guarded)
    omissions = []
    for day in sorted(set(d)):
        test = d == day
        show(f"{day} n={sum(test)}", rmse(d[test], targets[test], values[test])[0])
        keep = ~test
        refit = fit(x[keep], d[keep], g[keep], targets[keep], f[keep])
        drop = rmse(d[keep], targets[keep], refit)[0]
        omissions.append(drop)
        show("without-"+day, drop)
    controls = []
    for j, shifted in enumerate(schedules):
        pred = predict(x, d, g, targets, shifted, j in (0, len(schedules)-1))
        controls.append(np.sqrt(weights(d) @ ((pred-targets)**2)))
    controls = np.array(controls)
    np.testing.assert_allclose(controls[0], scores[:, 2], atol=1e-12)
    count = np.sum(controls > scores[:, 2]+1e-12, axis=0)
    print("strictly beaten among rotations, recorded constant planted", *count)
    practical = np.min(scores[:, :2], axis=1)-scores[:, 2] >= .01
    placement = (len(controls) >= 100) & (count >= .95*len(controls))
    stability = all(min(a, b) > c for a, b, c in [*omissions, guarded])
    sample_ok = len(y) >= 20 and len(set(g)) >= 4 and sum(safe) >= 10 and len(set(d[safe])) >= 3
    null_ok = max(abs(scores[1])) <= 1e-12
    calibration = null_ok and practical[2] and placement[2]
    print("support, practical, stability, placement, calibration, joint",
          sample_ok, practical[0], stability, placement[0], calibration,
          sample_ok and practical[0] and stability and placement[0] and calibration)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
