#!/usr/bin/env python3
"""Validate the preregistered S15 table and ledger using only the standard library."""
import csv
import json
import math
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ARMS = ('U', 'V', 'H', 'HL', 'D', 'DL', 'P')
FORWARD = ('forward', 'forward_B', 'forward_early')
PAIRS = dict(zip(FORWARD, ('reverse', 'reverse_B', 'reverse_early')))
CASES = ('forward', 'reverse', 'forward_B', 'reverse_B', 'forward_early', 'reverse_early', 'null', 'noise')
FIELDS = ('draw', 'arm', 'case', 'q', 't', 'length', 'r', 'score', 'threshold', 'called', 'truth_q', 'truth_t', 'truth_length', 'iou', 'localized')


def fail(message):
    raise ValueError(message)


def integer(value, name):
    try:
        n = int(value)
    except (TypeError, ValueError):
        fail(f'{name}: expected integer, got {value!r}')
    if str(n) != str(value).strip():
        fail(f'{name}: invalid integer {value!r}')
    return n


def number(value, name):
    try:
        n = float(value)
    except (TypeError, ValueError):
        fail(f'{name}: expected number, got {value!r}')
    if not math.isfinite(n):
        fail(f'{name}: non-finite number')
    return n


def boolean(value, name):
    if value in ('1', 'true', 'True'):
        return True
    if value in ('0', 'false', 'False'):
        return False
    fail(f'{name}: expected boolean, got {value!r}')


def close(a, b, name):
    if abs(a - b) > 1e-9:
        fail(f'{name}: {a!r} != {b!r}')


def interval_iou(start, length, truth, truth_length):
    intersection = max(0, min(start + length, truth + truth_length) - max(start, truth))
    return intersection / (length + truth_length - intersection)


def main():
    with (ROOT / 's15-table.csv').open(newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None or len(reader.fieldnames) != len(set(reader.fieldnames)) or not set(FIELDS).issubset(reader.fieldnames):
            fail('missing or duplicate table columns')
        rows = {}
        truths = {}
        for line, row in enumerate(reader, 2):
            draw = integer(row['draw'], f'line {line} draw')
            arm, case = row['arm'], row['case']
            key = (draw, arm, case)
            if key in rows:
                fail(f'duplicate row {key}')
            if arm not in ARMS or not (0 <= draw <= 42) or case not in (('null',) if draw <= 18 else CASES):
                fail(f'invalid row key {key}')
            q, t, length = (integer(row[x], f'{key} {x}') for x in ('q', 't', 'length'))
            if not (12 <= length <= 28 and 0 <= q <= 40 - length and 0 <= t <= 40 - length):
                fail(f'{key}: invalid window')
            r = number(row['r'], f'{key} r')
            if not -1 <= r <= 1:
                fail(f'{key}: invalid correlation')
            score = number(row['score'], f'{key} score')
            close(score, math.sqrt(length - 3) * math.atanh(max(-.999999, min(.999999, r))), f'{key} score')
            threshold = number(row['threshold'], f'{key} threshold')
            called = boolean(row['called'], f'{key} called')
            if called != (score > threshold):
                fail(f'{key}: incorrect call')
            if draw >= 19 and case in FORWARD:
                tq, tt, tl = (integer(row[x], f'{key} {x}') for x in ('truth_q', 'truth_t', 'truth_length'))
                if not (16 <= tl <= 24 and 1 <= tq <= 39 - tl and 1 <= tt <= 39 - tl):
                    fail(f'{key}: invalid truth')
                truth = (tq, tt, tl)
                if draw in truths and truths[draw] != truth:
                    fail(f'{key}: inconsistent truth for draw')
                truths[draw] = truth
                iou = number(row['iou'], f'{key} iou')
                expected_iou = min(interval_iou(q, length, tq, tl), interval_iou(t, length, tt, tl)) if called else 0.0
                close(iou, expected_iou, f'{key} iou')
                localized = boolean(row['localized'], f'{key} localized')
                expected_localized = called and all(abs(x - y) <= 2 for x, y in ((q, tq), (t, tt), (q + length, tq + tl), (t + length, tt + tl)))
                if localized != expected_localized:
                    fail(f'{key}: incorrect localization')
            else:
                if any(row[x] != '' for x in ('truth_q', 'truth_t', 'truth_length', 'iou', 'localized')):
                    fail(f'{key}: nonblank truth or metric')
                iou, localized = None, None
            rows[key] = dict(score=score, threshold=threshold, called=called, iou=iou, localized=localized)
    expected = {(d, a, c) for a in ARMS for d in range(43) for c in (('null',) if d <= 18 else CASES)}
    if set(rows) != expected:
        fail(f'coverage mismatch: {len(rows)} rows; missing {len(expected - set(rows))}, extra {len(set(rows) - expected)}')
    with (ROOT / 's15-ledger.json').open(encoding='utf-8-sig') as f:
        ledger = json.load(f)
    summary = ledger['summary']
    for arm in ARMS:
        calibration_max = max(rows[(d, arm, 'null')]['score'] for d in range(19))
        for d, a, c in expected:
            if a == arm:
                close(rows[(d, a, c)]['threshold'], calibration_max, f'{(d, a, c)} threshold')
        ranked = {c: sum(rows[(d, arm, c)]['score'] > rows[(d, arm, PAIRS[c])]['score'] for d in range(19, 43)) for c in FORWARD}
        calls = {c: sum(rows[(d, arm, c)]['called'] for d in range(19, 43)) for c in CASES}
        localized = {c: sum(rows[(d, arm, c)]['localized'] for d in range(19, 43)) for c in FORWARD}
        joint = {c: sum(rows[(d, arm, c)]['localized'] and not rows[(d, arm, PAIRS[c])]['called'] for d in range(19, 43)) for c in FORWARD}
        median_iou = {c: statistics.median(rows[(d, arm, c)]['iou'] for d in range(19, 43)) for c in FORWARD}
        stable = sum(all(rows[(d, arm, c)]['localized'] for c in FORWARD) for d in range(19, 43))
        rank_pass = min(ranked.values()) >= 20
        detect_pass = (all(calls[c] >= 20 for c in FORWARD) and all(calls[c] <= 3 for c in CASES if c not in FORWARD) and all(localized[c] >= 18 and joint[c] >= 18 and median_iou[c] >= .70 for c in FORWARD) and stable >= 18)
        actual = summary[arm]
        for name, value in dict(ranked=ranked, calls=calls, localized=localized, joint=joint, median_iou=median_iou, stable=stable, rank_pass=rank_pass, detect_pass=detect_pass).items():
            if name not in actual or actual[name] != value:
                fail(f'{arm} {name}: ledger mismatch; expected {value!r}, got {actual.get(name)!r}')
    print(f'PASS: {len(rows)} rows and all seven arm summaries validated')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, OSError, TypeError, json.JSONDecodeError) as exc:
        raise SystemExit(f'FAIL: {exc}')
