"""Independent S59 structural recount; --toy uses only fabricated in-memory data.

Normal execution reads adjacent s59-truth.json, s59-predictions.json and
s59-scenes.csv. This audits supplied event times, not acoustic peak extraction.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from s57_clock import CASES, DEN, decision, recovery

ARMS = ('H0', 'H1', 'E0', 'E1', 'B')
VIEWS = ('A', 'B', 'E', 'F')
NAMED = ('Binary', 'PhaseBits', 'Uniform', 'Oscillator', 'OnGrid', 'Shuffle', 'Noise')
COMPONENTS = tuple(c.lower() for c in NAMED) + ('strict', 'safe', 'paired')
TRUTH_FIELDS = {'row', 'draw', 'case', 'view', 'samples', 'offset', 'labels'}
PRED_FIELDS = {'row', 'arm', 'times', 'period', 'call', 'flat', 'score'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def integer(value, name):
    require(type(value) is int, f'{name}: integer required')
    return value


def ordered(values, name):
    require(isinstance(values, list), f'{name}: list required')
    require(all(type(v) is int and 0 <= v <= (2**63-1)//2 for v in values),
            f'{name}: nonnegative bounded integer times required')
    require(all(a < b for a, b in zip(values, values[1:])), f'{name}: ordering')


def validate_truth(truth):
    require(isinstance(truth, list) and len(truth) == 864, 'truth: 864 rows required')
    by_row, by_key = {}, {}
    for event in truth:
        require(isinstance(event, dict) and set(event) == TRUTH_FIELDS, 'truth fields')
        row = integer(event['row'], 'row')
        draw = integer(event['draw'], 'draw')
        case, view = event['case'], event['view']
        require(0 <= row < 864 and 0 <= draw < 24 and case in CASES and view in VIEWS,
                'truth key out of range')
        key = draw, case, view
        require(row not in by_row and key not in by_key, 'duplicate truth row/key')
        samples = event['samples']
        ordered(samples, 'samples')
        require(all(s <= (2**63-1)//(2*DEN) for s in samples), 'sample tick overflow')
        require((not samples) == (case == 'Noise'), 'empty truth samples')
        offset = integer(event['offset'], 'offset')
        require(offset in ((0, 1) if case in CASES[:7] else (-1,)), 'offset semantics')
        labels = event['labels']
        require(isinstance(labels, list) and all(type(v) is int for v in labels), 'labels type')
        require((len(labels) == 14 and set(labels) <= {0, 1}) if case in CASES[:2]
                else not labels, 'label semantics')
        if case in CASES[:7]:
            require(len(samples) >= offset+29, 'truth triple count')
        by_row[row], by_key[key] = event, event
    require(set(by_row) == set(range(864)), 'truth row inventory')
    require(set(by_key) == {(d, c, v) for d in range(24) for c in CASES for v in VIEWS},
            'truth condition inventory')
    return by_row, by_key


def evaluate(event, ticks):
    phase, n, labels, period, call, flat, score = decision(tuple(ticks))
    ok = (recovery(event, ticks, phase, n, labels, call) if event['case'] in CASES[:2]
          else 1-call)
    return dict(period=period, call=call, flat=flat, score=score, ok=ok)


def recount(truth, predictions):
    by_row, by_key = validate_truth(truth)
    require(isinstance(predictions, list) and len(predictions) == 4320,
            'predictions: 4320 rows required')
    values, seen = {}, set()
    for pred in predictions:
        require(isinstance(pred, dict) and set(pred) == PRED_FIELDS, 'prediction fields')
        row, arm = integer(pred['row'], 'prediction row'), pred['arm']
        require(row in by_row and arm in ARMS, 'prediction row/arm')
        require((row, arm) not in seen, 'duplicate prediction')
        seen.add((row, arm))
        ordered(pred['times'], 'detected times')
        event = by_row[row]
        want = evaluate(event, tuple(pred['times']))
        for name in ('period', 'call', 'flat'):
            require(integer(pred[name], name) == want[name], f'{row}/{arm}: {name} mismatch')
        score = pred['score']
        require(type(score) in (int, float) and math.isfinite(score), 'score must be finite')
        require(abs(score-want['score']) <= 1e-8, f'{row}/{arm}: direct LS score mismatch')
        values[event['draw'], arm, event['case'], event['view']] = want
    require(seen == {(r, a) for r in range(864) for a in ARMS}, 'prediction inventory')
    for draw in range(24):
        for case in CASES:
            event = by_key[draw, case, 'A']
            values[draw, 'Exact', case, 'A'] = evaluate(event, tuple(s*DEN for s in event['samples']))
    scenes = {}
    for draw in range(24):
        for arm in ARMS + ('Exact',):
            views = ('A',) if arm == 'Exact' else VIEWS
            get = lambda c, v: values[draw, arm, c, v]
            result = {c.lower(): int(all(get(c, v)['ok'] for v in views)) for c in NAMED}
            result['strict'] = int(all(result.values()))
            result['safe'] = int(all(not get('Ambiguous', v)['call'] for v in views))
            result['paired'] = int(all(get('Oscillator', v)['period'] and
                get('Permuted', v)['period'] and
                get('Oscillator', v)['score']-get('Permuted', v)['score'] >= .10 for v in views))
            scenes[draw, arm] = result
    return scenes


def compare_scenes(rows, scenes):
    require(len(rows) == 144, 'scenes: 144 rows required')
    seen = set()
    for row in rows:
        require(set(row) == {'draw', 'arm', *COMPONENTS}, 'scene fields')
        require(row['draw'] in {str(d) for d in range(24)}, 'scene draw')
        key = int(row['draw']), row['arm']
        require(key in scenes and key not in seen, 'unknown/duplicate scene')
        seen.add(key)
        for name in COMPONENTS:
            require(row[name] in ('0', '1') and int(row[name]) == scenes[key][name],
                    f'{key}: scene {name} mismatch')
    require(seen == set(scenes), 'scene inventory')


def summary(scenes):
    h1 = sum(scenes[d, 'H1']['strict'] and not scenes[d, 'H0']['strict'] for d in range(24))
    h0 = sum(scenes[d, 'H0']['strict'] and not scenes[d, 'H1']['strict'] for d in range(24))
    n = h1+h0
    p = sum(math.comb(n, k) for k in range(h1, n+1))/2**n if n else 1.0
    totals = {a: {c: sum(scenes[d, a][c] for d in range(24)) for c in COMPONENTS}
              for a in ARMS + ('Exact',)}
    return dict(status='PASS', H1_wins=h1, H0_wins=h0, p=p,
                truth_rows=864, prediction_rows=4320, scene_rows=len(scenes), totals=totals)


def toy():
    # Exercise the actual fractional LS branch and inclusive recovery boundary.
    binary = [40000]
    for gap in [2400, 4800, 4800, 2400]*7:
        binary.append(binary[-1]+gap)
    ticks = tuple(s*DEN for s in binary)
    phase, n, labels, period, call, flat, score = decision(ticks)
    require(period == 1 and flat == 1 and call == 0 and abs(score) <= 1e-8,
            'fractional flat-pattern veto')
    event = dict(samples=binary, offset=0, labels=[0, 1]*7)
    require(recovery(event, tuple(t+560*DEN for t in ticks), phase, n, labels, 1) == 1,
            'inclusive recovery tolerance')
    require(recovery(event, tuple(t+560*DEN+1 for t in ticks), phase, n, labels, 1) == 0,
            'recovery outside tolerance')
    samples = [40000+2400*i for i in range(29)]
    truth, predictions = [], []
    for d in range(24):
        for c in CASES:
            for v in VIEWS:
                event = dict(row=len(truth), draw=d, case=c, view=v,
                    samples=[] if c == 'Noise' else samples[:],
                    offset=0 if c in CASES[:7] else -1,
                    labels=[0, 1]*7 if c in CASES[:2] else [])
                truth.append(event)
                for arm in ARMS:
                    predictions.append(dict(row=event['row'], arm=arm, times=[],
                                            period=0, call=0, flat=0, score=0.0))
    scenes = recount(truth, predictions)
    rows = [dict(draw=str(d), arm=a, **{k: str(v) for k, v in r.items()})
            for (d, a), r in scenes.items()]
    compare_scenes(rows, scenes)
    require(summary(scenes)['p'] == 1, 'no-discordance p')
    scenes[0, 'H1']['strict'] = scenes[1, 'H1']['strict'] = 1
    scenes[2, 'H0']['strict'] = 1
    require(summary(scenes)['p'] == .5, 'binomial upper tail')
    require(scenes[0, 'H0']['safe'] == 1 and scenes[0, 'H0']['paired'] == 0,
            'safe/paired components')
    def rejects(fn):
        try:
            fn()
        except ValueError:
            return
        raise ValueError('fabricated invalid input accepted')
    rejects(lambda: validate_truth(truth[:-1]+[truth[0]]))
    rejects(lambda: recount(truth, predictions[:-1]+[predictions[0]]))
    rejects(lambda: recount(truth, [dict(predictions[0], score=2e-8)]+predictions[1:]))
    rejects(lambda: compare_scenes(rows[:-1]+[rows[0]], scenes))
    rejects(lambda: ordered([2, 2], 'toy'))
    print(json.dumps(dict(status='PASS', toy=True, checks='inventories, direct score, scenes, binomial, rejection')))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--toy', action='store_true')
    args = parser.parse_args()
    try:
        if args.toy:
            toy()
        else:
            truth = json.loads((ROOT/'s59-truth.json').read_text(encoding='utf-8'))
            predictions = json.loads((ROOT/'s59-predictions.json').read_text(encoding='utf-8'))
            scenes = recount(truth, predictions)
            with (ROOT/'s59-scenes.csv').open(encoding='utf-8', newline='') as handle:
                reader = csv.DictReader(handle)
                require(len(reader.fieldnames or []) == len(COMPONENTS)+2, 'CSV header count')
                compare_scenes(list(reader), scenes)
            print(json.dumps(summary(scenes), separators=(',', ':')))
        return 0
    except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError) as exc:
        print(json.dumps(dict(status='FAIL', error=str(exc))))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
