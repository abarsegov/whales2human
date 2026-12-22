import bisect
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 80
D = Decimal
root = Path(sys.argv[1])
files = [('S19A/dswp-2014-2016-retagged-maor-2025.csv', '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'), ('S01/DominicaCodas.csv', '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')]
for name, expected in files:
    with (root / name).open('rb') as f:
        if hashlib.sha256(f.read()).hexdigest() != expected:
            raise ValueError('Hash mismatch: ' + name)

def iso(s):
    d, m, y = s.strip().replace('/', '-').split('-')
    return f'{int(y):04d}-{int(m):02d}-{int(d):02d}'

with (root / files[1][0]).open(encoding='utf-8-sig', newline='') as f:
    dates = {r['codaNUM2018']: iso(r['Date']) for r in csv.DictReader(f)}
tags = defaultdict(list)
with (root / files[0][0]).open(encoding='utf-8-sig', newline='') as f:
    for line, r in enumerate(csv.DictReader(f), 2):
        tags[r['Tag']].append((D(r['TsTo']), r['Focal'].strip(), r['Whale'].strip(), line, dates.get(r['codaNUM2018'])))

def any_in(xs, lo, hi, right_closed=True):
    a = bisect.bisect_right(xs, lo)
    b = bisect.bisect_right(xs, hi) if right_closed else bisect.bisect_left(xs, hi)
    return a < b

results = []
for tag, rows in tags.items():
    counts = Counter(r[4] for r in rows if r[4])
    if not counts:
        continue
    day = counts.most_common(1)[0][0]
    last = max(r[0] for r in rows)
    wearer = sorted(r[0] for r in rows if r[1] == '1.0')
    groups = defaultdict(list)
    for t, focal, role, line, _ in rows:
        if focal == '0.0':
            groups[role].append((t, line))
    others = sorted(t for group in groups.values() for t, _ in group)
    candidates = []
    for role, group in groups.items():
        group.sort()
        times = [x[0] for x in group]
        for (a0, _), (a1, line) in zip(group, group[1:]):
            p = a1 - a0
            if not D('1.5') <= p <= D('8'):
                continue
            t = a1 + p - D('.8')
            while t - D('1.2') >= a1:
                j = bisect.bisect_right(wearer, t)
                if (t + D('.8') <= last and j and D(1) <= t - wearer[j-1] <= D(30)
                    and not any_in(times, a1, t-D('1.2'))):
                    candidates.append((t, role, line))
                t -= 1
    candidates.sort()
    previous = None
    for t, role, line in candidates:
        if previous is not None and t - previous < D('.8'):
            continue
        previous = t
        early = any_in([x[0] for x in groups[role]], t-D('1.2'), t-D('.2'))
        generic = any_in(others, t-D('1.2'), t-D('.2'))
        positive = any_in(wearer, t, t+D('.8'), False)
        results.append((tag, day, early, generic and not early, positive))

def report(label, rows):
    dates = {r[1] for r in rows}
    early = [r for r in rows if r[2]]
    generic = [r for r in rows if r[3]]
    mixed = sum(len({r[2] for r in rows if r[1] == d}) == 2 for d in dates)
    print(label, 'W', len(rows), 'positives', sum(r[4] for r in rows), 'early', len(early), 'early_positives', sum(r[4] for r in early), 'generic_only', len(generic), 'generic_only_positives', sum(r[4] for r in generic), 'dates', len(dates), 'early_dates', len({r[1] for r in early}), 'mixed_dates', mixed)
report('all', results)
report('excluding_sw061b', [r for r in results if r[0] != 'sw061b'])
