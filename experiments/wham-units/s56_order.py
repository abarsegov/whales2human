#!/usr/bin/env python3
"""Independent S56 order-field audit using direct float64 trigonometric sums.

Usage:
    python work/s56_order.py --toy
    python work/s56_order.py [--predictions work/s56-predictions.json]
                             [--bank work/s56-bank.npz]
                             [--oracle work/s56-oracle.json]
                             [--truth work/s56-truth.json]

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


TOL = 1e-8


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


def centered_correlation(ratios: Sequence[float], z: Sequence[float]) -> tuple[float, bool]:
    groups = [[i for i, r in enumerate(ratios) if (r >= 0.5) == positive]
              for positive in (True, False)]
    dr, dz = [0.0] * len(ratios), [0.0] * len(ratios)
    for group in groups:
        mr = math.fsum(float(ratios[i]) for i in group) / len(group)
        mz = math.fsum(z[i] for i in group) / len(group)
        for i in group:
            dr[i], dz[i] = float(ratios[i]) - mr, z[i] - mz
    nr = math.sqrt(math.fsum(x*x for x in dr))
    nz = math.sqrt(math.fsum(x*x for x in dz))
    flat = nr < 1e-10 or nz < 1e-10
    return (0.0 if flat else math.fsum(x*y for x, y in zip(dr, dz))/(nr*nz)), flat


def eligible(ratios: Sequence[float], period: int) -> bool:
    positives = sum(float(r) >= 0.5 for r in ratios)
    return bool(period and min(positives, len(ratios)-positives) >= 4)


def order_fields(ratios: Sequence[float], period: int, call: int) -> dict[str, int | float]:
    """Independent scalar calculation of unchanged S55 integer-bin fields."""
    n = len(ratios)
    result = dict(k=0, power=0.0, rho=0.0, score=0.0)
    if eligible(ratios, period):
        signs = [1.0 if r >= 0.5 else -1.0 for r in ratios]
        candidates = []
        for k in range(1, (n-1)//2+1):
            angles = [2.0*math.pi*k*i/n for i in range(n)]
            a = math.fsum(s*math.cos(t) for s, t in zip(signs, angles))
            b = math.fsum(s*math.sin(t) for s, t in zip(signs, angles))
            candidates.append((k, 2.0*(a*a+b*b)/(n*n), a, b))
        maximum = max(row[1] for row in candidates)
        k, power, a, b = next(row for row in candidates if maximum-row[1] <= 1e-12)
        z = [a*math.cos(2.0*math.pi*k*i/n)+b*math.sin(2.0*math.pi*k*i/n)
             for i in range(n)]
        rho, _ = centered_correlation(ratios, z)
        result.update(k=k, power=power, rho=rho, score=rho if power >= 0.55 else 0.0)
    result['signcall'] = int(bool(call) and result['power'] < 0.55)
    result['guardcall'] = int(bool(call) and result['score'] < 0.50)
    result.update(fractional_fields(ratios, period, call))
    return result


def fractional_fields(ratios: Sequence[float], period: int, call: int) -> dict[str, int | float]:
    """Scalar two-column least squares, no intercept; k/16 cycles per record."""
    result = dict(fk=0, fp=0.0, fr=0.0, fs=0.0, flat=0, fcall=int(call))
    if not eligible(ratios, period):
        return result
    n = len(ratios)
    signs = [1.0 if r >= 0.5 else -1.0 for r in ratios]
    candidates = []
    for k in range(16, 8*n):
        angles = [2.0*math.pi*k*i/(16*n) for i in range(n)]
        c, s = [math.cos(t) for t in angles], [math.sin(t) for t in angles]
        cc = math.fsum(x*x for x in c)
        ss = math.fsum(x*x for x in s)
        cs = math.fsum(x*y for x, y in zip(c, s))
        yc = math.fsum(x*y for x, y in zip(signs, c))
        ys = math.fsum(x*y for x, y in zip(signs, s))
        determinant = cc*ss-cs*cs
        if determinant <= 0.0:
            raise AuditError('fractional projection: singular two-column Gram matrix')
        a, b = (yc*ss-ys*cs)/determinant, (ys*cc-yc*cs)/determinant
        z = [a*x+b*y for x, y in zip(c, s)]
        power = math.fsum(x*x for x in z)/n
        candidates.append((k, power, z))
    maximum = max(row[1] for row in candidates)
    k, power, z = next(row for row in candidates if maximum-row[1] <= 1e-12)
    rho, degenerate = centered_correlation(ratios, z)
    flat = int(power >= 0.55 and degenerate)
    score = rho if power >= 0.55 else 0.0
    result.update(fk=k, fp=power, fr=rho, fs=score, flat=flat,
                  fcall=int(bool(call) and not flat and score < 0.50))
    return result


def audit_record(record: dict[str, Any], timestamps: Sequence[int], label: str) -> list[str]:
    period = bit(record.get("period"), f"{label}.period")
    call = bit(record.get("call"), f"{label}.call")
    ratios = ratios_from_peaks(record, timestamps, label)
    expected = order_fields(ratios, period, call)
    errors: list[str] = []
    for name in ("k", "signcall", "guardcall", "fk", "flat", "fcall"):
        try:
            observed = integer(record.get(name), f"{label}.{name}", low=0)
            if observed != expected[name]:
                errors.append(f"{label}.{name}: observed {observed}, expected {expected[name]}")
        except AuditError as exc:
            errors.append(str(exc))
    for name in ("power", "rho", "score", "fp", "fr", "fs"):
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
    records = json_list(predictions_path, str(predictions_path), 1728)
    with np.load(bank_path, allow_pickle=False) as bank:
        ticks = bank["ticks"]
        tracks = bank["tracks"]
    if ticks.shape != (864, 459) or ticks.dtype != np.int64 or tracks.shape != (864, 2, 459):
        raise AuditError("bank: expected ticks int64 (864,459), tracks (864,2,459)")
    seen: set[tuple[int, int]] = set()
    errors: list[str] = []
    for j, record in enumerate(records):
        label = f"predictions[{j}]"
        try:
            row = integer(record.get("row"), f"{label}.row", low=0)
            arm = arm_index(record.get("arm"))
            if row >= 864:
                raise AuditError(f"{label}.row: expected < 864")
            key = (row, arm)
            if key in seen:
                raise AuditError(f"{label}: duplicate row/arm {key}")
            seen.add(key)
            errors.extend(audit_record(record, ticks[row], label))
        except AuditError as exc:
            errors.append(str(exc))
    if len(seen) != 1728:
        errors.append(f"predictions: only {len(seen)} distinct row/arm pairs")
    return len(records), errors


def audit_oracle(oracle_path: Path, truth_path: Path) -> tuple[int, list[str]]:
    records = json_list(oracle_path, str(oracle_path), 216)
    truth = json_list(truth_path, str(truth_path), 864)
    truth_by_row: dict[int, list[int]] = {}
    for j, item in enumerate(truth):
        row = integer(item.get("row"), f"truth[{j}].row", low=0)
        if row >= 864 or row in truth_by_row:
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
    if len(seen) != 216:
        errors.append(f"oracle: only {len(seen)} distinct rows")
    return len(records), errors


def toy() -> None:
    zero = order_fields(np.array([0.6, 0.4] * 8, dtype=np.float64), 0, 1)
    assert zero == {"k": 0, "power": 0.0, "rho": 0.0, "score": 0.0,
                    "signcall": 1, "guardcall": 1, "fk": 0, "fp": 0.0,
                    "fr": 0.0, "fs": 0.0, "flat": 0, "fcall": 1}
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
    skipped = fractional_fields(r2, 0, 1)
    assert skipped == dict(fk=0, fp=0.0, fr=0.0, fs=0.0, flat=0, fcall=1)
    assert fractional_fields([0.6]*13+[0.4]*3, 1, 1) == skipped
    # Exact two-sign plateau must be vetoed for a strong fitted periodic sign pattern.
    plateau = [0.65 if math.cos(2*math.pi*3*i/32+0.1) >= 0 else 0.35 for i in range(32)]
    flat = fractional_fields(plateau, 1, 1)
    assert flat['fp'] >= 0.55 and flat['flat'] == 1 and flat['fr'] == 0 and flat['fcall'] == 0
    shaped = [0.5+0.11*(1 if math.cos(2*math.pi*3.25*i/32+0.1) >= 0 else -1)
              +0.06*math.cos(2*math.pi*3.25*i/32+0.1) for i in range(32)]
    fitted = fractional_fields(shaped, 1, 1)
    assert fitted['fk'] % 16 != 0 and fitted['fp'] >= 0.55
    assert fitted['fr'] > 0.5 and fitted['flat'] == 0 and fitted['fcall'] == 0
    assert fractional_fields(shaped, 1, 0)['fcall'] == 0
    hourglass = [0.5+0.12*([1, -1, -1, 1][i % 4])+0.001*(i-6.5) for i in range(14)]
    hg = order_fields(np.asarray(hourglass), 1, 1)
    assert hg['fk'] == 56 and abs(hg['fp']-1.0) < 1e-12
    assert hg['flat'] == 1 and hg['fr'] == 0.0 and hg['fcall'] == 0
    # Verify JSON-field comparison catches a modified new field.
    record.update(period=1, call=1, **order_fields(recovered, 1, 1))
    assert audit_record(record, native, 'toy') == []
    record['fk'] += 1
    assert len(audit_record(record, native, 'toy')) == 1
    print("toy: PASS (legacy fields, fractional fit, flat veto, eligibility, integer clock, audit mismatch)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--toy", action="store_true", help="run manufactured checks only")
    parser.add_argument("--predictions", type=Path, default=Path(__file__).resolve().parent / Path("s56-predictions.json"))
    parser.add_argument("--bank", type=Path, default=Path(__file__).resolve().parent / Path("s56-bank.npz"))
    parser.add_argument("--oracle", type=Path, default=Path(__file__).resolve().parent / Path("s56-oracle.json"))
    parser.add_argument("--truth", type=Path, default=Path(__file__).resolve().parent / Path("s56-truth.json"))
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
