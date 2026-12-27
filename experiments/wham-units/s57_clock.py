"""Independent S57 synthetic clock/score audit; no model or audio loading.

Run --toy for manufactured checks. With no arguments, read adjacent
s57-events.jsonl and s57-records.csv, require the complete two-panel inventory,
and recompute every reported value. H/A checks establish grid membership only,
not whether the supplied detected peaks were selected correctly.
"""
from __future__ import annotations

import argparse
from bisect import bisect_left
import csv
from functools import lru_cache
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from s56_order import fractional_fields
from s56_detector import phase_triples

DEN = 88200
CASES = ('Binary', 'PhaseBits', 'Uniform', 'Oscillator', 'Permuted',
         'OnGrid', 'Ambiguous', 'Shuffle', 'Noise')
CLOCKS = {'fresh': ('Exact', 'G0', 'G1', 'F0', 'F1'),
          'prior': ('Exact', 'G0', 'G1', 'H0', 'H1', 'H2', 'H3',
                    'A0', 'A1', 'A2', 'A3')}
DRAWS = {'fresh': 384, 'prior': 24}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def ints(values, name):
    require(isinstance(values, list) and all(type(v) is int for v in values),
            f'{name}: expected integer list')
    return values


def grid(origin):
    raw = np.arange(768, 575 * 1536, 1536, dtype=np.int64) * 16000 + origin * DEN
    result = raw[(raw >= 32000 * DEN) & (raw < 160000 * DEN)][-459:]
    require(len(result) == 459, 'grid length')
    return tuple(map(int, result))


