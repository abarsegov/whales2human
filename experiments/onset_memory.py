"""OME-01. A common movement history for fixed, observed and borrowed lags."""
import math
import os
import sys
from pathlib import Path
from typing import NamedTuple

os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np
from scipy.io import loadmat

import ome_check


class Panel(NamedTuple):
    day: np.ndarray
    group: np.ndarray
    dates: tuple
    rate: np.ndarray
    lag: np.ndarray
    bank: np.ndarray
    templates: list
    y: np.ndarray


def fixed(oor, data, t, rate):
    blocks = []
    for j in range(12):
        k = oor.offsets(rate, -5.5-5*j)
        assert max(k) < 0
        blocks.append(oor.harmonic(data[t+k], k, rate, False))
    return np.stack(blocks, axis=1)


def at_lags(oor, data, t, rate):
    # Only the shared historical range is accessed. No candidate depends on a target.
    k = oor.offsets(rate, .5)
    lag = np.arange(int(6*rate), int(60*rate)+1)
    idx = t+k[None, :]-lag[:, None]
    assert idx.min() >= t-math.floor(60.5*rate) and idx.max() < t-.5*rate
    u = k/rate
    a = 2*np.pi*u/5
    design = np.column_stack([np.ones(len(k)), u-u.mean(), np.cos(a), np.sin(a)])
    inverse = np.linalg.pinv(design)
    z = np.einsum("k,rkj->rj", inverse[2]-1j*inverse[3], data[idx]).reshape(len(lag), 2, 3)
    scale = np.linalg.norm(z, axis=-1, keepdims=True)
    return np.divide(z, scale, out=np.zeros_like(z), where=scale >= 1e-12)


def templates(panel, lag, sensor):
    assert lag.shape == panel.lag.shape
    idx = lag-(6*panel.rate[:, None]).astype(int)
    assert idx.min() >= 0
    return np.stack([table[i, sensor] for table, i in zip(panel.templates, idx)])


def project(bank, lag, rate):
    seconds = lag/rate[:, None]
    centre = 3-seconds
    fixed_centres = -3-5*np.arange(12)
    ix = np.argmin(abs(centre[:, :, None]-fixed_centres), axis=-1)
    rot = np.exp(-2j*np.pi*seconds/5)
    return bank[np.arange(len(lag))[:, None], ix]*rot[:, :, None]


def fixture(oor):
    for rate in (10., 12.5):
        t = int(80*rate)
        u = np.arange(t)/rate
        z = np.cos(2*np.pi*u[:, None]/5+np.arange(6))
        bank = fixed(oor, z, t, rate)
        past = at_lags(oor, z, t, rate)
        for sensor in (0, 1):
            for lag in ((int(6*rate), int(60*rate)), (int(19*rate)+1, int(8*rate)-1)):
                pred = project(bank[None, sensor], np.array([lag]), np.array([rate]))[0]
                assert np.max(abs(pred-past[np.array(lag)-int(6*rate), sensor])) < 1e-9


def load(root, folder, audit=False):
    sys.path.insert(0, str(Path(root)/"experiments"))
    import onset_order as oor
    import oor_forecast as fc
    files, bounds, starts, _ = oor.sources(root, folder)
    original = oor.load(root, folder)
    dates = tuple(oor.folds(original))
    lookup = {(r.day, r.tick): r for r in original}
    assert len(original) == len(lookup) == 502 and len(dates) == 10
    if audit:
        fixture(oor)
        for sensor, targets in enumerate(((1.01809911, .95944566), (1.00381707, .96112795))):
            scored = fc.score(original, sensor, dates)
            assert len(scored[0]) == 477
            losses = fc.average(scored)[1:3]
            assert max(abs(losses-targets)) < 1e-8
            print("OOR", "AM"[sensor], *(f"{v:.8f}" for v in losses))
        print("day original kept")
    rows = []
    for tag, path in sorted(files.items()):
        key = tag[5:]
        if key == "115b":
            continue
        day = int(tag[2:4])*1000+int(key[:3])
        mat = loadmat(path, variable_names=["A", "M", "fs"], squeeze_me=True)
        data = np.column_stack([mat["A"], mat["M"]])
        rate = float(mat["fs"])
        valid = np.isfinite(data).all(axis=1)
        on, off = bounds[tag]
        ends = [math.ceil(on*rate), min(len(data), math.ceil(min(off, oor.END[key])*rate))]
        if key == "091a":
            ends.insert(1, int(6432*rate))
        have = count = 0
        for left, right in zip(ends, ends[1:]):
            for t, q in oor.schedule(starts[key], rate, left, right, valid):
                r = lookup.pop((day, t))
                count += 1
                first = t-math.floor(60.5*rate)
                stop = t+math.ceil(-.5*rate)
                if first < left or not valid[first:stop].all():
                    continue
                have += 1
                prefix = data[:t]
                bank = fixed(oor, prefix, t, rate)
                table = at_lags(oor, prefix, t, rate)
                lags = np.array([t-q[0], t-q[-1]])
                assert np.max(abs(bank[:, :3]-r.x[:, :3])) < 1e-9
                true = table[lags-int(6*rate)].transpose(1, 0, 2)
                assert np.max(abs(true-r.x[:, 3:5])) < 1e-9
                if audit:
                    assert np.max(abs(bank-ome_check.bank(prefix, rate))) < 1e-9
                    # Change every sample from t onward in a bounded copy of the segment.
                    alt = data[first:min(t+int(6*rate), right)].copy()
                    cut = t-first
                    alt[cut:] = np.nan
                    assert np.array_equal(bank, fixed(oor, alt, cut, rate))
                    assert np.array_equal(table, at_lags(oor, alt, cut, rate))
                rows.append((day, r.group, rate, lags, bank, table, r.y))
        if audit:
            print(day, count, have)
    assert not lookup
    days, groups, rates, lags, banks, tables, targets = zip(*rows)
    return Panel(np.array(days), np.array(groups), dates, np.array(rates), np.stack(lags),
                 np.stack(banks), list(tables), np.stack(targets))


if __name__ == "__main__":
    assert __debug__
    d = load(*sys.argv[1:], audit=True)
    held = np.isin(d.day, d.dates)
    print("held", held.sum(), "of 477", "retention", held.sum() >= .95*477)
    print("PASS native clocks, independent bank and original templates, steady phase, future perturbation")
