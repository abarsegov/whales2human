"""OO-06. Independent row lookup on May role labels, aggregate output only."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations
from pathlib import Path
import runpy
import sys

base = Path(__file__).resolve().parent
sys.argv[1] = 'baseline'
with redirect_stdout(StringIO()):
    audit = runpy.run_path(str(base / 'overlap_offset.py'))
import xlrd
sys.path.insert(0, str(base))
from oo_verify import recount

def worksheet(path):
    wb = xlrd.open_workbook(str(path))
    sheet = wb.sheet_by_name('Sheet1')
    assert sheet.cell_value(0,1).strip() == 'Focal'
    assert sheet.cell_value(0,3).strip() == 'IPI [ms]'
    out = {}
    for i in range(1, sheet.nrows):
        fields = [sheet.cell_value(i,j) for j in range(sheet.ncols)]
        t = sorted(float(v) for v in fields[4:] if v != '')
        if len(t) < 2 or fields[1] == '':
            continue
        assert fields[1] in (0,1,'0','1')
        try:
            ipi = float(fields[3])
        except (TypeError, ValueError):
            ipi = None
        out[i] = (int(fields[1]), t, ipi)
    return out


def min_gap(x, y):
    return min(abs(i-j) for i in x for j in y)


def usable(x, y, z):
    return sum(min(abs(i-j) for j in y+z) >= .005 for i in x)


all_rows = 0
groups, found = Counter(), []
for k, v in audit['panel']['may'].items():
    raw = worksheet(audit['may'] / 'S04' / (k+'.xls'))
    row = list(raw)
    assert len(row) == len(v)
    for i, r in enumerate(row):
        assert str(raw[r][0]) == v[i]['voice'] and raw[r][1] == v[i]['clicks'].tolist()
    order = sorted(raw, key=lambda i: (raw[i][1][0],raw[i][1][-1]))
    all_rows += len(raw)
    for j, prev, x, y, touch, aba in recount(v, {'0':0., '1':0.}):
        if not (touch and aba):
            continue
        pos = order.index(row[j])
        assert pos >= 2
        ii, jj, kk = order[pos-2:pos+1]
        assert jj == row[prev]
        (u,a,i0), (w,b,_), (z,c,i1) = [raw[h] for h in (ii,jj,kk)]
        assert u == z != w
        assert (a[0] < b[0] < c[0]) and x == (a[-1] > b[0]) and y == (b[-1] > c[0])
        same = a[-1] > c[0]
        groups[x,y] += 1
        groups[x,y,'same'] += int(same)
        if x and y:
            both = i0 is not None and i1 is not None and i0 > 0 and i1 > 0
            found.append(dict(unit=k, rows={(k,r) for r in (ii,jj,kk)}, role=u,
                              nested=a[-1] >= c[-1], interleaved=c[0] < a[-1] < c[-1],
                              aa=min_gap(a,c), adjacent=min(min_gap(a,b), min_gap(b,c)),
                              separate=min(usable(a,b,c), usable(c,a,b)) >= 3, both=both,
                              differing=both and abs(i0-i1) > .2))
assert groups[1,0] + groups[1,1] == 34 and len(found) == 3
print('OO-06 rows matched', all_rows)
print('first, next, touching ABA, with A-A overlap')
for x in (1,0):
    for y in (1,0):
        print(x, y, groups[x,y], groups[x,y,'same'])
print('repeats by A focal=0/1', *(sum(t['role']==i for t in found) for i in (0,1)))
print('units and count', sorted(Counter(t['unit'] for t in found).items()))
print('pairs of repeats sharing any row, distinct rows',
      sum(bool(a['rows'] & b['rows']) for a,b in combinations(found,2)),
      len(set.union(*(t['rows'] for t in found))))
for key in ['nested', 'interleaved', 'separate', 'both', 'differing']:
    print(key, sum(int(t[key]) for t in found))
for key in ['aa','adjacent']:
    print(key, 'below 1/5 ms', *(sum(t[key] < cutoff for t in found) for cutoff in (.001,.005)))
