"""OOR-03. Group exchanges, artificial positive case and common sample masks."""
import csv
from fractions import Fraction as F
from itertools import combinations, product
import math
import sys

import onset_order as data
import oor_forecast as forecast
import numpy as np


def bad_samples(path, key, rate, length):
    bad = np.zeros(length, dtype=bool)
    with path.open() as f:
        for r in csv.DictReader(f):
            if r["Tag"][-4:] != key:
                continue
            time = F(r["TsTo"])
            for i in range(min(max(1, int(r["nClicks"])), 41)):
                if i:
                    try:
                        delta = F(r["ICI"+str(i)])
                    except (ValueError, ZeroDivisionError):
                        break
                    if delta <= 0:
                        break
                    time += delta
                k = math.floor(time*F(rate)+F(1, 2))
                if 0 <= k < length:
                    bad[max(0, k-1):k+2] = True
    return bad


def steady():
    rate = 10.
    phase = 2*np.pi*np.arange(400)/(5*rate)
    v = np.column_stack([np.cos(phase), np.sin(phase), np.sin(phase+.2)])
    values = np.column_stack([v, v])
    k = data.offsets(rate, .5)
    anchors = (0, 30, 70, 120)
    z = [data.harmonic(values[i+k], k, rate, True)[0] for i in data.templates(anchors)]

    def pairs(series):
        return np.mean([np.vdot(a, b).real for a, b in combinations(series, 2)])

    delta = abs(pairs(z[:4])-pairs(z[:2]+z[4:]))
    change = np.linalg.norm((z[2]+z[3]-z[4]-z[5])/2)
    assert delta < 1e-10 and change > .1
    print("steady same pair agreement, interior vector difference", f"{change:.6f}")
    # The same illustrative clock, with a fixed future onset at 20 s.
    target = data.harmonic(values[200+k], k, rate, True)[0]
    actual = np.vdot((z[2]+z[3])/2, target).real
    mirror = np.vdot((z[4]+z[5])/2, target).real
    assert abs(actual-np.cos(6*np.pi/5)) < 1e-10
    assert abs(mirror-(1+np.cos(18*np.pi/5))/2) < 1e-10
    print("steady agreement with 20s target", f"{actual:.6f}", f"{mirror:.6f}")


def report(root, folder):
    steady()
    rows = data.load(root, folder)
    dates = tuple(data.folds(rows))
    groups = sorted({r.group for r in rows})
    reference = forecast.score(rows, 0, dates)
    day, group, loss = reference
    rot = np.array([[.6, .8, 0.], [-.8, .6, 0.], [0., 0., 1.]])
    for sensor in (0, 1):
        raw = forecast.score(rows, sensor, dates)[2]
        rotated = forecast.score(rows, sensor, dates, rotation=rot)[2]
        assert np.max(abs(rotated-raw)) < 1e-9
    main = forecast.average(reference)
    obs = main[3]-main[4]
    diffs = []
    for mask in product((0, 1), repeat=len(groups)):
        swap = [g for g, flag in zip(groups, mask) if flag]
        value = forecast.average(forecast.score(rows, 0, dates, swap=swap))
        diffs.append(value[3]-value[4])
    assert abs(diffs[0]-obs) < 1e-10
    assert max(abs(np.array(diffs)+diffs[::-1])) < 1e-10
    count = sum(v >= obs-1e-10 for v in diffs)
    print("swaps all_groups observed_difference as_large total", len(groups),
          f"{obs:+.9f}", count, len(diffs))
    print("panel n zero recent endpoints reversed actual vs_end_pct vs_rev_pct")
    planted = forecast.average(forecast.score(rows, 0, dates, plant=True))
    forecast.line("artificial_A", len(day), planted)
    masked = data.load(root, folder, masker=bad_samples)
    keys = {(r.day, r.tick) for r in masked}
    raw = [r for r in rows if (r.day, r.tick) in keys]
    assert [(r.day, r.tick) for r in raw] == [(r.day, r.tick) for r in masked]
    print("matched_test_by_date", [(d, sum(r.day == d for r in masked)) for d in dates])
    print("matched_training_by_date", [(d, sum(r.day < d and r.group != data.GROUP[d % 1000]
                                               for r in masked)) for d in dates])
    for sensor, name in enumerate("AM"):
        matched = forecast.score(raw, sensor, dates)
        clean = forecast.score(masked, sensor, dates)
        assert np.array_equal(matched[0], clean[0])
        retained = len(clean[0])
        forecast.line("same_rows_"+name, retained, forecast.average(matched))
        forecast.line("masked_"+name, retained, forecast.average(clean))
        if sensor == 0:
            mask_ok = retained >= .7*len(day) and min(forecast.gains(forecast.average(clean))) > 0
    print("swap_gate plant_gate mask_gate", count*10 <= len(diffs),
          min(forecast.gains(planted)) >= 10, mask_ok)
    print("PASS rotation, complementary swaps, matched rows")


if __name__ == "__main__":
    assert __debug__
    report(*sys.argv[1:])
