#!/usr/bin/env python3
"""Independently recount S56 results from sealed truth and predictions."""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("s55_count", Path(__file__).with_name("s55_count.py"))
base = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
_spec.loader.exec_module(base)

CASES = ("Binary", "PhaseBits", "Uniform", "Oscillator", "Permuted",
         "OnGrid", "Ambiguous", "Shuffle", "Noise")
POSITIVES = set(CASES[:2])
PAIRED = set(CASES[:7])
NEGATIVES = ("Uniform", "Oscillator", "OnGrid", "Shuffle", "Noise")
RULES = {"Gap": "call", "Integer": "guardcall", "Fractional": "fcall"}
VIEWS = base.VIEWS
ARMS = base.ARMS
PRED_FIELDS = base.PRED_FIELDS | {"fk", "fp", "fr", "fs", "flat", "fcall"}
SCORE_FIELDS = base.SCORE_FIELDS
DRAW_FIELDS = {"draw", "arm", "rule", "binary", "phasebits", "uniform",
               "oscillator", "ongrid", "shuffle", "noise", "strict", "paired", "safe"}

# Keep the established helper interfaces available from this module.
TOLERANCE = base.TOLERANCE
count_hits = base.count_hits
triple_edges = base.triple_edges
count_triples = base.count_triples
read_json = base.read_json
read_csv = base.read_csv
csv_integer = base.csv_integer


def _sync_base() -> None:
    base.CASES = CASES
    base.POSITIVES = POSITIVES
    base.PAIRED = PAIRED
    base.NEGATIVES = NEGATIVES
    base.RULES = RULES
    base.PRED_FIELDS = PRED_FIELDS


def validate_truth(records: list[dict]) -> dict[int, dict]:
    _sync_base()
    base.require(len(records) == 864, "truth must have 864 rows")
    rows = {}
    combinations = set()
    for record in records:
        base.same_fields(record, base.TRUTH_FIELDS, "truth")
        row = base.integer(record["row"], "truth row", 0, 863)
        draw = base.integer(record["draw"], f"truth row {row} draw", 0, 23)
        case, view = record["case"], record["view"]
        base.require(case in CASES and view in VIEWS, f"truth row {row}: unknown case or view")
        base.require(row not in rows, f"duplicate truth row {row}")
        combo = (draw, case, view)
        base.require(combo not in combinations, f"duplicate truth combination {combo}")
        combinations.add(combo)
        samples = record["samples"]
        base.require(isinstance(samples, list), f"truth row {row}: samples must be a list")
        for sample in samples:
            base.integer(sample, f"truth row {row} sample", 0)
        base.require(samples == sorted(set(samples)), f"truth row {row}: samples not strictly increasing")
        labels = record["labels"]
        base.require(isinstance(labels, list), f"truth row {row}: labels must be a list")
        if case in PAIRED:
            base.integer(record["offset"], f"truth row {row} offset", 0, 1)
            base.require(len(samples) >= record["offset"] + 29, f"truth row {row}: insufficient paired events")
        else:
            base.require(record["offset"] == -1, f"truth row {row}: offset must be -1")
        if case == "Noise":
            base.require(samples == [], f"truth row {row}: noise has events")
        if case in POSITIVES:
            base.require(len(labels) == 14, f"truth row {row}: expected 14 labels")
            for label in labels:
                base.binary(label, f"truth row {row} label")
        else:
            base.require(labels == [], f"truth row {row}: unexpected labels")
        rows[row] = record
    base.require(combinations == {(d, c, v) for d in range(24) for c in CASES for v in VIEWS},
                 "truth combinations are incomplete")
    return rows


def validate_predictions(records: list[dict], ticks: np.ndarray) -> dict[tuple[int, str], dict]:
    base.require(len(records) == 1728, "predictions must have 1728 rows")
    rows = {}
    for record in records:
        base.same_fields(record, PRED_FIELDS, "prediction")
        row = base.integer(record["row"], "prediction row", 0, 863)
        arm = record["arm"]
        base.require(arm in ARMS, f"prediction row {row}: unknown arm")
        key = (row, arm)
        base.require(key not in rows, f"duplicate prediction {key}")
        peaks = record["peaks"]
        base.require(isinstance(peaks, list), f"prediction {key}: peaks must be a list")
        for peak in peaks:
            base.integer(peak, f"prediction {key} peak", 0, ticks.shape[1] - 1)
        base.require(peaks == sorted(set(peaks)), f"prediction {key}: peaks not strictly increasing")
        base.binary(record["phase"], f"prediction {key} phase")
        n = base.integer(record["n"], f"prediction {key} n", 0)
        for field in ("period", "call", "signcall", "guardcall", "flat", "fcall"):
            base.binary(record[field], f"prediction {key} {field}")
        base.integer(record["k"], f"prediction {key} k", 0)
        base.integer(record["fk"], f"prediction {key} fk", 0)
        for field in ("power", "rho", "score", "fp", "fr", "fs"):
            base.finite_number(record[field], f"prediction {key} {field}")
        labels = record["labels"]
        base.require(isinstance(labels, list), f"prediction {key}: labels must be a list")
        base.require(len(labels) == (n if n >= 10 else 0), f"prediction {key}: incorrect label count")
        for label in labels:
            base.binary(label, f"prediction {key} label")
        if record["period"] == 1 and n > 0:
            base.require(record["phase"] + 2 * (n - 1) + 2 < len(peaks),
                         f"prediction {key}: triple index exceeds peaks")
        rows[key] = record
    base.require(set(rows) == {(r, a) for r in range(864) for a in ARMS},
                 "prediction keys are incomplete")
    return rows


