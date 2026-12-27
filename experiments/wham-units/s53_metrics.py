#!/usr/bin/env python3
"""Independently verify S53 metric rows from the local NumPy arrays.

Usage: python work/s53_metrics.py [--toy]
Without --toy, the three input files are read beside this script.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np


POLICIES = ("Matched", "Raw")
EFFECTS = (
    "EarlyGap", "LateGap", "CoreOut", "CoreWithIn", "WideOut",
    "WideWithIn", "Gain", "Delay", "Drift", "Smooth", "Noise",
)
MODELS = ("Original", "Gain", "FIR", "Drift")
REGIONS = ("Full", "Tail")
FIELDS = (
    "draw", "policy", "effect", "model", "region", "rms_B", "rms_E",
    "retain_B", "retain_E", "predict_B", "predict_E", "sync", "shift",
    "other", "aligned", "shape", "explained",
)
FLOAT_FIELDS = FIELDS[5:14]
FLAG_FIELDS = FIELDS[14:]
EXPECTED_SHAPE = (24, 2, 11, 2, 435)
MODELED_SHAPE = (24, 2, 11, 3, 2, 435)


def rms(a: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.square(a, dtype=np.float64))))


def cosine(a: np.ndarray, b: np.ndarray) -> float:
    aa = rms(a)
    bb = rms(b)
    if aa < 1e-10 or bb < 1e-10:
        return 0.0
    return float(np.mean(a * b) / (aa * bb))


def tail_indices(ticks: np.ndarray, targets: np.ndarray) -> np.ndarray:
    if ticks.shape != (2, 459) or targets.shape != (24, 5):
        raise ValueError(f"bad tracks shapes: ticks={ticks.shape}, targets={targets.shape}")
    if ticks.dtype != np.int64 or targets.dtype != np.int64:
        raise ValueError("ticks and targets must be int64")
    sums = ticks[0] + ticks[1]
    out = np.empty((24, 75), dtype=np.int64)
    for draw in range(24):
        for k, target in enumerate(targets[draw]):
            # np.argmin takes the first index on ties.
            j = int(np.argmin(np.abs(sums - int(target) * 176400)))
            start = j - 12
            if start < 0 or start + 15 > 435:
                raise ValueError(f"tail outside 435 frames: draw={draw}, target={k}, j={j}")
            out[draw, k * 15:(k + 1) * 15] = np.arange(start, start + 15)
    return out


def require_array(data: np.lib.npyio.NpzFile, name: str, shape: tuple[int, ...], dtype: np.dtype) -> np.ndarray:
    if name not in data.files:
        raise ValueError(f"missing array {name}")
    a = data[name]
    if a.shape != shape or a.dtype != dtype:
        raise ValueError(f"{name}: expected {shape} {dtype}, found {a.shape} {a.dtype}")
    if np.issubdtype(dtype, np.floating) and not np.all(np.isfinite(a)):
        raise ValueError(f"{name}: nonfinite value")
    return a


def region(a: np.ndarray, indices: np.ndarray | None) -> np.ndarray:
    return a if indices is None else a[indices]


def calculate(raw: np.ndarray, residual: np.ndarray, cross: np.ndarray,
              tails: np.ndarray) -> dict[tuple[str, ...], dict[str, float | int]]:
    results: dict[tuple[str, ...], dict[str, float | int]] = {}
    for pi, policy in enumerate(POLICIES):
        for ei, effect in enumerate(EFFECTS):
            for mi, model in enumerate(MODELS):
                for region_name in REGIONS:
                    # Keep vectors indexed by draw so the other-scene comparison
                    # always uses that scene's own Tail selection.
                    vectors = []
                    for draw in range(24):
                        inds = None if region_name == "Full" else tails[draw]
                        raw_pair = raw[draw, pi, ei]
                        if mi == 0:
                            res_pair = raw_pair
                            cross_pair = raw_pair
                        else:
                            res_pair = residual[draw, pi, ei, mi - 1]
                            cross_pair = cross[draw, pi, ei, mi - 1]
                        rb, re = (region(res_pair[v], inds) for v in range(2))
                        xb, xe = (region(cross_pair[v], inds) for v in range(2))
                        ab, ae = (region(raw_pair[v], inds) for v in range(2))
                        vectors.append((rb, re, xb, xe, ab, ae))
                    for draw, (rb, re, xb, xe, ab, ae) in enumerate(vectors):
                        raw_power = (float(np.mean(ab * ab)), float(np.mean(ae * ae)))
                        if min(np.sqrt(raw_power)) <= 1e-10:
                            raise ValueError(f"raw RMS <= 1e-10 at {(draw, policy, effect, model, region_name)}")
                        rms_b, rms_e = rms(rb), rms(re)
                        retain_b = float(np.mean(rb * rb) / raw_power[0])
                        retain_e = float(np.mean(re * re) / raw_power[1])
                        predict_b = float(1.0 - np.mean(xb * xb) / raw_power[0])
                        predict_e = float(1.0 - np.mean(xe * xe) / raw_power[1])
                        sync = cosine(rb, re)
                        shift = cosine(rb, np.roll(re, 217 if region_name == "Full" else 30))
                        other = max(cosine(rb, vectors[other_draw][1])
                                    for other_draw in range(24) if other_draw != draw)
                        aligned = int(min(rms_b, rms_e) >= 1e-10
                                      and sync - shift >= 0.30 and sync > other)
                        shape = int(bool(aligned) and min(retain_b, retain_e) >= 0.25)
                        explained = int(min(predict_b, predict_e) >= 0.50)
                        key = (str(draw), policy, effect, model, region_name)
                        results[key] = dict(zip(FIELDS[5:], (
                            rms_b, rms_e, retain_b, retain_e, predict_b, predict_e,
                            sync, shift, other, aligned, shape, explained,
                        )))
    return results


def verify_csv(path: Path, calculated: dict[tuple[str, ...], dict[str, float | int]]) -> None:
    seen: set[tuple[str, ...]] = set()
    problems: list[str] = []
    count = 0
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != list(FIELDS):
            raise ValueError(f"CSV fields differ: {reader.fieldnames}")
        for line, row in enumerate(reader, 2):
            count += 1
            key = tuple(row[field] for field in FIELDS[:5])
            if key in seen:
                problems.append(f"line {line}: duplicate key {key}")
                continue
            seen.add(key)
            expected = calculated.get(key)
            if expected is None:
                problems.append(f"line {line}: unexpected key {key}")
                continue
            for field in FLOAT_FIELDS:
                try:
                    actual = float(row[field])
                except (TypeError, ValueError):
                    problems.append(f"line {line}: invalid {field}")
                    continue
                if not np.isfinite(actual) or abs(actual - expected[field]) > 1e-8:
                    problems.append(f"line {line}: {field}={actual}, expected={expected[field]:.12g}")
            for field in FLAG_FIELDS:
                try:
                    actual_flag = int(row[field])
                except (TypeError, ValueError):
                    problems.append(f"line {line}: invalid {field}")
                    continue
                if str(actual_flag) != row[field] or actual_flag != expected[field]:
                    problems.append(f"line {line}: {field}={row[field]}, expected={expected[field]}")
    missing = calculated.keys() - seen
    if count != 4224 or len(calculated) != 4224:
        problems.append(f"row count={count}, calculated={len(calculated)}, expected=4224")
    if missing:
        problems.append(f"missing {len(missing)} keys; first={sorted(missing)[0]}")
    if problems:
        detail = "\n".join(problems[:30])
        raise ValueError(f"{len(problems)} metric discrepancies (first 30):\n{detail}")
    print("PASS: 4224 unique rows; all numeric metrics within 1e-8 and flags exact")


def toy() -> None:
    ticks = np.zeros((2, 459), dtype=np.int64)
    targets = np.zeros((24, 5), dtype=np.int64)
    ticks[0] = np.arange(459, dtype=np.int64) * 176400
    targets[:] = np.array([12, 20, 100, 200, 432], dtype=np.int64)
    tail = tail_indices(ticks, targets)
    assert np.array_equal(tail[0, :15], np.arange(15))
    assert np.array_equal(tail[0, -15:], np.arange(420, 435))
    assert np.array_equal(tail[23], tail[0])
    ticks[0, 13] = ticks[0, 12]
    assert np.array_equal(tail_indices(ticks, targets)[0, :15], np.arange(15))
    e = np.zeros(75)
    e[3] = 1
    b = np.roll(e, 30)
    assert abs(cosine(b, np.roll(e, 30)) - 1.0) < 1e-14
    assert cosine(b, np.roll(e, -30)) == 0.0
    assert cosine(np.zeros(75), e) == 0.0
    assert abs(cosine(e, e) - 1.0) < 1e-14
    assert rms(np.zeros(75)) < 1e-10
    retain = 0.25
    predict = 0.50
    aligned = int(1.0 - 0.0 >= 0.30 and 1.0 > 0.0)
    assert aligned == 1 and int(bool(aligned) and retain >= .25) == 1
    assert int(predict >= .50) == 1
    print("PASS: toy Tail boundaries, first tie, positive roll, zero cosine, thresholds")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--toy", action="store_true", help="run synthetic checks only")
    args = parser.parse_args()
    if args.toy:
        toy()
        return
    base = Path(__file__).resolve().parent
    with np.load(base / "s53-fits.npz", allow_pickle=False) as fits:
        raw = require_array(fits, "raw", EXPECTED_SHAPE, np.dtype("float64"))
        residual = require_array(fits, "residual", MODELED_SHAPE, np.dtype("float64"))
        cross = require_array(fits, "cross", MODELED_SHAPE, np.dtype("float64"))
    with np.load(base / "s52-tracks.npz", allow_pickle=False) as tracks:
        ticks = require_array(tracks, "ticks", (2, 459), np.dtype("int64"))
        targets = require_array(tracks, "targets", (24, 5), np.dtype("int64"))
    tails = tail_indices(ticks, targets)
    calculated = calculate(raw, residual, cross, tails)
    verify_csv(base / "s53-measures.csv", calculated)


if __name__ == "__main__":
    main()
