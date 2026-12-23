import csv, importlib.util, sys
from pathlib import Path
from collections import Counter
import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('edge', HERE / 'click-edge/score.py')
edge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(edge)
sc, U = edge.sc, edge.U
root = Path(sys.argv[1])
rows, days, bad = sc.load(root)
sc.add_roles(root, rows)
waits, ctx = sc.intervals(rows, days, bad, sc.wearer)
assert len(waits) == 1002
with sc.wj.checked(root, 'deployments.csv', {'deployments.csv': edge.WEAR}).open() as f:
    bounds = {'sw'+r['tag'][-4:]: ((int(r['on_whale_s'])+90)*U, (int(r['off_whale_s'])-30)*U) for r in csv.DictReader(f)}
index = {r['line']: r for r in rows}
counts = {k: Counter() for k in ('primary','sensitivity')}
dates = {k: Counter() for k in counts}
short = 0
changes = Counter()
origins = Counter()
rounded_counts = Counter()
for tag in sorted({w['tag'] for w in waits} - edge.SKIP):
    rate, p, a, pitch = edge.sensor(root, tag)
    lo, hi = bounds[tag]
    # Match a floating boundary back to its unique source tick within a nanosecond.
    # Censoring and stops in #1336 use row starts, last clicks, ends or the 60 s cap.
    endpoints = {r[k] for r in ctx[tag]['group'] for k in ('start','last','end') if r[k] is not None}
    def recover(x, origin):
        choices = [p for p in endpoints | {origin + 60*U} if abs(p/U-x)<1e-9]
        assert len(choices)==1,(tag,origin,x,choices)
        return choices[0]
    marks = [(r['start'], r['clicks'][1]) for r in ctx[tag]['group'] if r['focal'] == 0 and len(r['clicks']) >= 2]
    for w in (v for v in waits if v['tag'] == tag):
        E = index[w['line']]['end']
        approx_limit = round(w['limit'] * U)
        approx_stop = round(w['stop'] * U)
        limit,stop = recover(w['limit'],E),recover(w['stop'],E)
        for C in range(E + 3*U//10, max(stop,approx_stop), 3*U//10):
            horizon = C + 6*U//10
            base = (4*rate*C - 1)//(2*U)
            idx = (base - np.arange(21)*(rate//5))//4
            if horizon > hi or idx[-1] < 0 or idx[0] >= len(a) or int(idx[-1])*2*U < lo*rate or not np.isfinite(a[idx]).all():
                continue
            target = w['event'] and C + 3*U//10 < stop <= horizon
            q = any(C-U <= start < C and second < C for start, second in marks)
            old = C<approx_stop and horizon<=approx_limit
            new = C<stop and horizon<=limit
            rounded_counts['primary'] += old
            rounded_counts['Q'] += old and q
            if old!=new:
                key = ('gained' if new else 'lost',
                       'cap' if limit==E+60*U else 'annotation',
                       'exact horizon' if horizon==limit else 'other',q)
                changes[key] += 1
                origins[tag,w['line']] += 1
            if C>=stop:
                continue
            primary = horizon <= limit
            sensitivity = primary or (w['event'] and stop <= horizon)
            if not primary:
                short += 1
            for label, use in [('primary',primary), ('sensitivity',sensitivity)]:
                if use:
                    counts[label]['bins'] += 1
                    counts[label]['targets'] += int(target)
                    counts[label]['Q bins'] += int(q)
                    counts[label]['Q targets'] += int(q and target)
                    if q and target:
                        dates[label][w['date']] += 1
print('waits',len(waits),'short-limit eligible bins',short)
for label in counts:
    print(label, dict(counts[label]), 'Q target dates',len(dates[label]), dict(sorted(dates[label].items())))
print('floating round-trip',dict(rounded_counts))
print('changed primary windows',dict(changes),dict(origins))
