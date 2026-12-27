"""Independent scalar verifier for the locked S45 synthetic summaries."""
import argparse
import csv
import math
from pathlib import Path

import numpy as np

AXES = "CZSUHA"
PAIR_FIELDS = "draw axis mask j sync shift excess".split()
EFFECT_FIELDS = "draw axis r0 r1 r2 r3 r4 r5 r6 r7 noise dt dc dp dcp only gap".split()


def pearson(left, right, rotation=0):
    """Positive rotation means right output[t] = right[(t-rotation) % n]."""
    n = len(left)
    if n != len(right) or n < 2:
        raise ValueError("Invalid pair lengths")
    a = [float(left[t]) for t in range(n)]
    b = [float(right[(t - rotation) % n]) for t in range(n)]
    ma, mb = math.fsum(a) / n, math.fsum(b) / n
    da, db = [v - ma for v in a], [v - mb for v in b]
    va = math.fsum(v * v for v in da)
    vb = math.fsum(v * v for v in db)
    if va <= 0 or vb <= 0:
        raise ValueError("Constant track: Pearson is undefined")
    return math.fsum(x * y for x, y in zip(da, db)) / math.sqrt(va * vb)


def toy():
    # An asymmetric nonperiodic toy distinguishes positive from negative lag.
    x = [0., 1., 7., -3., 2., 11., -5.]
    y = [x[(i + 2) % len(x)] for i in range(len(x))]
    assert abs(pearson(x, y, 2) - 1.) < 1e-14
    assert pearson(x, y, -2) < .99
    assert pearson(x, y, 1) < .99
    assert pearson(x, y, 3) < .99
    assert abs(pearson(x, [-v for v in x]) + 1.) < 1e-14
    # Explicit unequal first clocks must retain a constant offset after slicing.
    early = np.arange(460, dtype=np.int64) * 24576000
    late_raw = early + 3000000 - 24576000
    assert np.all(late_raw[1:] - early[:-1] == 3000000)
    assert not np.all(late_raw[:-1] - early[:-1] == 3000000)
    print("PASS toy: signed rotation, adjacent-frame rejection, excluded-first clock")


def rows(path, fields, key_fields):
    result = {}
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != fields:
            raise ValueError(f"Unexpected columns in {path.name}")
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Malformed row in {path.name}")
            key = tuple(row[k] if k == "axis" else int(row[k]) for k in key_fields)
            if key in result:
                raise ValueError(f"Duplicate key in {path.name}: {key}")
            result[key] = row
    return result


def verify(directory):
    with np.load(directory / "s45-tracks.npz", allow_pickle=False) as data:
        if set(data.files) != {"tracks", "ticks"}:
            raise ValueError("Unexpected NPZ fields")
        tracks, ticks = data["tracks"], data["ticks"]
    if tracks.dtype != np.dtype("float64") or tracks.shape != (24, 9, 2, 6, 459):
        raise ValueError("Unexpected tracks dtype or shape")
    if not np.isfinite(tracks).all():
        raise ValueError("Nonfinite tracks")
    if ticks.dtype != np.dtype("int64") or ticks.shape != (2, 459):
        raise ValueError("Unexpected ticks dtype or shape")
    # Python integers avoid accidental int64 wraparound in clock checks.
    for i in range(459):
        if int(ticks[0, i]) - int(ticks[1, i]) != 3000000:
            raise ValueError("Clock offset mismatch")
    for stream in range(2):
        for i in range(1, 459):
            if int(ticks[stream, i]) - int(ticks[stream, i - 1]) != 24576000:
                raise ValueError("Clock cadence mismatch")
    pairs = rows(directory / "s45-pairs.csv", PAIR_FIELDS, ["draw", "axis", "mask", "j"])
    effects = rows(directory / "s45-effects.csv", EFFECT_FIELDS, ["draw", "axis"])
    expected_pairs = {(d, a, m, j) for d in range(24) for a in AXES
                      for m in range(9) for j in (range(8) if m < 8 else [8])}
    expected_effects = {(d, a) for d in range(24) for a in AXES}
    if set(pairs) != expected_pairs or set(effects) != expected_effects:
        raise ValueError("CSV key set mismatch")
    maximum = 0.

    def check(row, field, expected):
        nonlocal maximum
        actual = float(row[field])
        if not math.isfinite(actual):
            raise ValueError(f"Nonfinite CSV value: {field}")
        error = abs(actual - expected)
        maximum = max(maximum, error)
        if error >= 1e-10:
            raise ValueError(f"Numeric mismatch in {field}: absolute error {error:.17g}")

    for d in range(24):
        for ai, axis in enumerate(AXES):
            means = []
            for mask in range(9):
                excesses = []
                for j in (range(8) if mask < 8 else [8]):
                    k = j ^ mask if mask < 8 else 8
                    b, e = tracks[d, j, 0, ai], tracks[d, k, 1, ai]
                    sync, shift = pearson(b, e), pearson(b, e, 229)
                    excess = sync - shift
                    row = pairs[(d, axis, mask, j)]
                    for field, value in zip(("sync", "shift", "excess"), (sync, shift, excess)):
                        check(row, field, value)
                    excesses.append(excess)
                means.append(math.fsum(excesses) / len(excesses))
            expected = means + [means[0] - means[4], means[0] - means[2],
                                means[0] - means[1], means[0] - means[3],
                                means[3], means[3] - means[7]]
            for field, value in zip(EFFECT_FIELDS[2:], expected):
                check(effects[(d, axis)], field, value)
    print(f"PASS: {len(pairs)} pairs, {len(effects)} effects, maximum absolute error {maximum:.17g}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--toy", action="store_true")
    parser.add_argument("--directory", type=Path, default=Path("work"))
    args = parser.parse_args()
    if args.toy:
        toy()
    else:
        verify(args.directory)
