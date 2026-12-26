"""DQ-01. Fixed annotated pulse streams, without behavioural categories."""
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
from pathlib import Path
import sys

PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


def day(row):
    return str(date(int(row['Date'][-4:]), 1, 1) + timedelta(days=int(row['Tag'][2:5]) - 1))


def millis(t):
    return int((1000 * t).to_integral_value(rounding=ROUND_HALF_UP))


def series(path, verbose=False):
    assert sha256(path.read_bytes()).hexdigest() == PIN
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 3933
    counts = defaultdict(Counter)
    for r in rows:
        if r['Tag'] not in ('sw106a', 'sw133b'):
            counts[day(r)][r['Tag']] += 1
    keep = {d: min(c, key=lambda t: (-c[t], t)) for d, c in counts.items()}
    assert len(set(keep.values())) == len(keep)
    excluded, speakers = Counter(), defaultdict(set)
    seen, obs = set(), defaultdict(list)
    for r in rows:
        d, tag = day(r), r['Tag']
        if keep.get(d) != tag:
            excluded['other-view'] += 1
            continue
        if r['Focal'] not in ('0', '1', '0.0', '1.0'):
            excluded['unknown-channel'] += 1
            continue
        bit = int(Decimal(r['Focal']))
        n = int(r['nClicks'])
        if not 2 <= n <= 41:
            excluded['length'] += 1
            continue
        try:
            now = Decimal(r['TsTo'])
            gaps = [Decimal(r[f'ICI{i}']) for i in range(1, n)]
        except ArithmeticError:
            excluded['invalid-time'] += 1
            continue
        if not now.is_finite() or not all(g.is_finite() and g > 0 for g in gaps):
            excluded['invalid-time'] += 1
            continue
        stamps = [millis(now)]
        for gap in gaps:
            now += gap
            stamps.append(millis(now))
        key = (tag, r['REC'])
        token = key, bit, tuple(stamps)
        if token in seen:
            excluded['identical'] += 1
            continue
        seen.add(token)
        block = '2015-03-31' if d == '2015-04-01' else d
        name = r['Name'].strip().upper()
        if name not in ('', 'UNID', 'UNKNOWN', 'NA', 'NAN'):
            speakers[name].add(block)
        obs[block, key].extend((t, bit) for t in stamps)
    grouped = defaultdict(list)
    for (b, k), events in sorted(obs.items()):
        events.sort()
        origin = events[0][0]
        grouped[b].append([(t-origin, bit) for t, bit in events])
    repeat = {b for ids in speakers.values() if len(ids) > 1 for b in ids}
    if verbose:
        print('input, selected dates, retained rows, exclusions', len(rows), len(keep), len(seen), dict(excluded))
        print('block, series, both-channel series, pulses, ties, repeated wearer')
        for k, streams in grouped.items():
            print(k, len(streams), sum(len({b for _, b in s}) == 2 for s in streams),
                  sum(map(len, streams)), sum(len(s) - len({t for t, _ in s}) for s in streams), k in repeat)
        print('total blocks, series, pulses, repeated blocks', len(grouped), len(obs),
              sum(map(len, obs.values())), len(repeat))
        print('repeated named wearers', sum(len(ids) > 1 for ids in speakers.values()))
    assert len(seen) + sum(excluded.values()) == len(rows)
    return dict(grouped), repeat


if __name__ == '__main__':
    series(Path(sys.argv[1]), True)
