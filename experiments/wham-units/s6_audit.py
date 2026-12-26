"""Closed, post-hoc audit for the S6 CSV and JSON outputs.

This verifier deliberately uses only the exported files.  It recomputes the
decision rule from the CSV's 12-significant-digit fields and fails closed when
rounding could change a threshold decision.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections import Counter
from decimal import Decimal, InvalidOperation, localcontext
from pathlib import Path


METHODS = ("H_time", "D_time", "H_decode", "D_decode", "direct")
FAMILIES = ("five", "eight", "hold", "jitter", "diffusion", "iid", "noise")
EXPECTED_ROWS = 16 * len(METHODS) * len(FAMILIES)
PRODUCTS = tuple(f"product{k}" for k in range(3, 13))
TARGET = {"five": "5", "eight": "8", "hold": "hold", "jitter": "hold",
          "diffusion": "diffusion", "iid": "none", "noise": "none"}
DYNAMIC_TARGET = {"five": "jump", "eight": "jump", "hold": "jump",
                  "jitter": "jump", "diffusion": "diffusion", "iid": "none",
                  "noise": "none"}


class AuditError(Exception):
    pass


def fail(message):
    raise AuditError(message)


def dec(value, label):
    if value is None or value == "":
        return None
    try:
        out = Decimal(value)
    except (InvalidOperation, ValueError):
        fail(f"invalid {label}")
    if not out.is_finite():
        fail(f"nonfinite {label}")
    return out


def interval(value):
    """Conservative interval for a value emitted with format(x, '.12g')."""
    if value == 0:
        quantum = Decimal("1e-12")
    else:
        quantum = Decimal(1).scaleb(value.copy_abs().adjusted() - 11)
    half = quantum / 2
    return value - half, value + half


def relation(value, cutoff, greater):
    """Return true/false, or fail if rounded uncertainty crosses cutoff."""
    lo, hi = interval(value)
    if greater:
        if lo > cutoff:
            return True
        if hi <= cutoff:
            return False
    else:
        if hi <= cutoff:
            return True
        if lo > cutoff:
            return False
    fail(f"indeterminate rounded cutoff {value} vs {cutoff}")


def classify(row):
    c = dec(row.get("c"), "c")
    d = dec(row.get("d"), "d")
    values = [dec(row.get(name), name) for name in PRODUCTS]
    if c is None or d is None:
        if c is not None or d is not None:
            fail("partial c,d")
        if any(v is not None for v in values):
            fail("products present for abstention")
        return "abstain", "abstain"
    if any(v is None for v in values):
        fail("missing product")
    if not relation(c, Decimal("0.35"), greater=True):
        return "none", "none"
    with localcontext() as ctx:
        ctx.prec = 50
        c_lo, c_hi = interval(c)
        threshold_lo = (c_lo + c_lo ** 4) / 2
        threshold_hi = (c_hi + c_hi ** 4) / 2
    d_lo, d_hi = interval(d)
    if d_hi <= threshold_lo:
        dynamic = "diffusion"
    elif d_lo > threshold_hi:
        dynamic = "jump"
    else:
        fail("indeterminate rounded diffusion cutoff")
    if dynamic != "jump":
        return dynamic, dynamic
    for index, product in enumerate(values, 3):
        if relation(product, Decimal("0.16"), greater=True):
            return dynamic, str(index)
    return dynamic, "hold"


def load_table(path):
    with path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    required = {"draw", "family", "method", "c", "d", "dynamics", "call", "ari", "f1", *PRODUCTS}
    if not rows or not required.issubset(rows[0]):
        fail("CSV header incomplete")
    if len(rows) != EXPECTED_ROWS:
        fail(f"CSV row count {len(rows)} != {EXPECTED_ROWS}")
    keys = []
    for row in rows:
        try:
            draw = int(row["draw"])
        except ValueError:
            fail("invalid draw")
        if draw not in range(8, 24) or row["family"] not in FAMILIES or row["method"] not in METHODS:
            fail("invalid row key")
        keys.append((draw, row["family"], row["method"]))
        dec(row.get("ari"), "ari")
        dec(row.get("f1"), "f1")
    if len(set(keys)) != EXPECTED_ROWS:
        fail("duplicate or missing CSV row key")
    return rows


def median(values):
    values = sorted(values)
    if not values:
        return None
    middle = len(values) // 2
    if len(values) % 2:
        return values[middle]
    return (values[middle - 1] + values[middle]) / 2


def close(a, b):
    if a is None or b is None:
        return a is None and b is None
    return math.isclose(float(a), float(b), rel_tol=2e-11, abs_tol=2e-12)


def audit(table_path, ledger_path):
    rows = load_table(table_path)
    try:
        ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"cannot read ledger: {exc}")
    ledger_rows = ledger.get("rows")
    summary = ledger.get("summary")
    if not isinstance(ledger_rows, list) or not isinstance(summary, dict):
        fail("ledger missing rows or summary")
    if len(ledger_rows) != EXPECTED_ROWS:
        fail("ledger row count mismatch")
    ledger_by_key = {}
    for item in ledger_rows:
        key = (item.get("i"), item.get("family"), item.get("method"))
        if key in ledger_by_key:
            fail("duplicate ledger row key")
        ledger_by_key[key] = item
    if set(ledger_by_key) != {(int(r["draw"]), r["family"], r["method"]) for r in rows}:
        fail("CSV/ledger key mismatch")

    derived = {}
    for row in rows:
        key = (int(row["draw"]), row["family"], row["method"])
        dynamic, call = classify(row)
        if (row["dynamics"], row["call"]) != (dynamic, call):
            fail(f"classification mismatch at {key}")
        item = ledger_by_key[key]
        if (item.get("dynamic"), item.get("call")) != (dynamic, call):
            fail(f"ledger classification mismatch at {key}")
        if not all(close(dec(row.get(k), k), item.get(k)) for k in ("c","d")):
            fail(f"angular moments mismatch at {key}")
        coeff = [dec(row.get(k), k) for k in PRODUCTS]
        actual = item.get("products")
        if not isinstance(actual, list) or (call == "abstain" and actual) or (
                call != "abstain" and (len(actual) != 10 or
                not all(close(left, right) for left, right in zip(coeff, actual)))):
            fail(f"harmonic mismatch at {key}")
        for field in ("ari", "f1"):
            table_value = dec(row.get(field), field)
            ledger_value = item.get(field)
            if ledger_value is not None and not math.isfinite(float(ledger_value)):
                fail(f"nonfinite ledger {field}")
            exact = row["family"] in ("five", "eight")
            if exact != (table_value is not None):
                fail(f"unexpected missing or present {field} at {key}")
            if exact and call != TARGET[row["family"]] and table_value != 0:
                fail(f"nonzero metric on missed grid at {key}")
            if not close(table_value, ledger_value):
                fail(f"ledger {field} mismatch at {key}")
        derived[key] = (dynamic, call)

    expected_summary = {}
    for method in METHODS:
        families = {}
        for family in FAMILIES:
            group = [r for r in rows if r["method"] == method and r["family"] == family]
            calls = dict(Counter(r["call"] for r in group))
            dynamics = sum(r["dynamics"] == DYNAMIC_TARGET[family] for r in group)
            correct = sum(r["call"] == TARGET[family] for r in group)
            aris = [float(r["ari"]) for r in group if r["ari"] != ""]
            f1s = [float(r["f1"]) for r in group if r["f1"] != ""]
            families[family] = {"calls": calls, "dynamics": dynamics, "correct": correct,
                                "ari": median(aris), "f1": median(f1s)}
        dynamics_gate = all(v["dynamics"] >= 13 for v in families.values())
        count_gate = all(v["correct"] >= 13 for n, v in families.items() if n != "jitter")
        recovery = all((v["ari"] is not None and v["f1"] is not None and
                        v["ari"] >= .5 and v["f1"] >= .6) for n, v in families.items() if n in ("five", "eight"))
        expected_summary[method] = {"families": families, "dynamics": dynamics_gate,
                                   "recurrence": count_gate and recovery,
                                   "exact": count_gate and recovery and families["jitter"]["correct"] >= 13}
    if set(summary) != set(METHODS):
        fail("summary methods mismatch")
    for method in METHODS:
        actual = summary[method]
        expected = expected_summary[method]
        for gate in ("dynamics", "recurrence", "exact"):
            if actual.get(gate) != expected[gate]:
                fail(f"{gate} gate mismatch for {method}")
        for family in FAMILIES:
            got, want = actual.get("families", {}).get(family, {}), expected["families"][family]
            if got.get("calls") != want["calls"] or got.get("dynamics") != want["dynamics"] or got.get("correct") != want["correct"]:
                fail(f"confusion/count mismatch for {method}/{family}")
            if not close(got.get("ari"), want["ari"]) or not close(got.get("f1"), want["f1"]):
                fail(f"median metric mismatch for {method}/{family}")
    return len(rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Audit post-hoc S6 CSV/ledger outputs")
    parser.add_argument("--table", type=Path, default=Path(__file__).with_name("s6-table.csv"))
    parser.add_argument("--ledger", type=Path, default=Path(__file__).with_name("s6-ledger.json"))
    args = parser.parse_args(argv)
    try:
        count = audit(args.table, args.ledger)
    except AuditError as exc:
        print(f"AUDIT FAIL: {exc}", file=sys.stderr)
        return 1
    print(f"AUDIT PASS: {count} rows, classifications, confusion counts, gates, and medians verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
