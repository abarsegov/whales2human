"""Independent exact-arithmetic consistency audit for 16 kHz forecasts."""
import csv
from collections import defaultdict
from datetime import datetime
from fractions import Fraction as F
import json
from pathlib import Path
import sys

RATE = 16000
TIMES = (240, 300, 360)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def schedule(frames):
    return tuple(t for t in TIMES if frames >= RATE * (t + 120))


def coverage_rows(rows):
    result = {}
    for row in rows:
        name = row['recording']
        require(bool(name) and name not in result, 'duplicate or empty recording')
        raw = row['native_frames']
        if raw:
            n = int(raw)
            require(n >= 0 and int(row['cutoffs']) == len(schedule(n)), 'invalid coverage')
            result[name] = schedule(n)
        else:
            result[name] = ()
    return result


def key_of(row, coverage):
    key = row['key']
    require(isinstance(key, list) and len(key) == 3, 'invalid key')
    name, track, t = key
    require(isinstance(name, str) and type(track) is int and track >= 0 and type(t) is int,
            'invalid key fields')
    require(name in coverage and t in coverage[name], 'key outside schedule')
    try:
        day = name.split('.')[1][:8]
        require(len(day) == 8 and day.isascii() and day.isdigit(), 'invalid recording date')
        datetime.strptime(day, '%Y%m%d')
    except (IndexError, ValueError) as exc:
        raise ValueError('invalid recording date') from exc
    return tuple(key), day


def predictions(row):
    old, now = row['prior'], row['current']
    v, u, d = (F(now[k]) for k in ('last_rate', 'rate_before', 'depth_m'))
    x, z = d / 500, min(d, F(300)) / 300
    base = F(215) + 323*v + 187*u - 35*x - 69*z - 83*x*x
    def calc(depth, speed):
        return (base + 10*F(speed) + 128*(F(depth)-d)/500)/1000
    s = calc(old['depth_m'], old['last_rate'])
    m = calc(old['neighbours_depth_m'], old['neighbours_rate'])
    values = row['predicted']
    require(isinstance(values, list) and len(values) == 5, 'invalid predictions')
    require(F(values[0]) == s and F(values[1]) == m, 'forecast mismatch')
    return s, m


def verify(coverage, forecasts, labels=None):
    require(isinstance(forecasts, list), 'forecasts must be a list')
    indexed = {}
    for row in forecasts:
        key, day = key_of(row, coverage)
        require(key not in indexed, 'duplicate forecast key')
        s, m = predictions(row)
        indexed[key] = (row, day, s, m)
    print('Forecasts verified:', len(indexed))
    if labels is None:
        return
    require(isinstance(labels, list), 'labels must be a list')
    seen, daily = set(), defaultdict(list)
    for row in labels:
        key, day = key_of(row, coverage)
        require(key not in seen and key in indexed, 'duplicate or unknown label key')
        seen.add(key)
        source, _, s, m = indexed[key]
        require(row['predicted'] == source['predicted'] and row['single'] == source['single']
                and type(row['single']) is bool and type(row['strong']) is bool,
                'label does not match forecast')
        y = F(row['y'])
        daily[day].append(((s-y)**2, (m-y)**2))
    print('Scored rows:', len(seen))
    if not daily:
        print('No scored rows; metrics undefined')
        return
    means = [(sum((a for a, _ in rows), F())/len(rows),
              sum((b for _, b in rows), F())/len(rows)) for rows in daily.values()]
    s = sum((a for a, _ in means), F())/len(means)
    m = sum((b for _, b in means), F())/len(means)
    print('Dates:', len(means))
    print('Date-equal MSE S:', s)
    print('Date-equal MSE M:', m)
    print('Percent change (S-M)/S:', 100*(s-m)/s if s else 'undefined')
    print('Date wins/losses/ties for M:', sum(b < a for a, b in means),
          sum(b > a for a, b in means), sum(b == a for a, b in means))


def main(args):
    require(len(args) in (2, 3), 'usage: sxr_verify.py coverage.csv predictions.json [labels.json]')
    with Path(args[0]).open(encoding='utf-8', newline='') as stream:
        coverage = coverage_rows(csv.DictReader(stream))
    forecasts = json.loads(Path(args[1]).read_text(encoding='utf-8'))
    labels = json.loads(Path(args[2]).read_text(encoding='utf-8')) if len(args) == 3 else None
    verify(coverage, forecasts, labels)


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except (ValueError, KeyError, TypeError, OSError, ZeroDivisionError) as exc:
        print('Verification failed:', type(exc).__name__, file=sys.stderr)
        sys.exit(1)
