"""Independent S61 decision and score recount; --toy uses fabricated inputs only."""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np

CASES = ("X", "Y", "Rank", "Arc", "Sat", "Flat", "Noise")
VIEWS = ("A", "B", "E", "F")
ARMS = ("H", "D", "B", "T")
RECORD_FIELDS = ("row", "draw", "case", "view", "arm", "complete", "correct", "call", "ok")
SCENE_FIELDS = ("draw", "arm", "x", "y", "rank", "arc", "sat", "flat", "noise", "strict", "recovery", "quiet")
TOLERANCE = 560 * 88200


def require(condition, message):
    if not condition:
        raise ValueError(message)


def is_int(value):
    return type(value) is int


def decision(axis):
    """Return call and labels in original peak order, with first-gap tie break."""
    values = np.asarray(axis, dtype=np.float64)
    require(values.ndim == 1 and np.isfinite(values).all(), "axis must be finite and univariate")
    n = len(values)
    if n < 10:
        return 0, []
    order = np.argsort(values, kind="stable")
    sorted_values = values[order]
    extent = float(sorted_values[-1] - sorted_values[0])
    require(math.isfinite(extent), "axis range overflow")
    if extent <= 1e-10:
        return 0, []
    gaps = np.diff(sorted_values)
    split = int(np.argmax(gaps)) + 1
    labels = np.ones(n, dtype=np.int64)
    labels[order[:split]] = -1
    # Rescale before centering to keep SS calculations well conditioned.
    scaled = (sorted_values - sorted_values[0]) / extent
    mean = float(np.mean(scaled))
    total = float(np.sum((scaled - mean) ** 2))
    between = split * (float(np.mean(scaled[:split])) - mean) ** 2
    between += (n - split) * (float(np.mean(scaled[split:])) - mean) ** 2
    call = int(min(split, n - split) >= math.ceil(n / 4)
               and float(gaps[split - 1]) >= 0.25 * extent
               and between >= 0.75 * total)
    return call, labels.tolist()


def score(truth, pred):
    expected_call, expected_labels = decision(pred["axis"])
    require(pred["call"] == expected_call, f"decision call differs at {pred['row']}/{pred['arm']}")
    require(pred["labels"] == expected_labels, f"decision labels differ at {pred['row']}/{pred['arm']}")
    times, samples = pred["times"], truth["samples"]
    complete = len(times) == len(samples) and all(
        abs(t - s * 88200) <= TOLERANCE for t, s in zip(times, samples))
    positive = truth["case"] in ("X", "Y")
    correct = -1
    if positive and complete and len(pred["labels"]) == 30:
        matches = sum(a == b for a, b in zip(pred["labels"], truth["labels"]))
        correct = max(matches, 30 - matches)
    ok = complete and bool(pred["call"]) and correct >= 26 if positive else not pred["call"]
    return dict(row=truth["row"], draw=truth["draw"], case=truth["case"], view=truth["view"],
                arm=pred["arm"], complete=int(complete), correct=correct,
                call=pred["call"], ok=int(ok))


def read_json(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(data, list) and all(isinstance(r, dict) for r in data), f"{path.name}: expected array of objects")
    return data


def read_csv(path, fields, key_fields):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        require(tuple(reader.fieldnames or ()) == fields, f"{path.name}: wrong columns")
        result = {}
        for row in reader:
            require(None not in row and all(v is not None for v in row.values()), f"{path.name}: malformed row")
            for field in fields:
                if field in ("case", "view", "arm"):
                    continue
                value = row[field]
                if field not in ("row", "draw", "correct") and value in ("True", "False", "true", "false"):
                    row[field] = int(value.lower() == "true")
                else:
                    row[field] = int(value)
            key = tuple(row[k] for k in key_fields)
            require(key not in result, f"{path.name}: duplicate key {key}")
            result[key] = row
    return result