GRIDS = (grid(16000), grid(9000))
FINE = tuple(tuple(v for pair in zip(g[:-1], ((a+b)//2 for a,b in zip(g,g[1:])))
                   for v in pair) + (g[-1],) for g in GRIDS)


def nearest(t, centers):
    """Integer bisection, with an earlier-center tie and clamped endpoints."""
    j = bisect_left(centers, t)
    if j == 0:
        return centers[0]
    if j == len(centers):
        return centers[-1]
    return centers[j-1] if t-centers[j-1] <= centers[j]-t else centers[j]


@lru_cache(maxsize=25000)
def decision(ticks):
    t = np.asarray(ticks, dtype=np.int64)
    peaks = list(range(len(t)))
    halves = [phase_triples(peaks, t, h) for h in (0, 1)]
    phase = 0 if halves[0][1] <= halves[1][1] else 1
    n, cv, ratios = halves[phase]
    alt = halves[1-phase][1]
    labels = ()
    period = gapcall = 0
    if n >= 10:
        ranked = sorted(range(n), key=lambda i: ratios[i])
        ordered = [ratios[i] for i in ranked]
        gaps = [b-a for a,b in zip(ordered, ordered[1:])]
        split = max(range(n-1), key=lambda i: gaps[i]) + 1
        gap = gaps[split-1]
        upper = set(ranked[split:])
        labels = tuple(int(i in upper) for i in range(n))
        period = int(cv <= .08 and alt-cv >= .04 and alt < 99)
        gapcall = int(period and gap >= .12 and
                      gap >= .45*(ordered[-1]-ordered[0]) and min(split,n-split) >= 4)
    f = fractional_fields(ratios, period, gapcall)
    return phase, n, labels, period, f['fcall'], f['flat'], f['fs']


def recovery(event, ticks, phase, n, labels, call):
    if not call:
        return 0
    actual = [v*DEN for v in event['samples']]
    truth = [actual[event['offset']+2*j:event['offset']+2*j+3] for j in range(14)]
    predicted = [ticks[phase+2*j:phase+2*j+3] for j in range(n)]
    links = [[all(abs(a-b) <= 560*DEN for a,b in zip(p,t)) for t in truth]
             for p in predicted]
    require(all(sum(row) <= 1 for row in links) and
            all(sum(row[k] for row in links) <= 1 for k in range(14)),
            'non-unique linked triples')
    correct = sum(links[i][j] and labels[i] == event['labels'][j]
                  for i in range(n) for j in range(14))
    return int(40*correct >= 17*(14+n))


def values(event, clock):
    ticks = tuple(event['times'][clock])
    phase,n,labels,period,call,flat,score = decision(ticks)
    case = event['case']
    ok = (-1 if case == 'Permuted' else recovery(event,ticks,phase,n,labels,call)
          if case in CASES[:2] else 1-call)
    return dict(period=period,call=call,flat=flat,score=score,ok=ok)


def check_event(event):
    panel, draw, case = event['panel'], event['draw'], event['case']
    require(panel in CLOCKS and type(draw) is int and 0 <= draw < DRAWS[panel]
            and case in CASES, 'event key')
    samples = ints(event['samples'], 'samples')
    require(all(a < b for a,b in zip(samples,samples[1:])), 'sample ordering')
    require((not samples) == (case == 'Noise'), 'empty samples')
    require(type(event['offset']) is int and event['offset'] in
            ((0,1) if case in CASES[:7] else (-1,)), 'offset')
    labels = ints(event['labels'], 'labels')
    require((len(labels) == 14 and set(labels) <= {0,1}) if case in CASES[:2]
            else not labels, 'labels')
    if case in CASES[:7]:
        require(len(samples) >= event['offset']+29, 'truth triple count')
    require(set(event['times']) == set(CLOCKS[panel]), 'clock inventory')
    exact = [v*DEN for v in samples]
    for clock, ticks in event['times'].items():
        ints(ticks, clock)
        require(all(a < b for a,b in zip(ticks,ticks[1:])), f'{clock}: ordering')
        if clock == 'Exact':
            require(ticks == exact, 'Exact clock mismatch')
        elif clock[0] in 'GF':
            centers = (GRIDS if clock[0] == 'G' else FINE)[int(clock[1])]
            require(ticks == [nearest(t,centers) for t in exact], f'{clock}: quantization mismatch')
        else:
            centers = set(GRIDS[int(clock[1])//2])
            require(all(t in centers for t in ticks), f'{clock}: off-grid detected peak')
    return panel,draw,case


def verify():
    events = {}
    with (ROOT/'s57-events.jsonl').open(encoding='utf-8') as stream:
        for line in stream:
            event = json.loads(line)
            key = check_event(event)
            require(key not in events, f'duplicate event {key}')
            events[key] = event
    expected = {(p,d,c) for p in CLOCKS for d in range(DRAWS[p]) for c in CASES}
    require(set(events) == expected, 'incomplete event inventory')
    seen = set()
    with (ROOT/'s57-records.csv').open(newline='', encoding='utf-8') as stream:
        reader = csv.DictReader(stream)
        require(set(reader.fieldnames or []) == {'panel','draw','clock','case','period','call','flat','score','ok'},
                'CSV fields')
        for row in reader:
            p,d,c,k = row['panel'], int(row['draw']), row['case'], row['clock']
            key = p,d,c,k
            require((p,d,c) in events and k in CLOCKS[p], f'unknown record {key}')
            require(key not in seen, f'duplicate record {key}')
            seen.add(key)
            want = values(events[p,d,c],k)
            for name, value in want.items():
                observed = float(row[name]) if name == 'score' else int(row[name])
                require(math.isfinite(observed) and (abs(observed-value) <= 1e-8
                        if name == 'score' else observed == value),
                        f'{key} {name}: observed {observed}, expected {value}')
    require(seen == {(p,d,c,k) for p,d,c in expected for k in CLOCKS[p]},
            'incomplete record inventory')
    print(f'PASS: {len(events)} events; {len(seen)} records; direct LS scores within 1e-8')


def toy():
    require(nearest(15,(10,20)) == 10 and nearest(16,(10,20)) == 20,
            'nearest tie')
    require(nearest(-1,(10,20)) == 10 and nearest(30,(10,20)) == 20, 'endpoints')
    for g,f in zip(GRIDS,FINE):
        require(len(f) == 917 and f[::2] == g, 'midpoint grid')
        require(all(2*f[2*i+1] == g[i]+g[i+1] for i in range(458)), 'integer midpoints')
    samples = np.r_[40000,40000+np.cumsum(np.tile([2400,4800,4800,2400],7))].tolist()
    event = dict(panel='fresh',draw=0,case='Binary',samples=samples,offset=0,labels=[0,1]*7)
    ticks = tuple(v*DEN for v in samples)
    phase,n,labels,period,call,flat,score = decision(ticks)
    require(period == 1 and labels == tuple(event['labels']), 'Gap classification')
    # Test linked scoring independently of fractional rejection of this flat pattern.
    require(recovery(event,tuple(t+560*DEN for t in ticks),phase,n,labels,1) == 1,
            'inclusive linked tolerance')
    require(recovery(event,tuple(t+560*DEN+1 for t in ticks),phase,n,labels,1) == 0,
            'outside linked tolerance')
    require(recovery(event,ticks,phase,n,labels,0) == 0, 'call required')
    require(decision(())[3:] == (0,0,0,0.0), 'empty timing')
    empty = dict(panel='prior',draw=0,case='Noise',samples=[],offset=-1,labels=[],
                 times={k:[] for k in CLOCKS['prior']})
    empty['times']['H0'] = [GRIDS[0][0]]
    check_event(empty)
    empty['times']['H0'] = [GRIDS[0][0]+1]
    try:
        check_event(empty)
    except ValueError:
        pass
    else:
        raise ValueError('off-grid Noise must be rejected')
    print('PASS: manufactured nearest/midpoint, timing, linked-F1, and Noise membership checks')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--toy', action='store_true')
    args = parser.parse_args()
    start = time.process_time()
    try:
        toy() if args.toy else verify()
    except (OSError,ValueError,KeyError,TypeError,IndexError) as exc:
        print(f'FAIL: {exc}', file=sys.stderr)
        return 1
    print(f'CPU seconds: {time.process_time()-start:.3f}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
