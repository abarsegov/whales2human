"""Intersect monotonicity and rate, then check the cost in concordant flags."""
from contextlib import redirect_stdout
from fractions import Fraction as Q
from io import StringIO
from pathlib import Path
import runpy
import sys
import numpy as np


if not __debug__:
    raise ValueError('enable assertions')
stage = sys.argv[1]
assert stage in ('joint','cost','all')
sys.argv[1] = 'all'
with redirect_stdout(StringIO()):
    cv = runpy.run_path(str(Path(__file__).with_name('drift_rate.py')))
assert len(cv['bad'])==3190 and cv['best']==Q(37,464437)
p,raw,tags = (cv[k] for k in ('p','raw','tags'))
names,starts,order = (cv[k] for k in ('names','starts','order'))
rate = Q(80,1000000)


def passable(rows,k,up):
    lo,hi,strict = -1000*k.denominator,1000*k.denominator,False
    prev = rows[0][0]
    for t,b,later in rows:
        delta = (t-prev)*k.numerator
        prev = t
        if up:
            hi += delta
            if hi>1000*k.denominator:
                hi,strict = 1000*k.denominator,False
        else:
            lo = max(-1000*k.denominator,lo-delta)
        edge = b*k.denominator
        if later:
            lo = max(lo,edge)
        elif hi>=edge:
            hi,strict = edge,True
        if lo>hi or (strict and lo==hi):
            return False
    return True


def directions(m,k):
    flags = []
    for rows in cv['intervals'](m).values():
        both = [d for d in (True,False) if passable(rows,k,d)]
        if not both:
            return
        flags.append(both[0])
    return flags


print('CX-01 monotone rate intersection')
shifts = {}
for k in (cv['best'],rate):
    permitted = [m for m in cv['bad'] if directions(m,k)]
    print('ppm %.9f'%(k*1000000),'feasible losing masks',len(permitted))
    if k==cv['best']:
        assert not permitted
if permitted:
    selected = min(permitted)
    assert selected in cv['monotone']
    directions_chosen = directions(selected,rate)
    for (k,rows),up in zip(cv['intervals'](selected).items(),directions_chosen):
        def error(t):
            return max([Q(-1000)]+[b-rate*max(0,(u-t) if up else (t-u))
                                   for u,b,later in rows if later])
        assert all((error(t)>=b)==later for t,b,later in rows)
        prev = None
        for e,t in sorted(starts[k],key=lambda x:x[1]):
            value = error(t)
            shifts[e] = value
            assert abs(value)<=1000
            if prev is not None:
                t0,v0 = prev
                assert ((value-v0) if up else (v0-value))>=0
                assert abs(value-v0)<=rate*(t-t0)
                assert (t+value>t0+v0)==(t>t0)
            prev = t,value
        print(k,'nondecreasing' if up else 'nonincreasing')
    joint = cv['modified'](shifts)
    p['direct']('joint',joint,cv['train'],'RETIRE')
    print('relevant switches',selected.bit_count(),'order PASS')
if stage=='joint':
    sys.exit(0)

masks = np.asarray(cv['bad'],dtype=np.int64)
changed = np.zeros(len(masks),int)
total = 0
used = {}
for column,k in enumerate(names,1):
    origin = int(tags[k].t[0])*100
    row_id = {int(row):j for j,row in enumerate(tags[k].row)}
    targets = np.array([row_id[key[column]] for key in cv['keys']])
    take = np.unique(targets[:,None]-[0,2,3,4,5,6])
    used[k] = take
    reference = raw[k].mark[take]
    assert np.array_equal(reference,tags[k].mark[take]) and np.isfinite(reference).all()
    base = np.zeros(len(tags[k].t),np.int16)
    for e,t in starts[k]:
        minute = (t-origin)//60000
        if 0<=minute<len(base):
            base[minute] += 1
    np.testing.assert_array_equal(base[take]>0,reference)
    total += len(take)
    values = np.tile(base,(len(masks),1))
    for bit,(name,t,e,b) in enumerate(order):
        if name!=k:
            continue
        minute = (t-origin)//60000
        other = minute+(1 if b>0 else -1)
        move = ((masks>>bit)&1).astype(bool)
        if 0<=minute<len(base):
            values[move,minute] -= 1
        if 0<=other<len(base):
            values[move,other] += 1
    assert np.all(values>=0)
    changed += ((values[:,take]>0)!=reference).sum(axis=1)
    print(k,'concordant used minutes',len(take),'positive',int(reference.sum()))


def verify(m,scenario=None):
    if scenario is None:
        edits = {e:1000 if b>0 else -1000
                 for bit,(k,t,e,b) in enumerate(order) if (m>>bit)&1}
        scenario = cv['modified'](edits)
    difference = [int((scenario[k].mark[used[k]]!=raw[k].mark[used[k]]).sum())
                  for k in names]
    assert sum(difference)==changed[cv['bad'].index(m)]
    return difference


print('CX-02 distinct used tag-minutes',total,'min changed',int(changed.min()),
      'minimizers',int((changed==changed.min()).sum()),'maximum',int(changed.max()))
least = int(masks[changed.argmin()])
print('first minimum per tag',*verify(least))
if permitted:
    print('joint witness per tag',*verify(selected,joint))
print('independent flag recount PASS')