def verify(base):
    truth_rows = read_json(base / "s61-truth.json")
    predictions = read_json(base / "s61-predictions.json")
    require(len(truth_rows) == 672, "expected 672 truth rows")
    truth = {}
    combinations = set()
    for t in truth_rows:
        require(is_int(t["row"]) and 0 <= t["row"] < 672 and t["row"] not in truth, "invalid or duplicate truth row")
        require(is_int(t["draw"]) and 0 <= t["draw"] < 24 and t["case"] in CASES and t["view"] in VIEWS, "invalid truth identity")
        key = (t["draw"], t["case"], t["view"])
        require(key not in combinations, "duplicate truth draw/case/view")
        combinations.add(key)
        samples, labels = t["samples"], t["labels"]
        require(isinstance(samples, list) and all(is_int(s) for s in samples) and samples == sorted(samples), "invalid truth samples")
        require(len(samples) == (0 if t["case"] == "Noise" else 30), "wrong truth pulse count")
        require(isinstance(labels, list) and all(is_int(x) and x in (-1, 1) for x in labels), "invalid truth labels")
        require(len(labels) == (30 if t["case"] in ("X", "Y") else 0), "wrong truth label count")
        truth[t["row"]] = t
    require(len(predictions) == 672 * 4, "expected 2688 predictions")
    records, peaks = {}, {}
    for p in predictions:
        require(is_int(p["row"]) and p["row"] in truth and p["arm"] in ARMS, "invalid prediction identity")
        key = (p["row"], p["arm"])
        require(key not in records, f"duplicate prediction {key}")
        times, axis, labels = p["times"], p["axis"], p["labels"]
        require(isinstance(times, list) and all(is_int(t) for t in times) and times == sorted(times), f"invalid times {key}")
        require(isinstance(axis, list) and len(axis) == len(times) and all(type(x) in (int, float) and math.isfinite(x) for x in axis), f"invalid axis {key}")
        require(is_int(p["call"]) and p["call"] in (0, 1), f"invalid call {key}")
        require(isinstance(labels, list) and all(is_int(x) and x in (-1, 1) for x in labels), f"invalid labels {key}")
        records[key] = score(truth[p["row"]], p)
        peaks[key] = len(times)
    actual_records = read_csv(base / "s61-records.csv", RECORD_FIELDS, ("row", "arm"))
    require(actual_records.keys() == records.keys(), "record identity/count mismatch")
    for key, record in records.items():
        require(record == actual_records[key], f"record mismatch {key}: expected {record}, found {actual_records[key]}")
    scenes = {}
    for draw in range(24):
        for arm in ARMS:
            subset = [r for r in records.values() if r["draw"] == draw and r["arm"] == arm]
            case_ok = {case.lower(): int(all(r["ok"] for r in subset if r["case"] == case)) for case in CASES}
            quiet = int(all(peaks[(r["row"], arm)] == 0 for r in subset if r["case"] == "Noise"))
            scenes[(draw, arm)] = dict(draw=draw, arm=arm, **case_ok,
                                       strict=int(all(case_ok.values())), recovery=int(case_ok["x"] and case_ok["y"]), quiet=quiet)
    actual_scenes = read_csv(base / "s61-scenes.csv", SCENE_FIELDS, ("draw", "arm"))
    require(len(actual_scenes) == 96 and actual_scenes.keys() == scenes.keys(), "scene identity/count mismatch")
    for key, scene in scenes.items():
        require(scene == actual_scenes[key], f"scene mismatch {key}: expected {scene}, found {actual_scenes[key]}")
    totals = []
    for arm in ARMS:
        sums = [sum(s[m] for s in scenes.values() if s["arm"] == arm) for m in ("strict", "recovery", "quiet")]
        totals.append(f"{arm} strict/recovery/quiet={sums[0]}/{sums[1]}/{sums[2]}")
    print("PASS records=2688 scenes=96; " + "; ".join(totals))


def toy():
    require(decision([]) == (0, []), "toy empty")
    require(decision(list(range(9))) == (0, []), "toy n<10")
    require(decision([0.0] * 10) == (0, []), "toy constant")
    require(decision([0.0] * 5 + [1e-10] * 5) == (0, []), "toy range boundary")
    require(decision([1.0, 0.0] * 5) == (1, [1, -1] * 5), "toy ordering")
    require(decision([0] * 2 + [1] * 8)[0] == 0, "toy minimum side")
    require(decision([0] * 3 + [1] * 7)[0] == 1, "toy ceil boundary")
    require(decision(list(range(10)))[0] == 0, "toy continuous")
    call, labels = decision([0] * 4 + [1] * 4 + [2] * 4)
    require(call == 1 and labels == [-1] * 4 + [1] * 8, "toy first maximum and SS boundary")
    t = dict(row=0, draw=0, case="X", view="A", samples=list(range(30)), labels=[-1] * 15 + [1] * 15)
    p = dict(row=0, arm="H", times=[x * 88200 + TOLERANCE for x in range(30)], axis=[1] * 15 + [0] * 15, call=1, labels=[1] * 15 + [-1] * 15)
    r = score(t, p)
    require(r["complete"] == 1 and r["correct"] == 30 and r["ok"] == 1, "toy tolerance inclusive and sign invariance")
    p["times"][-1] += 1
    r = score(t, p)
    require(r["complete"] == 0 and r["correct"] == -1 and r["ok"] == 0, "toy tolerance exclusion")
    p["times"][-1] -= 1
    t["labels"][:4] = [1] * 4
    r = score(t, p)
    require(r["correct"] == 26 and r["ok"] == 1, "toy correctness acceptance boundary")
    t["labels"][4] = 1
    r = score(t, p)
    require(r["correct"] == 25 and r["ok"] == 0, "toy correctness rejection boundary")
    t.update(case="Noise", samples=[], labels=[])
    p.update(times=[], axis=[], call=0, labels=[])
    require(score(t, p)["complete"] == 1 and score(t, p)["ok"] == 1, "toy empty noise")
    p.update(times=[0], axis=[0])
    require(score(t, p)["complete"] == 0 and score(t, p)["ok"] == 1, "toy noise no-call versus quiet")
    p["call"] = 1
    try:
        score(t, p)
    except ValueError:
        pass
    else:
        raise ValueError("toy incorrect decision accepted")
    print("PASS toy fabricated decision/scoring checks only")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--toy", action="store_true", help="run only in-memory fabricated checks")
    args = parser.parse_args()
    try:
        toy() if args.toy else verify(Path(__file__).resolve().parent)
    except (ValueError, KeyError, TypeError, OSError, OverflowError) as exc:
        parser.exit(1, f"FAIL {exc}\n")
