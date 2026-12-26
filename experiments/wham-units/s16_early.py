import csv
import math
import statistics
from pathlib import Path

root = Path(__file__).resolve().parent

def load(n, expected, keys):
    with (root / f's{n}-table.csv').open(newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    if len(rows) != expected or len({tuple(r[k] for k in keys) for r in rows}) != expected:
        raise ValueError(f'S{n}: missing or duplicate rows')
    return rows

def number(r, key):
    x = float(r[key])
    if not math.isfinite(x):
        raise ValueError(f'nonfinite {key}')
    return x

s4 = load(4, 48, ('family', 'component'))
s5 = load(5, 144, ('method', 'component'))
s6 = load(6, 560, ('draw', 'family', 'method'))
s7 = load(7, 336, ('pair', 'query', 'library', 'family', 'method'))
s9 = load(9, 1152, ('draw', 'arm', 'mode', 'view', 'family'))

def select(rows, **kw):
    return [r for r in rows if all(r[k] == v for k, v in kw.items())]

a = select(s4, family='switched')
if {int(r['component']) for r in a} != set(range(16)): raise ValueError('S4 coverage')
print('S4 switched: median Q gain %.2f%%, votes %d/16' % (100*statistics.median(number(r,'Q_gain') for r in a), sum(int(r['Q_vote']) for r in a)))
a = select(s5, method='H_time')
if {int(r['component']) for r in a} != set(range(16)): raise ValueError('S5 coverage')
print('S5 H_time: switched called smooth %d/16; randomized called switched %d/16' % (sum(r['pred_switched']=='1' for r in a),sum(r['pred_randomized']=='0' for r in a)))
a = [r for r in s6 if r['family'] in ('five','eight') and r['method'] in ('H_time','H_decode','direct')]
if len(a)!=96 or {int(r['draw']) for r in a} != set(range(8,24)): raise ValueError('S6 coverage')
print('S6 grids: H_time %d/32, H_decode %d/32, direct %d/32 correct' % tuple(sum(r['call']==('5' if r['family']=='five' else '8') for r in a if r['method']==m) for m in ('H_time','H_decode','direct')))
families={'five','eight','hold','diffusion','jitter'}
a=[r for r in s7 if r['family'] in families and r['method'] in ('H','P')]
if len(a)!=160 or {int(r['pair']) for r in a} != set(range(8)): raise ValueError('S7 coverage')
print('S7 shape rank: H %.2f%%, P %.2f%% (8 pairs)' % tuple(100*statistics.mean(number(r,'rank') for r in a if r['method']==m) for m in ('H','P')))
a=select(s9,arm='H',mode='shape',view='receiver')
if len(a)!=48 or {int(r['draw']) for r in a} != set(range(16)): raise ValueError('S9 coverage')
print('S9 H receiver copy: %.2f%% across 16 draws, 3 families' % (100*statistics.mean(number(r,'copy') for r in a)))

