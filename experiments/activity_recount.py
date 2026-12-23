from pathlib import Path
from collections import defaultdict
from itertools import product
import sys
import numpy as np

from activity_history import declarations
scope = declarations()
fit, train, split, predict = (scope[x] for x in ('fit', 'train', 'split', 'predict'))
symbols = scope['symbols']

def forecasts(model, seq, masked=False):
    T, p = model
    a = np.full(len(T), 1 / len(T))
    out = []
    for row in seq[:-1]:
        e = np.where(row[0], p[:, 0], 1 - p[:, 0])
        if not masked:
            e *= np.where(row[1], p[:, 1], 1 - p[:, 1])
        a *= e
        a /= a.sum()
        a = a @ T
        out.append(a @ p[:, 0])
    return np.array(out[1:])

def exhaustive(model, prefix, masked):
    T, p = model
    num = den = 0.
    for path in product(range(len(T)), repeat=len(prefix)):
        w = 1 / len(T)
        for j, (state, row) in enumerate(zip(path, prefix)):
            if j:
                w *= T[path[j-1], state]
            w *= p[state, 0] if row[0] else 1-p[state, 0]
            if not masked:
                w *= p[state, 1] if row[1] else 1-p[state, 1]
        den += w
        num += w * (T[state] @ p[:, 0])
    return num / den

rows = list(scope['segments']('main'))
cache = {}
days = defaultdict(list)
checks = []
first = True
for dt in sorted({r[0] for r in rows}):
    key = dt if dt.year < 2018 else 'may'
    if key not in cache:
        tr = [r for r in rows if split(r[0], dt)]
        _, sep, *_ = train(tr)
        T = np.kron(sep[0][0], sep[1][0])
        p = np.array([[sep[0][1][i, 0], sep[1][1][j, 0]] for i, j in symbols])
        independent = (T, p)
        cache[key] = fit([r[2] for r in tr], independent), independent
    model, independent = cache[key]
    for d, name, bits, codes, _ in rows:
        if d != dt:
            continue
        full = forecasts(model, bits)
        mask = forecasts(model, bits, True)
        parent = predict(model, bits) @ symbols[:, 0]
        checks.append((np.max(np.abs(full-parent)), np.max(np.abs(forecasts(independent,bits)-forecasts(independent,bits,True)))))
        if first:
            prefix = bits[:min(4,len(bits)-1)]
            for hidden in (False,True):
                got = forecasts(model, np.vstack([prefix, [0,0]]), hidden)[-1]
                print('exhaustive', hidden, len(prefix), abs(got-exhaustive(model,prefix,hidden)))
            first = False
        y = bits[2:, 0]
        lf = -np.log(np.where(y, full, 1-full))
        lm = -np.log(np.where(y, mask, 1-mask))
        joint = predict(model,bits)
        lj = -np.log(joint[np.arange(len(y)),codes[2:]])
        days[dt].extend(zip(lf,lm,lj))
for dt, values in sorted(days.items()):
    a = np.array(values)
    print('day', dt, len(a), *a.mean(axis=0), 'gain', (a[:,1]-a[:,0]).mean())
for may in (False,True):
    subset = [np.array(v).mean(0) for d,v in sorted(days.items()) if (d.year == 2018) == may]
    gains = np.array([x[1]-x[0] for x in subset])
    print('panel', may, 'dates', len(gains), 'bins', sum(len(v) for d,v in days.items() if (d.year==2018)==may), 'gain', gains.mean(), 'wins', sum(gains>0), 'joint', np.mean(subset,axis=0)[2])
print('max_filter_and_product_error', *np.max(checks,axis=0))
