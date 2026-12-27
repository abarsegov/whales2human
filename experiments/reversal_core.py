"""Post-run independent scalar retention check for the fixed population."""
from contextlib import redirect_stdout
from fractions import Fraction
import io
from pathlib import Path
import runpy
import sys

import numpy as np

mod = runpy.run_path(str(Path(__file__).with_name('reversal_range.py')))
rt = mod['rt']
marks, depth = mod['inputs'](*map(Path, sys.argv[2:]))
with redirect_stdout(io.StringIO()):
    nominal = rt.sample(marks, depth, 0, False)

# Intersect by starting from nominal membership. All receiver-side conditions
# are invariant. Reuse the two scalar train and veto functions from T-3329.
fixed = []
for (b, t), (base, now, old, brake, moving, y) in nominal.items():
    a, = [u for u in marks if u != b and u[:3] == b[:3]]
    k = rt.sensor(b, 100*t, True)//10
    p = depth[b]
    assert np.isfinite(p[k-81:k+6]).all()
    own = rt.rhythm(marks[b], t*rt.NS)[1]
    direction = 1 if p[k-300] > p[k-600] else -1
    totals = []
    for cs in range(-200, 201):
        u = t*100+(rt.OFFSET[b[:3]]+cs)*(1 if b > a else -1)
        if rt.sensor(a, u, False) is None:
            break
        first = rt.rhythm(marks[a], u*10**7)
        prior = rt.rhythm(marks[a], (u-12000)*10**7)
        if first is None or prior is None or rt.shared(own, first[1]):
            break
        j = k-1-((-int(first[1][-1]))//10**8)
        open_gate = direction*(p[j]-p[j-10]) >= 0
        error = round(base*100)-100*y
        loss = (error+int(open_gate)*15*int(first[0]))**2
        stale = (error+int(open_gate)*15*int(prior[0]))**2
        totals.append([int(first[0]), y, error**2-loss, stale-loss])
    else:
        fixed.append((b[:3], totals))

print('nominal', len(nominal), 'retained at every shift', len(fixed))
assert len(fixed) == 674
days = {}
for d in rt.OFFSET:
    arrays = [rows for day, rows in fixed if day == d]
    days[d] = len(arrays), np.sum(arrays, axis=0)
print('retained by day', [(d, n) for d, (n, _) in days.items()])
supported = 0
good = []
for i in range(401):
    if not all(5 <= s[i, 0] <= n-5 and 0 < s[i, 1] < n for n, s in days.values()):
        continue
    supported += 1
    margins = []
    for omit in (None, *days):
        included = [v for d, v in days.items() if d != omit]
        for q in (2, 3):
            margins.append(sum(Fraction(int(s[i, q]), 10000*n) for n, s in included)/len(included))
    if min(margins) > 0:
        good.append(i-200)
    if 103 <= i-200 <= 106:
        print('cs %d full B %.10f stale %.10f worst %.10f' % (
            i-200, *margins[:2], min(margins)))
print('supported', supported, 'passes', good)
assert (supported, good) == (256, [104, 105])
