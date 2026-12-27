"""Independent S56 synthetic WhAM prediction verifier (Python 3.10).

Usage: python s56_detector.py [--bank s56-bank.npz] [--predictions s56-predictions.json]
       python s56_detector.py --toy

Only NumPy and Python's standard library are required. The verifier reads no
identifiers or labels beyond the specified prediction fields.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np


N_ROWS = 864
N_FRAMES = 459
WINDOW_TICKS = 800 * 88200
TOL = 1e-10
ARMS = {"H": 0, "A": 1}
FIELDS = {
    "row", "arm", "peaks", "phase", "n", "cv", "alt", "gap", "span",
    "split", "period", "call", "labels",
}
FLOAT_FIELDS = ("cv", "alt", "gap", "span")
INT_FIELDS = ("phase", "n", "split", "period", "call")


def retained_peaks(track: np.ndarray, ticks: np.ndarray) -> list[int]:
    """Threshold each frame, then greedily suppress by score and tick distance."""
    mean = np.mean(track, dtype=np.float64)
    scores = track - mean + np.float64(1)
    candidates = np.flatnonzero(scores >= np.float64(2))
    order = sorted((int(i) for i in candidates), key=lambda i: (-scores[i], i))
    kept: list[int] = []
    for i in order:
        if all(abs(int(ticks[i]) - int(ticks[j])) > WINDOW_TICKS for j in kept):
            kept.append(i)
    return sorted(kept)


def phase_triples(peaks: list[int], ticks: np.ndarray, phase: int):
    durations: list[int] = []
    ratios: list[np.float64] = []
    for h in range(phase, len(peaks) - 2, 2):
        start, middle, end = peaks[h : h + 3]
        duration = int(ticks[end]) - int(ticks[start])
        if duration <= 0:
            raise ValueError("retained peak ticks must increase")
        durations.append(duration)
        ratios.append(np.float64(int(ticks[middle]) - int(ticks[start])) /
                      np.float64(duration))
    n = len(durations)
    if n < 10:
        return n, np.float64(99), ratios
    values = np.asarray(durations, dtype=np.float64)
    cv = np.std(values, dtype=np.float64) / np.mean(values)
    return n, cv, ratios


def predict(track: np.ndarray, ticks: np.ndarray) -> dict:
    peaks = retained_peaks(track, ticks)
    halves = [phase_triples(peaks, ticks, h) for h in (0, 1)]
    phase = 0 if halves[0][1] <= halves[1][1] else 1
    n, cv, ratios = halves[phase]
    alt = halves[1 - phase][1]
    result = {
        "peaks": peaks, "phase": phase, "n": n, "cv": float(cv),
        "alt": float(alt), "gap": 0.0, "span": 0.0, "split": 0,
        "period": 0, "call": 0, "labels": [],
    }
    if n < 10:
        result["cv"] = 99.0
        result["alt"] = 99.0
        return result

    values = np.asarray(ratios, dtype=np.float64)
    # Stable sorting fixes the chronological order of equal ratios.
    ranks = np.argsort(values, kind="stable")
    ordered = values[ranks]
    gaps = np.diff(ordered)
    split = int(np.argmax(gaps)) + 1  # np.argmax chooses the first exact tie.
    gap = float(gaps[split - 1])
    span = float(ordered[-1] - ordered[0])
    labels = [0] * n
    for rank in ranks[split:]:
        labels[int(rank)] = 1
    period = int(cv <= .08 and alt - cv >= .04 and alt < 99)
    call = int(period and gap >= .12 and gap >= .45 * span and
               min(split, n - split) >= 4)
    result.update(gap=gap, span=span, split=split,
                  period=period, call=call, labels=labels)
    return result


def _is_plain_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def compare(actual: object, expected: dict, row: int, arm: str) -> list[str]:
    prefix = f"row {row} arm {arm}"
    errors: list[str] = []
    if not isinstance(actual, dict):
        return [f"{prefix}: prediction is not an object"]
    # The additional order fields have an independent checker.
    actual = {k:v for k,v in actual.items() if k not in
              ('k','power','rho','score','signcall','guardcall','fk','fp','fr','fs','flat','fcall')}
    if set(actual) != FIELDS:
        errors.append(f"{prefix}: fields differ: missing={sorted(FIELDS - set(actual))}, "
                      f"extra={sorted(set(actual) - FIELDS)}")
    if not _is_plain_int(actual.get("row")) or actual["row"] != row:
        errors.append(f"{prefix}: row mismatch")
    if actual.get("arm") != arm:
        errors.append(f"{prefix}: arm mismatch")
    for key in INT_FIELDS:
        value = actual.get(key)
        if not _is_plain_int(value) or value != expected[key]:
            errors.append(f"{prefix}: {key}: expected {expected[key]!r}, got {value!r}")
    for key in FLOAT_FIELDS:
        value = actual.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            errors.append(f"{prefix}: {key}: expected finite number, got {value!r}")
        elif abs(value - expected[key]) > TOL:
            errors.append(f"{prefix}: {key}: expected {expected[key]!r}, got {value!r}")
    for key in ("peaks", "labels"):
        value = actual.get(key)
        if (not isinstance(value, list) or
                not all(_is_plain_int(item) for item in value) or
                value != expected[key]):
            errors.append(f"{prefix}: {key}: expected {expected[key]!r}, got {value!r}")
    return errors


def verify(bank_path: Path, predictions_path: Path) -> list[str]:
    errors: list[str] = []
    with np.load(bank_path, allow_pickle=False) as bank:
        if set(bank.files) != {"tracks", "ticks"}:
            raise ValueError(f"bank arrays must be tracks and ticks; got {sorted(bank.files)}")
        tracks = bank["tracks"]
        ticks = bank["ticks"]
    if tracks.shape != (N_ROWS, 2, N_FRAMES) or tracks.dtype != np.float64:
        raise ValueError("tracks must be float64 with shape (864, 2, 459)")
    if ticks.shape != (N_ROWS, N_FRAMES) or ticks.dtype != np.int64:
        raise ValueError("ticks must be int64 with shape (864, 459)")
    if not np.isfinite(tracks).all():
        raise ValueError("tracks contain non-finite values")
    if not np.all(np.diff(ticks, axis=1) > 0):
        raise ValueError("ticks must increase within each row")
    with predictions_path.open("r", encoding="utf-8") as stream:
        predictions = json.load(stream)
    if not isinstance(predictions, list) or len(predictions) != N_ROWS * 2:
        raise ValueError("predictions must be a list of 1728 objects")

    actual_by_key: dict[tuple[int, str], object] = {}
    for index, item in enumerate(predictions):
        if not isinstance(item, dict):
            errors.append(f"prediction {index}: not an object")
            continue
        row, arm = item.get("row"), item.get("arm")
        if not _is_plain_int(row) or not 0 <= row < N_ROWS or arm not in ARMS:
            errors.append(f"prediction {index}: invalid row or arm")
            continue
        key = (row, arm)
        if key in actual_by_key:
            errors.append(f"prediction {index}: duplicate row/arm {key}")
            continue
        actual_by_key[key] = item
    for row in range(N_ROWS):
        for arm, arm_index in ARMS.items():
            key = (row, arm)
            if key not in actual_by_key:
                errors.append(f"row {row} arm {arm}: missing prediction")
                continue
            expected = predict(tracks[row, arm_index], ticks[row])
            errors.extend(compare(actual_by_key[key], expected, row, arm))
    return errors


def toy() -> None:
    # Inclusive suppression boundary, score precedence, and earliest tie.
    ticks = np.asarray([0, WINDOW_TICKS, WINDOW_TICKS + 1,
                        2 * WINDOW_TICKS + 2], dtype=np.int64)
    track = np.asarray([0.0, 0.0, 10.0, 10.0], dtype=np.float64)
    assert retained_peaks(track, ticks) == [2, 3]
    ticks = np.asarray([0, WINDOW_TICKS, WINDOW_TICKS + 1], dtype=np.int64)
    track = np.asarray([5.0, 5.0, 0.0], dtype=np.float64)
    assert retained_peaks(track, ticks) == [0]

    # A quiet record fails the minimum-count gate with prescribed sentinels.
    empty = predict(np.zeros(459, dtype=np.float64),
                    np.arange(459, dtype=np.int64) * (WINDOW_TICKS + 1))
    assert empty == {"peaks": [], "phase": 0, "n": 0, "cv": 99.0,
                     "alt": 99.0, "gap": 0.0, "span": 0.0, "split": 0,
                     "period": 0, "call": 0, "labels": []}

    # Exactly ten pairs pass the count gate; equal ratios split after rank one.
    peak_frames = list(range(21))
    event_ticks = np.arange(21, dtype=np.int64) * (WINDOW_TICKS + 1)
    n, cv, ratios = phase_triples(peak_frames, event_ticks, 0)
    assert n == 10 and cv == 0 and ratios == [np.float64(.5)] * 10
    track = np.zeros(459, dtype=np.float64)
    track[:21] = 100.0
    ticks = np.arange(459, dtype=np.int64) * (WINDOW_TICKS + 1)
    result = predict(track, ticks)
    assert result["n"] == 10 and result["split"] == 1
    assert result["gap"] == result["span"] == 0
    assert result["period"] == result["call"] == 0
    assert result["labels"] == [0] + [1] * 9

    # Numeric and exact fields reject near misses, bools, and bad labels.
    expected = {"row": 0, "arm": "H", **result}
    assert not compare(dict(expected), result, 0, "H")
    altered = dict(expected, gap=1e-9, call=True, labels=[1] * 10)
    assert len(compare(altered, result, 0, "H")) == 3
    print("toy checks passed")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    here = Path(__file__).resolve().parent
    parser.add_argument("--bank", type=Path, default=here / "s56-bank.npz")
    parser.add_argument("--predictions", type=Path,
                        default=here / "s56-predictions.json")
    parser.add_argument("--toy", action="store_true")
    args = parser.parse_args()
    try:
        if args.toy:
            toy()
            return 0
        errors = verify(args.bank, args.predictions)
    except (OSError, ValueError, KeyError, TypeError, AssertionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if errors:
        for error in errors[:50]:
            print(error, file=sys.stderr)
        if len(errors) > 50:
            print(f"... {len(errors) - 50} more mismatches", file=sys.stderr)
        print(f"FAIL: {len(errors)} mismatches", file=sys.stderr)
        return 1
    print("PASS: 1728 row/arm predictions match")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
