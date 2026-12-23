"""Independent fixed-case check of PO-01 with optional recorder-grid rounding."""
import sys
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
from statistics import median, mean

PATH = Path(sys.argv[1])
assert hashlib.sha256(PATH.read_bytes()).hexdigest() == '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
rows, tags = {}, defaultdict(list)
grid = defaultdict(lambda: {120:F(0), 125:F(0)})
with PATH.open(encoding='utf8', newline='') as f:
    for line, r in enumerate(csv.DictReader(f), 2):
        n = int(r['nClicks'])
        gaps = [round(Decimal(r[f'ICI{i}'] or '0') * 10**9) for i in range(1, min(n,41))]
        if len(gaps) != n-1 or not gaps or min(gaps) <= 0: gaps = []
        pulse = []
        for i in range(1, min(n,40)+1):
            d = Decimal(r[f'IPI{i}'] or '0')
            v = F(d) if d.is_finite() and d > 0 and d != 65535 else None
            pulse.append(v)
            if v:
                for hz in (120,125): grid[r['Tag']][hz] += abs(v - F(round(v*hz),hz))
        row = {'line':line, 'tag':r['Tag'], 'start':round(Decimal(r['TsTo'])*10**9), 'gaps':gaps, 'pulse':pulse}
        rows[line] = row
        tags[r['Tag']].append(row)
if '--grid' in sys.argv[2:]:
    for tag, group in tags.items():
        hz = min(grid[tag], key=grid[tag].get)
        for r in group: r['pulse'] = [F(round(v*hz),hz) if v else None for v in r['pulse']]

def links(a, b, tol):
    edges = [(x,y) for x in tags[a] for y in tags[b] if len(x['gaps']) >= 3 and len(x['gaps']) == len(y['gaps']) and all(abs(u-v) <= tol*10**6 for u,v in zip(x['gaps'], y['gaps']))]
    left = Counter(x['line'] for x,y in edges)
    right = Counter(y['line'] for x,y in edges)
    unique = [(x,y) for x,y in edges if left[x['line']] == right[y['line']] == 1]
    return [(x,y) for x,y in unique if any(x is not u and abs(x['start']-u['start']) <= 60*10**9 and abs(y['start']-v['start']) <= 60*10**9 and abs((x['start']-u['start'])-(y['start']-v['start'])) <= 100*10**6 for u,v in unique)]

def valid_pairs(a,b, parity):
    return [(x,y) for x,y in zip(a['pulse'][parity::2],b['pulse'][parity::2]) if x is not None and y is not None]

def fmt(x): return f'{float(x):+.6f}'
cases = [(2, (2147,2435,2148,2436), (2147,2435), 'sw090a'), (2,(3553,3647,3554,3648),(3554,3648),'sw119b'), (2,(3554,3648,3555,3649),(3554,3648),'sw119b'), (1,(2687,2757,2688,2758),(2688,2758),'sw091a')]
cache = {}
for tol, transition, target, lowtag in cases:
    test = [(rows[transition[0]], rows[transition[1]]),(rows[transition[2]],rows[transition[3]])]
    key = (test[0][0]['tag'],test[0][1]['tag'],tol)
    if key not in cache: cache[key] = links(*key)
    supported = cache[key]
    assert all(any(x is a and y is b for x,y in supported) for a,b in test)
    lo = 0 if test[0][0]['tag'] == lowtag else 1
    target_pair = tuple(rows[i] for i in target)
    l,h = target_pair[lo],target_pair[1-lo]
    odd = valid_pairs(l,h,0); even = valid_pairs(l,h,1)
    assert len(odd)>=2 and len(even)>=2 and median(x for x,y in odd) < median(y for x,y in odd)
    same = median(y-x for x,y in odd)
    def err(offset): return mean(abs(y-x-offset) for x,y in even)
    exclude = set(transition)
    donors = []
    for pair in supported:
        if any(r['line'] in exclude for r in pair): continue
        dl,dh = pair[lo],pair[1-lo]
        z = valid_pairs(dl,dh,0)
        if len(z)<2: continue
        distances = [(abs(pair[0]['start']-t[0]['start']),abs(pair[1]['start']-t[1]['start'])) for t in test]
        far = all(a>60*10**9 and b>60*10**9 for a,b in distances)
        close = any(a<=60*10**9 and b<=60*10**9 for a,b in distances)
        donors.append((median(y-x for x,y in z), far, close))
    print(f'{tol}ms transition {transition} target {target} lower {lowtag} raw {fmt(err(0))} same-offset {fmt(same)} same-error {fmt(err(same))}')
    for name, subset in [('all',donors),('far',[d for d in donors if d[1]]),('close',[d for d in donors if d[2]])]:
        offset = median(d[0] for d in subset)
        print(f'  {name}: n={len(subset)} offset={fmt(offset)} held-error={fmt(err(offset))}')
