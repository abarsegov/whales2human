#!/usr/bin/env python3
"""Independent S55 order-field audit using direct float64 trigonometric sums.

Usage:
    python work/s55_order.py --toy
    python work/s55_order.py [--predictions work/s55-predictions.json]
                             [--bank work/s55-bank.npz]
                             [--oracle work/s55-oracle.json]
                             [--truth work/s55-truth.json]

The supplied peak/phase/n/period/call fields are inputs to this audit. Their
earlier checks are separate; this script checks the additional order fields.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Sequence

import numpy as np


TOL = 1e-9


class AuditError(ValueError):
    pass


def integer(value: Any, label: str, *, low: int | None = None) -> int:
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)):
        raise AuditError(f"{label}: expected integer, got {value!r}")
    result = int(value)
    if low is not None and result < low:
        raise AuditError(f"{label}: expected >= {low}, got {result}")
    return result


def bit(value: Any, label: str) -> int:
    result = integer(value, label)
    if result not in (0, 1):
        raise AuditError(f"{label}: expected 0 or 1, got {result}")
    return result


def finite_number(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float, np.number)):
        raise AuditError(f"{label}: expected number, got {value!r}")
    result = float(value)
    if not math.isfinite(result):
        raise AuditError(f"{label}: expected finite number, got {value!r}")
    return result


def ratios_from_peaks(record: dict[str, Any], timestamps: Sequence[int], label: str) -> np.ndarray:
    peaks = record.get("peaks")
    if not isinstance(peaks, list):
        raise AuditError(f"{label}.peaks: expected list")
    p = [integer(v, f"{label}.peaks[{j}]", low=0) for j, v in enumerate(peaks)]
    if any(v >= len(timestamps) for v in p):
        raise AuditError(f"{label}.peaks: index beyond timestamp array")
    phase = integer(record.get("phase"), f"{label}.phase", low=0)
    n = integer(record.get("n"), f"{label}.n", low=0)
    if n and phase + 2 * (n - 1) + 2 >= len(p):
        raise AuditError(f"{label}: winning triples extend beyond peaks")
    out = np.empty(n, dtype=np.float64)
    for i in range(n):
        j = phase + 2 * i
        first, mid, last = (int(timestamps[p[j + q]]) for q in range(3))
        if not first < mid < last:
            raise AuditError(f"{label}: triple {i} times are not increasing")
        out[i] = np.float64(mid - first) / np.float64(last - first)
    return out


def order_fields(ratios: np.ndarray, period: int, call: int) -> dict[str, int | float]:
    """Compute the specification directly; no FFT or external scorer."""
    n = len(ratios)
    result: dict[str, int | float] = {
        "k": 0, "power": 0.0, "rho": 0.0, "score": 0.0,
        "signcall": 0, "guardcall": 0,
    }
    if period and n >= 2:
        positive = ratios >= np.float64(0.5)
        if min(int(np.count_nonzero(positive)), int(np.count_nonzero(~positive))) >= 4:
            signs = np.where(positive, 1.0, -1.0).astype(np.float64)
            t = np.arange(n, dtype=np.float64)
            powers: list[tuple[int, float, float, float]] = []
            for k in range(1, (n - 1) // 2 + 1):
                angle = (2.0 * np.pi * float(k) / float(n)) * t
                a = float(np.sum(signs * np.cos(angle), dtype=np.float64))
                b = float(np.sum(signs * np.sin(angle), dtype=np.float64))
                power = 2.0 * (a * a + b * b) / float(n * n)
                powers.append((k, power, a, b))
            max_power = max(row[1] for row in powers)
            k, power, a, b = next(row for row in powers if max_power - row[1] <= 1e-12)
            angle = (2.0 * np.pi * float(k) / float(n)) * t
            z = a * np.cos(angle) + b * np.sin(angle)
            dr = ratios.astype(np.float64, copy=True)
            dz = z.astype(np.float64, copy=True)
            for mask in (positive, ~positive):
                dr[mask] -= float(np.mean(dr[mask], dtype=np.float64))
                dz[mask] -= float(np.mean(dz[mask], dtype=np.float64))
            nr = float(np.linalg.norm(dr))
            nz = float(np.linalg.norm(dz))
            rho = 0.0 if nr < 1e-10 or nz < 1e-10 else float(np.dot(dr, dz) / (nr * nz))
            score = rho if power >= 0.55 else 0.0
            result.update(k=k, power=power, rho=rho, score=score)
    result["signcall"] = int(bool(call) and float(result["power"]) < 0.55)
    result["guardcall"] = int(bool(call) and float(result["score"]) < 0.50)
    return result


def audit_record(record: dict[str, Any], timestamps: Sequence[int], label: str) -> list[str]:
    period = bit(record.get("period"), f"{label}.period")
    call = bit(record.get("call"), f"{label}.call")
    expected = order_fields(ratios_from_peaks(record, timestamps, label), period, call)
    errors: list[str] = []
    for name in ("k", "signcall", "guardcall"):
        try:
            observed = integer(record.get(name), f"{label}.{name}", low=0)
            if observed != expected[name]:
                errors.append(f"{label}.{name}: observed {observed}, expected {expected[name]}")
        except AuditError as exc:
            errors.append(str(exc))
    for name in ("power", "rho", "score"):
        try:
            observed = finite_number(record.get(name), f"{label}.{name}")
            if abs(observed - float(expected[name])) > TOL:
                errors.append(f"{label}.{name}: observed {observed:.12g}, expected {expected[name]:.12g}")
        except AuditError as exc:
            errors.append(str(exc))
    return errors


def json_list(path: Path, label: str, expected_length: int) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, list) or len(value) != expected_length or not all(isinstance(x, dict) for x in value):
        raise AuditError(f"{label}: expected list of {expected_length} objects")
    return value


def arm_index(value: Any) -> int:
    if value in ("H", 0) and not isinstance(value, bool):
        return 0
    if value in ("A", 1) and not isinstance(value, bool):
        return 1
    raise AuditError(f"arm: expected H/A or 0/1, got {value!r}")


def audit_bank(predictions_path: Path, bank_path: Path) -> tuple[int, list[str]]:
    records = json_list(predictions_path, str(predictions_path), 1536)
    with np.load(bank_path, allow_pickle=False) as bank:
        ticks = bank["ticks"]
        tracks = bank["tracks"]
    if ticks.shape != (768, 459) or ticks.dtype != np.int64 or tracks.shape != (768, 2, 459):
        raise AuditError("bank: expected ticks int64 (768,459), tracks (768,2,459)")
    seen: set[tuple[int, int]] = set()
    errors: list[str] = []
    for j, record in enumerate(records):
        label = f"predictions[{j}]"
        try:
            row = integer(record.get("row"), f"{label}.row", low=0)
            arm = arm_index(record.get("arm"))
            if row >= 768:
                raise AuditError(f"{label}.row: expected < 768")
            key = (row, arm)
            if key in seen:
                raise AuditError(f"{label}: duplicate row/arm {key}")
            seen.add(key)
            errors.extend(audit_record(record, ticks[row], label))
        except AuditError as exc:
            errors.append(str(exc))
    if len(seen) != 1536:
        errors.append(f"predictions: only {len(seen)} distinct row/arm pairs")
    return len(records), errors


def audit_oracle(oracle_path: Path, truth_path: Path) -> tuple[int, list[str]]:
    records = json_list(oracle_path, str(oracle_path), 192)
    truth = json_list(truth_path, str(truth_path), 768)
    truth_by_row: dict[int, list[int]] = {}
    for j, item in enumerate(truth):
        row = integer(item.get("row"), f"truth[{j}].row", low=0)
        if row >= 768 or row in truth_by_row:
            raise AuditError(f"truth[{j}]: invalid or duplicate row {row}")
        samples = item.get("samples")
        if not isinstance(samples, list):
            raise AuditError(f"truth[{j}].samples: expected list")
        truth_by_row[row] = [integer(v, f"truth[{j}].samples[{i}]") for i, v in enumerate(samples)]
    seen: set[int] = set()
    errors: list[str] = []
    for j, record in enumerate(records):
        label = f"oracle[{j}]"
        try:
            row = integer(record.get("row"), f"{label}.row", low=0)
            if row not in truth_by_row or row in seen:
                raise AuditError(f"{label}: invalid or duplicate row {row}")
            if record.get("arm") != "Exact":
                raise AuditError(f"{label}.arm: expected Exact")
            samples = truth_by_row[row]
            if record.get("peaks") != list(range(len(samples))):
                raise AuditError(f"{label}.peaks: expected all native event indices")
            seen.add(row)
            errors.extend(audit_record(record, samples, label))
        except AuditError as exc:
            errors.append(str(exc))
    if len(seen) != 192:
        errors.append(f"oracle: only {len(seen)} distinct rows")
    return len(records), errors


def toy() -> None:
    zero = order_fields(np.array([0.6, 0.4] * 8, dtype=np.float64), 0, 1)
    assert zero == {"k": 0, "power": 0.0, "rho": 0.0, "score": 0.0,
                    "signcall": 1, "guardcall": 1}
    short = order_fields(np.array([0.6] * 13 + [0.4] * 3, dtype=np.float64), 1, 1)
    assert short["k"] == 0 and short["power"] == 0 and short["signcall"] == 1
    n = 16
    t = np.arange(n, dtype=np.float64)
    r = 0.5 + 0.20 * np.cos(2.0 * np.pi * (t + 0.2) / n)
    got = order_fields(r, 1, 1)
    assert got["k"] == 1 and got["power"] >= 0.55
    assert got["rho"] > 0.95 and got["score"] == got["rho"]
    assert got["signcall"] == 0 and got["guardcall"] == 0
    # Construct an overlapping peak sequence with exact integer clock times.
    r2 = np.array([0.6, 0.62, 0.38, 0.4] * 4, dtype=np.float64)
    native = [0]
    for value in r2:
        native.extend([native[-1] + int(round(1000 * value)), native[-1] + 1000])
    record = {"peaks": list(range(len(native))), "phase": 0, "n": len(r2)}
    recovered = ratios_from_peaks(record, native, "toy")
    assert np.allclose(recovered, r2, rtol=0, atol=1e-12)
    print("toy: PASS (skip, imbalance, harmonic, within-class score, integer clock)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--toy", action="store_true", help="run manufactured checks only")
    parser.add_argument("--predictions", type=Path, default=Path("work/s55-predictions.json"))
    parser.add_argument("--bank", type=Path, default=Path("work/s55-bank.npz"))
    parser.add_argument("--oracle", type=Path, default=Path("work/s55-oracle.json"))
    parser.add_argument("--truth", type=Path, default=Path("work/s55-truth.json"))
    args = parser.parse_args()
    try:
        if args.toy:
            toy()
            return 0
        total_bank, bank_errors = audit_bank(args.predictions, args.bank)
        total_oracle, oracle_errors = audit_oracle(args.oracle, args.truth)
        errors = bank_errors + oracle_errors
        print(f"audited {total_bank} bank records and {total_oracle} oracle records")
        if errors:
            for item in errors[:30]:
                print(item, file=sys.stderr)
            if len(errors) > 30:
                print(f"... {len(errors) - 30} more discrepancies", file=sys.stderr)
            print(f"FAIL: {len(errors)} discrepancies", file=sys.stderr)
            return 1
        print("PASS: all additional order fields match direct float64 calculation")
        return 0
    except (AuditError, OSError, KeyError, ValueError, TypeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
