#!/usr/bin/env python3
"""Independently recount S55 results from the sealed truth and predictions.

Run beside s55-truth.json, s55-bank.npz, s55-predictions.json,
s55-scores.csv, and s55-draws.csv. ``--toy`` runs only manufactured checks.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np


CASES = ("Binary", "PhaseBits", "Uniform", "Oscillator", "Permuted",
         "OffGrid", "Shuffle", "Noise")
POSITIVES = set(CASES[:2])
PAIRED = set(CASES[:6])
NEGATIVES = ("Uniform", "Oscillator", "OffGrid", "Shuffle", "Noise")
RULES = {"Gap": "call", "Signs": "signcall", "Order": "guardcall"}
VIEWS = ("A", "B", "E", "F")
ARMS = ("H", "A")
TOLERANCE = 560 * 88200
TRUTH_FIELDS = {"row", "draw", "case", "view", "samples", "offset", "labels"}
PRED_FIELDS = {"row", "arm", "peaks", "phase", "n", "cv", "alt", "gap", "span", "split", "period", "call", "labels",
               "k", "power", "rho", "score", "signcall", "guardcall"}
SCORE_FIELDS = {"row", "draw", "case", "view", "arm", "rule", "events", "hits", "peaks", "period", "call", "n", "located", "correct", "recovered"}
DRAW_FIELDS = {"draw", "arm", "rule", "binary", "phasebits", "uniform", "oscillator", "offgrid", "shuffle", "noise", "strict", "paired"}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def integer(value: object, name: str, low: int | None = None, high: int | None = None) -> int:
    require(type(value) is int, f"{name}: expected integer")
    if low is not None:
        require(value >= low, f"{name}: below {low}")
    if high is not None:
        require(value <= high, f"{name}: above {high}")
    return value


def binary(value: object, name: str) -> int:
    return integer(value, name, 0, 1)


def finite_number(value: object, name: str) -> float:
    require(type(value) in (int, float) and math.isfinite(value),
            f"{name}: expected finite number")
    return float(value)


def same_fields(record: dict, fields: set[str], name: str) -> None:
    require(isinstance(record, dict), f"{name}: expected object")
    require(set(record) == fields, f"{name}: unexpected or missing fields: {sorted(set(record) ^ fields)}")


def max_cardinality(edges: list[list[int]], right_count: int) -> int:
    """Bipartite maximum matching, with distinct candidates on both sides."""
    owners = [-1] * right_count

    def augment(left: int, visited: set[int]) -> bool:
        for right in edges[left]:
            if right in visited:
                continue
            visited.add(right)
            if owners[right] == -1 or augment(owners[right], visited):
                owners[right] = left
                return True
        return False

    return sum(augment(left, set()) for left in range(len(edges)))


def count_hits(predicted: list[int], actual: list[int], tolerance: int = TOLERANCE) -> int:
    edges = [
        [j for j, target in enumerate(actual) if abs(center - target) <= tolerance]
        for center in predicted
    ]
    return max_cardinality(edges, len(actual))


def triple_edges(predicted: list[tuple[int, int, int]], actual: list[tuple[int, int, int]],
                 tolerance: int = TOLERANCE) -> list[list[int]]:
    return [
        [j for j, target in enumerate(actual)
         if all(abs(a - b) <= tolerance for a, b in zip(triple, target))]
        for triple in predicted
    ]


def count_triples(edges: list[list[int]], actual_count: int,
                  predicted_labels: list[int] | None = None,
                  actual_labels: list[int] | None = None) -> tuple[int, int]:
    located = max_cardinality(edges, actual_count)
    if predicted_labels is None or actual_labels is None:
        return located, 0
    require(len(predicted_labels) == len(edges), "predicted label count does not match triples")
    require(len(actual_labels) == actual_count, "actual label count does not match triples")
    # Find the largest matching, then the largest number of equal labels among
    # matchings of that size. Masks represent used truth triples.
    states = {0: 0}
    for i, candidates in enumerate(edges):
        updated = states.copy()
        for mask, correct in states.items():
            for j in candidates:
                bit = 1 << j
                if mask & bit:
                    continue
                next_mask = mask | bit
                next_correct = correct + (predicted_labels[i] == actual_labels[j])
                if next_correct > updated.get(next_mask, -1):
                    updated[next_mask] = next_correct
        states = updated
    best_size = max(mask.bit_count() for mask in states)
    require(best_size == located, "internal triple matching discrepancy")
    best_correct = max(correct for mask, correct in states.items() if mask.bit_count() == located)
    return located, best_correct


def read_json(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as stream:
        result = json.load(stream)
    require(isinstance(result, list), f"{path.name}: expected list")
    return result


def read_csv(path: Path, fields: set[str]) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames is not None and set(reader.fieldnames) == fields
                and len(reader.fieldnames) == len(fields), f"{path.name}: unexpected CSV header")
        return list(reader)


def csv_integer(record: dict[str, str], field: str, context: str) -> int:
    raw = record[field]
    require(raw is not None and raw.strip().lstrip("-").isdigit(), f"{context}: {field} is not an integer")
    return int(raw)


def validate_truth(records: list[dict]) -> dict[int, dict]:
    require(len(records) == 768, "truth must have 768 rows")
    rows = {}
    combinations = set()
    for record in records:
        same_fields(record, TRUTH_FIELDS, "truth")
        row = integer(record["row"], "truth row", 0, 767)
        draw = integer(record["draw"], f"truth row {row} draw", 0, 23)
        case, view = record["case"], record["view"]
        require(case in CASES and view in VIEWS, f"truth row {row}: unknown case or view")
        require(row not in rows, f"duplicate truth row {row}")
        combo = (draw, case, view)
        require(combo not in combinations, f"duplicate truth combination {combo}")
        combinations.add(combo)
        samples = record["samples"]
        require(isinstance(samples, list), f"truth row {row}: samples must be a list")
        for sample in samples:
            integer(sample, f"truth row {row} sample", 0)
        require(samples == sorted(set(samples)), f"truth row {row}: samples not strictly increasing")
        labels = record["labels"]
        require(isinstance(labels, list), f"truth row {row}: labels must be a list")
        if case in PAIRED:
            integer(record["offset"], f"truth row {row} offset", 0, 1)
            require(len(samples) >= record["offset"] + 29, f"truth row {row}: insufficient paired events")
        else:
            require(record["offset"] == -1, f"truth row {row}: offset must be -1")
        if case == "Noise":
            require(samples == [], f"truth row {row}: noise has events")
        if case in POSITIVES:
            require(len(labels) == 14, f"truth row {row}: expected 14 labels")
            for label in labels:
                binary(label, f"truth row {row} label")
        else:
            require(labels == [], f"truth row {row}: unexpected labels")
        rows[row] = record
    require(combinations == {(d, c, v) for d in range(24) for c in CASES for v in VIEWS},
            "truth combinations are incomplete")
    return rows


def validate_predictions(records: list[dict], ticks: np.ndarray) -> dict[tuple[int, str], dict]:
    require(len(records) == 1536, "predictions must have 1536 rows")
    rows = {}
    for record in records:
        same_fields(record, PRED_FIELDS, "prediction")
        row = integer(record["row"], "prediction row", 0, 767)
        arm = record["arm"]
        require(arm in ARMS, f"prediction row {row}: unknown arm")
        key = (row, arm)
        require(key not in rows, f"duplicate prediction {key}")
        peaks = record["peaks"]
        require(isinstance(peaks, list), f"prediction {key}: peaks must be a list")
        for peak in peaks:
            integer(peak, f"prediction {key} peak", 0, ticks.shape[1] - 1)
        require(peaks == sorted(set(peaks)), f"prediction {key}: peaks not strictly increasing")
        phase = binary(record["phase"], f"prediction {key} phase")
        n = integer(record["n"], f"prediction {key} n", 0)
        binary(record["period"], f"prediction {key} period")
        binary(record["call"], f"prediction {key} call")
        binary(record["signcall"], f"prediction {key} signcall")
        binary(record["guardcall"], f"prediction {key} guardcall")
        integer(record["k"], f"prediction {key} k", 0)
        for field in ("power", "rho", "score"):
            finite_number(record[field], f"prediction {key} {field}")
        labels = record["labels"]
        require(isinstance(labels, list), f"prediction {key}: labels must be a list")
        require(len(labels) == (n if n >= 10 else 0), f"prediction {key}: incorrect label count")
        for label in labels:
            binary(label, f"prediction {key} label")
        if record["period"] == 1 and n > 0:
            require(phase + 2 * (n - 1) + 2 < len(peaks),
                    f"prediction {key}: triple index exceeds peaks")
        rows[key] = record
    require(set(rows) == {(r, a) for r in range(768) for a in ARMS},
            "prediction keys are incomplete")
    return rows


def expected_score(truth: dict, prediction: dict, ticks: np.ndarray, rule: str) -> dict:
    row = truth["row"]
    peaks = prediction["peaks"]
    peak_ticks = [int(ticks[row, index]) for index in peaks]
    actual_ticks = [sample * 88200 for sample in truth["samples"]]
    hits = count_hits(peak_ticks, actual_ticks)
    located = correct = recovered = 0
    call = prediction[RULES[rule]]
    if truth["case"] in PAIRED and prediction["period"] == 1:
        phase, n, offset = prediction["phase"], prediction["n"], truth["offset"]
        predicted_triples = [tuple(peak_ticks[phase + 2 * j + k] for k in range(3))
                             for j in range(n)]
        actual_triples = [tuple(actual_ticks[offset + 2 * i + k] for k in range(3))
                          for i in range(14)]
        edges = triple_edges(predicted_triples, actual_triples)
        if truth["case"] in POSITIVES and call == 1:
            # A declared call with fewer than ten triples carries no labels.
            # It cannot count as a correct positive recovery.
            if n >= 10:
                located, correct = count_triples(edges, 14, prediction["labels"], truth["labels"])
            else:
                located = max_cardinality(edges, 14)
            recovered = int(40 * correct >= 17 * (14 + n))
        else:
            located = max_cardinality(edges, 14)
    return {"row": row, "draw": truth["draw"], "case": truth["case"],
            "view": truth["view"], "arm": prediction["arm"], "rule": rule,
            "events": len(actual_ticks), "hits": hits, "peaks": len(peaks),
            "period": prediction["period"], "call": call,
            "n": prediction["n"], "located": located, "correct": correct,
            "recovered": recovered}


def compare_scores(records: list[dict[str, str]], truth: dict[int, dict],
                   predictions: dict[tuple[int, str], dict], ticks: np.ndarray) -> dict[tuple[int, str, str], dict]:
    require(len(records) == 4608, "scores CSV must have 4608 rows")
    result = {}
    for record in records:
        row = csv_integer(record, "row", "score")
        arm = record["arm"]
        rule = record["rule"]
        key = (row, arm, rule)
        require((row, arm) in predictions and rule in RULES and key not in result,
                f"score has invalid or duplicate key {key}")
        expected = expected_score(truth[row], predictions[(row, arm)], ticks, rule)
        for field, value in expected.items():
            actual = record[field] if isinstance(value, str) else csv_integer(record, field, f"score {key}")
            require(actual == value, f"score {key} {field}: got {actual!r}, expected {value!r}")
        result[key] = expected
    require(set(result) == {(row, arm, rule) for row, arm in predictions for rule in RULES},
            "scores CSV keys incomplete")
    return result


def expected_draw(draw: int, arm: str, rule: str, truth: dict[int, dict],
                  predictions: dict[tuple[int, str], dict],
                  scores: dict[tuple[int, str, str], dict]) -> dict:
    by_case = {case: [scores[(row, arm, rule)] for row, item in truth.items()
                      if item["draw"] == draw and item["case"] == case]
               for case in CASES}
    require(all(len(group) == 4 for group in by_case.values()), f"draw {draw}: incomplete views")
    positives = {case.lower(): int(all(score["recovered"] == 1 for score in by_case[case]))
                 for case in POSITIVES}
    negatives = {case.lower(): int(all(score["call"] == 0 for score in by_case[case]))
                 for case in NEGATIVES}
    strict = int(all(positives.values()) and all(negatives.values()))
    paired = 1
    for view in VIEWS:
        oscillator_row = next(row for row, item in truth.items()
                              if item["draw"] == draw and item["case"] == "Oscillator"
                              and item["view"] == view)
        permuted_row = next(row for row, item in truth.items()
                            if item["draw"] == draw and item["case"] == "Permuted"
                            and item["view"] == view)
        oscillator = predictions[(oscillator_row, arm)]
        permuted = predictions[(permuted_row, arm)]
        if not (oscillator["period"] == permuted["period"] == 1
                and oscillator["score"] - permuted["score"] >= 0.10):
            paired = 0
    return {"draw": draw, "arm": arm, "rule": rule, **positives, **negatives,
            "strict": strict, "paired": paired}


def compare_draws(records: list[dict[str, str]], truth: dict[int, dict],
                  predictions: dict[tuple[int, str], dict],
                  scores: dict[tuple[int, str, str], dict]) -> dict[tuple[int, str, str], dict]:
    require(len(records) == 144, "draws CSV must have 144 rows")
    result = {}
    for record in records:
        draw = csv_integer(record, "draw", "draw")
        arm = record["arm"]
        rule = record["rule"]
        key = (draw, arm, rule)
        require(draw in range(24) and arm in ARMS and rule in RULES and key not in result,
                f"draw has invalid or duplicate key {key}")
        expected = expected_draw(draw, arm, rule, truth, predictions, scores)
        for field, value in expected.items():
            actual = record[field] if isinstance(value, str) else csv_integer(record, field, f"draw {key}")
            require(actual == value, f"draw {key} {field}: got {actual!r}, expected {value!r}")
        result[key] = expected
    require(set(result) == {(d, a, rule) for d in range(24) for a in ARMS for rule in RULES},
            "draws CSV keys incomplete")
    return result


def toy() -> None:
    t = TOLERANCE
    assert count_hits([0, t, 10 * t], [0, 10 * t]) == 2
    assert count_hits([t, t + 1], [0]) == 1
    assert count_hits([], []) == 0
    actual = [(0, 4 * t, 8 * t), (20 * t, 24 * t, 28 * t)]
    predicted = [(t, 4 * t, 8 * t), (20 * t, 24 * t, 28 * t),
                 (0, 4 * t, 8 * t)]
    edges = triple_edges(predicted, actual)
    assert count_triples(edges, 2) == (2, 0)
    assert count_triples(edges, 2, [0, 1, 1], [1, 1]) == (2, 2)
    assert triple_edges([(t + 1, 4 * t, 8 * t)], actual) == [[]]
    assert int(40 * 12 >= 17 * (14 + 14)) == 1
    assert int(40 * 11 >= 17 * (14 + 14)) == 0
    print("toy matching checks passed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--toy", action="store_true", help="run manufactured matching checks only")
    args = parser.parse_args()
    if args.toy:
        toy()
        return
    directory = Path(__file__).resolve().parent
    truth = validate_truth(read_json(directory / "s55-truth.json"))
    with np.load(directory / "s55-bank.npz", allow_pickle=False) as bank:
        require("ticks" in bank.files, "bank lacks ticks")
        ticks = bank["ticks"]
    require(ticks.shape == (768, 459) and ticks.dtype == np.int64,
            "bank ticks must be int64 with shape (768, 459)")
    predictions = validate_predictions(read_json(directory / "s55-predictions.json"), ticks)
    scores = compare_scores(read_csv(directory / "s55-scores.csv", SCORE_FIELDS),
                            truth, predictions, ticks)
    draws = compare_draws(read_csv(directory / "s55-draws.csv", DRAW_FIELDS),
                          truth, predictions, scores)
    totals = {arm: {rule: {field: sum(item[field] for (draw, a, r), item in draws.items()
                                     if a == arm and r == rule)
                           for field in ("binary", "phasebits", "strict", "paired")}
                    for rule in RULES}
              for arm in ARMS}
    print(f"Verified {len(scores)} score rows and {len(draws)} draw rows; totals: {totals}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, AssertionError) as exc:
        print(f"verification failed: {exc}", file=sys.stderr)
        sys.exit(1)