def expected_score(truth, prediction, ticks, rule):
    _sync_base()
    return base.expected_score(truth, prediction, ticks, rule)


def compare_scores(records, truth, predictions, ticks):
    base.require(len(records) == 5184, "scores CSV must have 5184 rows")
    result = {}
    for record in records:
        row = csv_integer(record, "row", "score")
        arm, rule = record["arm"], record["rule"]
        key = (row, arm, rule)
        base.require((row, arm) in predictions and rule in RULES and key not in result,
                     f"score has invalid or duplicate key {key}")
        expected = expected_score(truth[row], predictions[(row, arm)], ticks, rule)
        for field, value in expected.items():
            actual = record[field] if isinstance(value, str) else csv_integer(record, field, f"score {key}")
            base.require(actual == value, f"score {key} {field}: got {actual!r}, expected {value!r}")
        result[key] = expected
    base.require(set(result) == {(row, arm, rule) for row, arm in predictions for rule in RULES},
                 "scores CSV keys incomplete")
    return result


def expected_draw(draw, arm, rule, truth, predictions, scores):
    by_case = {case: [scores[(row, arm, rule)] for row, item in truth.items()
                      if item["draw"] == draw and item["case"] == case] for case in CASES}
    base.require(all(len(group) == 4 for group in by_case.values()), f"draw {draw}: incomplete views")
    positives = {case.lower(): int(all(q["recovered"] == 1 for q in by_case[case])) for case in POSITIVES}
    negatives = {case.lower(): int(all(q["call"] == 0 for q in by_case[case])) for case in NEGATIVES}
    strict = int(all(positives.values()) and all(negatives.values()))
    paired = 1
    for view in VIEWS:
        arow = next(row for row, item in truth.items() if item["draw"] == draw and item["case"] == "Oscillator" and item["view"] == view)
        brow = next(row for row, item in truth.items() if item["draw"] == draw and item["case"] == "Permuted" and item["view"] == view)
        a, b = predictions[(arow, arm)], predictions[(brow, arm)]
        if not (a["period"] == b["period"] == 1 and a["fs"] - b["fs"] >= 0.10):
            paired = 0
    safe = int(all(q["call"] == 0 for q in by_case["Ambiguous"]))
    return {"draw": draw, "arm": arm, "rule": rule, **positives, **negatives,
            "strict": strict, "paired": paired, "safe": safe}


def compare_draws(records, truth, predictions, scores):
    base.require(len(records) == 144, "draws CSV must have 144 rows")
    result = {}
    for record in records:
        draw = csv_integer(record, "draw", "draw")
        arm, rule = record["arm"], record["rule"]
        key = (draw, arm, rule)
        base.require(draw in range(24) and arm in ARMS and rule in RULES and key not in result,
                     f"draw has invalid or duplicate key {key}")
        expected = expected_draw(draw, arm, rule, truth, predictions, scores)
        for field, value in expected.items():
            actual = record[field] if isinstance(value, str) else csv_integer(record, field, f"draw {key}")
            base.require(actual == value, f"draw {key} {field}: got {actual!r}, expected {value!r}")
        result[key] = expected
    base.require(set(result) == {(d, a, rule) for d in range(24) for a in ARMS for rule in RULES},
                 "draws CSV keys incomplete")
    return result


def expected_score_interface(*args, **kwargs):
    return expected_score(*args, **kwargs)


def toy() -> None:
    base.toy()
    print("S56 schema and helper checks passed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--toy", action="store_true")
    args = parser.parse_args()
    if args.toy:
        toy()
        return
    directory = Path(__file__).resolve().parent
    truth = validate_truth(read_json(directory / "s56-truth.json"))
    with np.load(directory / "s56-bank.npz", allow_pickle=False) as bank:
        ticks = bank["ticks"]
    base.require(ticks.shape == (864, 459) and ticks.dtype == np.int64, "bank ticks shape or dtype invalid")
    predictions = validate_predictions(read_json(directory / "s56-predictions.json"), ticks)
    scores = compare_scores(read_csv(directory / "s56-scores.csv", SCORE_FIELDS), truth, predictions, ticks)
    draws = compare_draws(read_csv(directory / "s56-draws.csv", DRAW_FIELDS), truth, predictions, scores)
    totals = {arm: {rule: {field: sum(item[field] for (draw, a, r), item in draws.items() if a == arm and r == rule)
                           for field in ("binary", "phasebits", "strict", "paired", "safe")}
                    for rule in RULES} for arm in ARMS}
    print(f"Verified {len(scores)} score rows and {len(draws)} draw rows; totals: {totals}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, AssertionError) as exc:
        print(f"verification failed: {exc}", file=sys.stderr)
        sys.exit(1)
