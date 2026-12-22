from pathlib import Path
import sys, importlib.util
import numpy as np
from collections import Counter
s = importlib.util.spec_from_file_location('helper', Path(__file__).with_name('check_rival.py'))
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)
rows, fs = m.read_rows(Path(sys.argv[1]))
R = m.RATE
T = m.T
D1, R1, D4, R4, D5, R5 = (m.D1, m.R1, m.D4, m.R4, m.D5, m.R5)
tracks = []
live = []
events = []
for x in rows:
    if min(abs(x[R4]), abs(x[R5])) < 0.7 or max(abs(x[D4]), abs(x[D5])) >= 18:
        continue
    live = [k for k in live if x[T] - k['last'][T] <= 25 * R]
    fit = [k for k in live if max(abs(x[D4] - k['d4']), abs(x[D5] - k['d5'])) < 0.6]
    if fit:
        k = max(fit, key=lambda a: a['last'][T])
        k['d4'] = 0.6 * k['d4'] + 0.4 * x[D4]
        k['d5'] = 0.6 * k['d5'] + 0.4 * x[D5]
        k['last'] = x
        k['rows'].append(x)
    else:
        k = dict(id=len(tracks), last=x, d4=x[D4], d5=x[D5], rows=[x])
        tracks.append(k)
        live.append(k)
    events.append((x, k['id']))
    k.setdefault('states', []).append((k['d4'], k['d5']))
print('detections accepted tracks', len(rows), len(events), len(tracks))
hist = []
for k in tracks:
    a = k['rows']
    for i in range(5, len(a)):
        h = a[i - 5:i + 1]
        f = int(h[-1][0])
        gaps = np.diff([v[T] for v in h])
        p = np.median(gaps)
        last = h[-1][T]
        dec = last + 1.6 * p
        if int(h[0][0]) != f or min(gaps) < 0.25 * R or max(gaps) > 1.5 * R or (max(abs(gaps - p)) > 0.2 * p) or (i + 1 < len(a) and a[i + 1][T] <= dec) or (last + 2.2 * p + 0.1 * R > f * 60 * R):
            continue
        outcome = int(i + 1 < len(a) and last + 1.8 * p <= a[i + 1][T] <= last + 2.2 * p)
        hist.append(dict(f=f, h=h, p=p, dec=dec, bid=k['id'], state=k['states'][i], y=outcome, regular=int(max(abs(gaps - p)) <= 0.1 * p)))
print('eligible warm test', len(hist), sum((z['f'] <= 4 for z in hist)), sum((z['f'] > 4 for z in hist)))
c = Counter()
per = {}
support = conflict = 0
for z in hist:
    h = z['h']
    f = z['f']
    p = z['p']
    last = h[-1][T]
    bid = z['bid']
    counts = Counter()
    for l, r in zip(h, h[1:]):
        dt = r[T] - l[T]
        for name, lo, hi in [('early', 0.15, 0.35), ('middle', 0.4, 0.6), ('late', 0.65, 0.85)]:
            candidates = [x for x, k in events if lo * dt <= x[T] - l[T] <= hi * dt and max(abs(x[D4] - l[D4]), abs(x[D5] - l[D5]), abs(x[D4] - r[D4]), abs(x[D5] - r[D5])) <= 0.6]
            if candidates:
                counts[name] += 1
                if f > 4 and name == 'middle':
                    measurable = [x for x in candidates if min(abs(x[R1]), abs(l[R1]), abs(r[R1])) >= 0.7]
                    if measurable:
                        if any((max(abs(x[D1] - l[D1]), abs(x[D1] - r[D1])) <= 1 for x in measurable)):
                            support += 1
                        else:
                            conflict += 1
    if f > 4:
        for name in ('early', 'middle', 'late'):
            c[name + '_gaps'] += counts[name]
            c[name + '_histories'] += counts[name] >= 3
    for name, lo, hi in [('main', 0.8, 1.2), ('control', 0.3, 0.7)]:
        candidates = []
        for x, k in events:
            if k == bid or x[0] != f or (not last + lo * p <= x[T] <= min(last + hi * p, z['dec'] - 0.1 * R)):
                continue
            if not any((q[0] == f and q[T] < x[T] and (q[T] >= x[T] - 5 * R) for q in tracks[k]['rows'])):
                continue
            candidates.append(x)
        split = any((max(abs(x[D4] - z['state'][0]), abs(x[D5] - z['state'][1])) < 0.6 for x in candidates))
        separated = not split and any((max(abs(x[D4] - h[-1][D4]), abs(x[D5] - h[-1][D5])) >= 1 for x in candidates))
        z[name] = int(separated)
        z[name + '_split'] = int(split)
        z[name + '_ch1'] = int(separated and abs(h[-1][R1]) >= 0.7 and any((abs(x[R1]) >= 0.7 and abs(x[D1] - h[-1][D1]) > 2 and (max(abs(x[D4] - h[-1][D4]), abs(x[D5] - h[-1][D5])) >= 1) for x in candidates)))
print('quality flags test', dict(c), 'channel1 support conflict', support, conflict)
for name in ('main', 'control', 'main_split', 'main_ch1'):
    scores = []
    cases = Counter()
    byfile = {}
    for z in hist:
        if z['f'] <= 4:
            continue
        prior = [q for q in hist if q['f'] < z['f']]
        base = (1 + sum((q['y'] for q in prior))) / (2 + len(prior))
        cell = [q for q in prior if q['regular'] == z['regular']]
        prob = (sum((q['y'] for q in cell)) + 5 * base) / (len(cell) + 5)
        odds = prob / (1 - prob)
        updated = 1.5 * odds / (1 + 1.5 * odds) if z[name] else prob
        gain = (prob - z['y']) ** 2 - (updated - z['y']) ** 2
        scores.append(gain)
        cases[z[name], z['y']] += 1
        byfile.setdefault(z['f'], []).append(gain)
    print(name, 'cases', dict(cases), 'baseline_brier', np.mean([((sum((q['y'] for q in hist if q['f'] < z['f'] and q['regular'] == z['regular'])) + 5 * (1 + sum((q['y'] for q in hist if q['f'] < z['f']))) / (2 + sum((q['f'] < z['f'] for q in hist)))) / (sum((q['f'] < z['f'] and q['regular'] == z['regular'] for q in hist)) + 5) - z['y']) ** 2 for z in hist if z['f'] > 4]), 'gain', np.mean(scores), 'equal_file_gain', np.mean([np.mean(v) for v in byfile.values()]))
long = [k for k in tracks if len(k['rows']) >= 25 and np.median([r[D5] for r in k['rows']]) > -10]
hit = total = 0
for k in long:
    for a, b in zip(k['rows'], k['rows'][1:]):
        dt = b[T] - a[T]
        if 0.8 * R <= dt < 1.2 * R:
            total += 1
            hit += any((a[T] + dt / 4 <= x[T] < b[T] - dt / 4 and max(abs(x[D4] - (a[D4] + b[D4]) / 2), abs(x[D5] - (a[D5] + b[D5]) / 2)) < 0.6 for x, j in events))
print('pinned long-track middle', hit, total)
