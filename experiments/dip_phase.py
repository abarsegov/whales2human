"""DP090-01. Test one published pressure decision with the original S06 samples."""
import csv
import hashlib
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat
from dip_verify import verify

PINS = {
    "a": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "b": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "retag": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "stays": "3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82",
}
C = 27689
METHODS = {"linear": 14497.2, "nearest": 14497, "whole": 14500}


def check(path, key):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[key]:
        raise ValueError("Input differs: " + key)
    return path


def read(mat_folder, retag, stays):
    mats = [loadmat(check(mat_folder / f"sw15_090{k}prh10.mat", k),
                    variable_names=["fs", "p", "A"]) for k in "ab"]
    assert all(float(m["fs"].item()) == 10 for m in mats)
    a, b = (m["p"].ravel().astype(float) for m in mats)
    accel = mats[1]["A"].astype(float)
    with check(retag, "retag").open(encoding="utf-8-sig", newline="") as f:
        calls = [r for r in csv.DictReader(f) if r["Tag"] == "sw090b"]
    with check(stays, "stays").open(encoding="utf-8-sig", newline="") as f:
        levels = sorted([r for r in csv.DictReader(f) if r["tag"] == "sw15_090b"],
                        key=lambda r: int(r["from_s"]))
    assert len(levels) == 2 and int(levels[0]["to_s"]) < C - 12 < C + 12 < int(levels[1]["from_s"])
    vectors = np.array([[float(r["forward_" + d]) for d in "xyz"] for r in levels])
    return a, b, accel, calls, vectors


def issue(b, calls):
    z = b[:324230:10]
    on = np.r_[False, z >= 10, False].astype(int)
    starts, stops = (np.flatnonzero(np.diff(on) == k) for k in (1, -1))
    assert z[C - 1] < 10 <= z[C]
    returns = [j for i, j in zip(starts, stops) if 60 < i < j < C and max(z[i:j]) >= 200]
    last = max(returns)
    t = int(last + ((C - last) // 10) * 10)
    assert 60 <= t - last <= 2400 and t >= 300 and z[t - 1] < 10
    assert t + 609 < len(z) and np.all(z[t:C] < 10)
    run = z[C:C + 601]
    until = next((k for k, x in enumerate(run) if x < 10), len(run))
    assert max(run[:until]) < 200
    ends = [(float(r["TsTo"]) + float(r["Duration"]), r["Focal"]) for r in calls]
    flags = [label for s, label in ends if t - 61 < s <= t - 1]
    assert flags and all(label == "0.0" for s, label in ends if t - 301 < s <= t - 1)
    print("tick derived, crossing offset (s)", C - t, "recent ends", len(flags), "all non-focal")
    return t


def pressures(a, b, t, phase, methods=METHODS):
    base = 10 * (t - 1)
    if phase == 10:
        ix = np.r_[base, np.arange(10 * t, 10 * t + 100)]
    else:
        ix = base + phase + np.arange(11) * 10
    z = b[ix]
    assert np.isfinite(z).all()
    crossed = np.flatnonzero((z[:-1] < 10) & (z[1:] >= 10)) + 1
    out = {"j": int(ix[crossed[0]]) if len(crossed) else None}
    for key in methods:
        delta = METHODS[key]
        v = np.interp(ix + delta, np.arange(len(a)), a)
        assert np.isfinite(v).all()
        out[key] = None
        if z[0] >= 10 or not len(crossed) or v[0] >= 10 or v.max() >= 20:
            continue
        j = crossed[0]
        stop = next((k for k in range(j, len(z)) if z[k] < 10), len(z))
        out[key] = max(z[j:stop] - np.maximum(0, v[j:stop] - v[0]))
    return out


def angle(x):
    return np.degrees(np.arcsin(np.clip(x, -1, 1)))


def blocks(values):
    return np.median(values.reshape(3, 10, -1), axis=1).max(axis=0)


def vectors_at(accel, j):
    m = accel[j - 30:j]
    assert m.shape == (30, 3) and np.isfinite(m).all()
    return m / np.linalg.norm(m, axis=1, keepdims=True)


def envelope(accel, j, axes):
    # The physical axis is unit length. Use the rounded CSV as-is for the parent check.
    u, v = axes / np.linalg.norm(axes, axis=1, keepdims=True)
    arc = np.arccos(np.clip(u @ v, -1, 1))
    basis = (v - u * (u @ v)) / np.sin(arc)
    samples = vectors_at(accel, j)
    x, y = samples @ u, samples @ basis
    where = np.arctan2(y, x)
    best = np.maximum(x, samples @ v)
    best = np.where((0 <= where) & (where <= arc), np.hypot(x, y), best)
    # Every point of the arc is within half a grid step of a tested direction.
    grid = np.linspace(0, arc, 4097)
    trial = np.cos(grid[:, None]) * u + np.sin(grid[:, None]) * basis
    check_grid = (samples @ trial.T).max(axis=1)
    assert np.max(abs(check_grid - best)) <= arc / 8192 + 1e-12
    before, after = blocks(angle(samples @ axes.T))
    return before, after, blocks(angle(best)).item()


def main():
    if not __debug__:
        raise RuntimeError("This replay requires assertions")
    a, b, accel, calls, axes = read(*map(Path, sys.argv[1:]))
    t = issue(b, calls)
    original = pressures(a, b, t, 0, ("whole",))
    assert original["j"] == 10 * C
    tilt = blocks(angle(vectors_at(accel, 10 * C) @ axes.T))
    print("archive check %.2f m, worst medians %.1f %.1f deg" % (original["whole"], *tilt))
    assert round(original["whole"], 2) == 10.13
    assert np.all(np.round(tilt, 1) == [-22.2, -11.7])

    expected = verify(a, b, t)
    print("phase_s  relative_crossing_s   linear_m  nearest_m   whole_m   earlier_deg later_deg upper_deg")
    traces = []
    for phase, target in enumerate(expected):
        out = pressures(a, b, t, phase)
        for key, value in out.items():
            if value is None or target[key] is None:
                assert value is target[key]
            else:
                assert abs(value - target[key]) < 1e-8
        j = out["j"]
        pitch = (np.nan,) * 3 if j is None else envelope(accel, j, axes)
        crossing = np.nan if j is None else j / 10 - C
        values = [np.nan if out[k] is None else out[k] for k in METHODS]
        print("%7s %20.2f %10.5f %10.5f %10.5f %11.3f %9.3f %9.3f" %
              ("native" if phase == 10 else str(phase / 10), crossing, *values, *pitch))
        traces.append((values, pitch[-1]))
    for k, method in enumerate(METHODS):
        z = np.array([row[0][k] for row in traces[:10]])
        ok = np.array([row[1] <= -5 for row in traces[:10]])
        print(method, "eligible pressure_pass tilt_certified both", np.isfinite(z).sum(),
              (z >= 10).sum(), ok.sum(), ((z >= 10) & ok).sum())
    order = []
    for p, delta in ((b, 0), (a, 14497.2)):
        ix = np.arange(int(np.ceil(t * 10 + delta)), int(np.ceil((t + 10) * 10 + delta)))
        crossings = ix[(p[ix - 1] < 10) & (p[ix] >= 10)]
        if len(crossings):
            order.append((crossings[0] - delta) / 10)
    print("first native threshold A minus B (s)", "%.3f" % (order[1] - order[0])
          if len(order) == 2 else "not both in bin")
    print("Scalar recount agrees, angular grid checked.")


if __name__ == "__main__":
    main()
