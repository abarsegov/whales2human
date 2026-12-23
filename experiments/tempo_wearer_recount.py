import csv
import hashlib
import math
import statistics
import sys
from collections import defaultdict

path = sys.argv[1]
with open(path, 'rb') as f:
    assert hashlib.sha256(f.read()).hexdigest() == '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'

def present(s):
    return bool(s and s.strip() and s.strip().upper() not in ('NA', '#N/A'))

rows = []
with open(path, newline='', encoding='utf-8-sig') as f:
    for line, d in enumerate(csv.DictReader(f), 2):
        try:
            tag, whale = d['Tag'].strip(), d['Whale'].strip()
            if not present(tag) or not present(whale):
                continue
            start, n = float(d['TsTo']), float(d['nClicks'])
            if not math.isfinite(start) or not math.isfinite(n) or n != int(n) or n < 3:
                continue
            n = int(n)
            gaps = [float(d[f'ICI{i}']) for i in range(1, n)]
            if not all(math.isfinite(g) and g >= .015 for g in gaps):
                continue
        except (ValueError, KeyError, OverflowError):
            continue
        day = (tag[:-1] if tag[-1].isalpha() else tag).lower()
        bout = d['Bout'].strip()
        episode = tag + ':' + bout if bout else (d['REC'].strip() or tag)
        median = statistics.median(gaps)
        kind = (n, tuple(g > 1.5 * median for g in gaps))
        rows.append(dict(line=line, tag=tag, whale=whale, day=day, episode=episode,
                         start=start, end=start + sum(gaps), gaps=gaps, kind=kind,
                         value=math.log(statistics.mean(gaps)), focal=d['Focal'].strip()))

raw_count = len(rows)
buckets = defaultdict(list)
for r in rows:
    buckets[(r['day'], len(r['gaps']))].append(r)
discard = set()
for group in buckets.values():
    for i, a in enumerate(group):
        for b in group[i + 1:]:
            if a['tag'] != b['tag'] and max(abs(x-y) for x, y in zip(a['gaps'], b['gaps'])) <= .002:
                discard.update((a['line'], b['line']))
rows = [r for r in rows if r['line'] not in discard]
kind_values = defaultdict(list)
for r in rows:
    kind_values[r['kind']].append(r['value'])
means = {k: statistics.mean(v) for k, v in kind_values.items()}
for r in rows:
    r['mark'] = r['value'] - means[r['kind']]

episodes = defaultdict(list)
for r in rows:
    episodes[r['episode']].append(r)

def focal(r, v):
    try:
        return float(r['focal']) == v
    except ValueError:
        return False

def dist(a, b):
    return abs(a['mark'] - b['mark'])

variants = {name: defaultdict(list) for name in ('primary', 'shared', 'nearest')}
for group in episodes.values():
    outsiders = [r for r in group if focal(r, 0)]
    for t in (r for r in group if focal(r, 1)):
        candidates = [p for p in outsiders if p['whale'] != t['whale']]
        past = [p for p in candidates if .2 <= t['start'] - p['end'] <= 5]
        future = [p for p in candidates if .2 <= p['start'] - t['end'] <= 5]
        if not past or not future or not any(abs(p['start'] - t['start']) > 15 for p in candidates):
            continue
        assert not ({p['line'] for p in past} & {p['line'] for p in future})
        variants['primary'][t['day']].append((statistics.mean(dist(t,p) for p in past), statistics.mean(dist(t,p) for p in future), len(past), len(future)))
        p = min(past, key=lambda p: (t['start'] - p['end'], p['line']))
        q = min(future, key=lambda p: (p['start'] - t['end'], p['line']))
        variants['nearest'][t['day']].append((dist(t,p), dist(t,q), 1, 1))
        labels = {p['whale'] for p in past} & {p['whale'] for p in future}
        if labels:
            pp = [p for p in past if p['whale'] in labels]
            ff = [p for p in future if p['whale'] in labels]
            variants['shared'][t['day']].append((statistics.mean(statistics.mean(dist(t,p) for p in pp if p['whale'] == label) for label in labels), statistics.mean(statistics.mean(dist(t,p) for p in ff if p['whale'] == label) for label in labels), len(pp), len(ff)))

print('valid_before_dedup', raw_count, 'discarded', len(discard), 'included', len(rows))
for name, days in variants.items():
    past = statistics.mean(statistics.mean(x[0] for x in v) for v in days.values())
    future = statistics.mean(statistics.mean(x[1] for x in v) for v in days.values())
    flat = [x for v in days.values() for x in v]
    print(name, 'days', len(days), 'targets', len(flat), 'pairs', sum(x[2] for x in flat), sum(x[3] for x in flat), 'distances', f'{past:.10f}', f'{future:.10f}', 'delta', f'{future-past:.10f}')
