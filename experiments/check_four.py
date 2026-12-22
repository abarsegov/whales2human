from pathlib import Path
import sys, importlib.util, math
from hashlib import sha256
import numpy as np
from collections import Counter, defaultdict
source, root = (Path(sys.argv[1]), Path(sys.argv[2]))
assert sha256(source.read_bytes()).hexdigest() == '55e4ba667b3152a8942836d297531bbfff9ee524f5b56d08027188aac4defd7c'
s = importlib.util.spec_from_file_location('helper', Path(__file__).with_name('check_rival.py'))
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)
rows, fs = m.read_rows(root)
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
hist = [z for z in hist if z['f'] > 4]
spec = importlib.util.spec_from_file_location('detector', source)
det = importlib.util.module_from_spec(spec)
spec.loader.exec_module(det)
det.USED = (3, 0, 4, 4)
pins = [line.split() for line in source.with_name('vertical.sha256').read_text().splitlines() if line]
wav = [root / 'S06V' / name for _, name in pins]
print('histories', len(hist), 'wav files', len(wav), flush=True)
assert len(hist) == 218 and len(wav) >= 18
pair = Counter()
byfile = defaultdict(Counter)
unique = defaultdict(set)
usage = defaultdict(Counter)
control = Counter()
support = Counter()
outcome = Counter()
for f in range(5, 19):
    subset = [z for z in hist if z['f'] == f]
    print('processing', f, len(subset), flush=True)
    assert sha256(wav[f - 1].read_bytes()).hexdigest() == pins[f - 1][0]
    a = det.clicks(det.read(wav[f - 1]))[:, [0, 2, 3, 4, 5]]
    samples = np.rint(a[:, 0] * 48000).astype(int)
    for z in subset:
        row = z['h'][-1]
        anchor = int(row[1] - (f - 1) * 60 * 48000 + round(row[5] * 48))
        pred5 = round((row[7] - row[5]) * 48)
        pred1 = round((row[3] - row[5]) * 48)
        usable = abs(row[4]) >= 0.7
        match = (np.abs(a[:, 4]) >= 0.7) & (np.abs(np.rint(a[:, 3] * 48) - pred5) <= 0.6 * 48)
        supported = match & usable & (np.abs(a[:, 2]) >= 0.7) & (np.abs(np.rint(a[:, 1] * 48) - pred1) <= 48)
        near = np.abs(samples - anchor) <= 48
        control['all'] += 1
        control['recovered'] += bool(np.any(match & near))
        control['usable'] += usable
        control['supported'] += bool(np.any(supported & near))
        flags = []
        for name, lo, hi in [('early', 0.3, 0.7), ('expected', 0.8, 1.2)]:
            window = (samples >= math.ceil(anchor + lo * z['p'])) & (samples <= math.floor(anchor + hi * z['p']))
            idx = np.flatnonzero(match & window)
            si = np.flatnonzero(supported & window)
            flags.append(bool(len(idx)))
            for i in idx:
                unique[name].add((f, int(samples[i])))
                usage[name][f, int(samples[i])] += 1
            for i in si:
                unique[name + '_supported'].add((f, int(samples[i])))
            byfile[f][name] += bool(len(idx))
            support[name] += bool(len(si))
            if usable:
                support[name + '_missing'] += bool(len(idx) and (not any((abs(a[i, 2]) >= 0.7 for i in idx))))
                support[name + '_conflict'] += bool(len(idx) and any((abs(a[i, 2]) >= 0.7 for i in idx)) and (not len(si)))
        pair[tuple(flags)] += 1
        outcome[z['y'], *flags] += 1
print('paired early, expected', dict(pair))
print('outcome', dict(outcome))
print('control', dict(control))
print('support', dict(support))
print('unique', {k: len(v) for k, v in unique.items()})
print('reuse', {k: dict(Counter(v.values())) for k, v in usage.items()})
print('files', {k: dict(v) for k, v in byfile.items()})
diffs = {k: v['expected'] - v['early'] for k, v in byfile.items()}
total = sum(diffs.values())
print('differences', diffs, 'total', total, 'omission range', (min((total - v for v in diffs.values())), max((total - v for v in diffs.values()))))
