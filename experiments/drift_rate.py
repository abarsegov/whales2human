"""Exact rate of annotation error required to lose the 241 side win."""
from collections import defaultdict
from contextlib import redirect_stdout
from dataclasses import replace
from fractions import Fraction as Q
from hashlib import sha256
from io import StringIO
from itertools import product
from pathlib import Path
import runpy
import sys

import numpy as np


if not __debug__:
    raise ValueError('assertions required')
phase,parent,early,late,events = sys.argv[1:]
assert phase in ('signs','rates','all')
parent = Path(parent)/'experiments'
for name,expected in {
    'buzz-side/clock.py':'b5521ff532d90894988673e1fc50a1ab060fb585ff444f2c5a5f9d534bc878d8',
    'buzz-side/check.py':'15146bbb516bb19322f9c5a5799ed8ad0a5c7213f668eeab04e14b2afd576dc7',
    'buzz-side/score.py':'0b16ddaedc655669e0148cfb17e2caac0752423da3a6479a235b32bab28fe30b',
    'buzz-within/score.py':'56712379106c6067cdf9b1f991883dc7903d9ac17e6327a3efd2e7665c22e821',
    'buzz-direction/score.py':'94be97fc5e54218378c7e66dc8e76514d505f4cfdeccd59acbb6ecde3c70d831',
}.items():
    src = (parent/name).read_bytes().replace(b'\r\n',b'\n').rstrip()+b'\n'
    assert sha256(src).hexdigest()==expected,name
p = runpy.run_path(str(parent/'buzz-side/clock.py'))
s,pairs = p['SCORE'],p['PAIRS']


class Files:
    def __truediv__(self,file):
        return Path({'Manuscript_mtab_etab.Rd':early,'Supplementary_data.Rdata':late}[file])


def quiet(fn,*args):
    with redirect_stdout(StringIO()):
        return fn(*args)


raw = s['parent']['source']['read'](Files(),False)
starts = p['read_starts'](Path(events))
tags = raw.copy()
for k,series in starts.items():
    tags[k] = p['rebin'](raw[k],[t for _,t in series])
    x,y = raw[k].mark,tags[k].mark
    assert np.array_equal(np.isnan(x),np.isnan(y))
    assert not np.any((x==1)&(y==0))
    assert int(((x==0)&(y==1)).sum())=={'244a':140,'255b':117}.get(k,0)
train = s['design']([(names,quiet(s['windows'],raw,names)) for names in s['EARLY'].values()])
assert len(train)==1458

names = pairs['241']
check = p['CHECK']
fitting = check['samples'](tags,check['TRAIN'])
keys = check['samples'](tags,{'241':names})[0]
roster = defaultdict(list)
edge = {}
for column,k in enumerate(names,1):
    series = tags[k]
    minute_id = {int(v):i for i,v in enumerate(series.row)}
    origin = int(series.t[0])*100
    fixed = set()
    near = defaultdict(list)
    for event,t in starts[k]:
        left,r = divmod(t-origin,60000)
        if 1000<=r<59000:
            fixed.add(left)
            continue
        b = -r if r<1000 else 60000-r
        assert -1000<b<=1000
        index = left if b<=0 else left+1
        edge[event] = (k,t,event,b)
        for m in (index-1,index):
            near[m].append(event)
    for i,ids in enumerate(keys):
        used = {minute_id[ids[column]]-j for j in (0,2,3,4,5,6)}
        for m in used-fixed:
            roster[i].extend(near[m])
order = sorted(edge[e] for e in set().union(*roster.values()))
n = len(order)
assert n==21 and len(keys)==503
print('CV-01 241 windows',len(keys),'flippable',n)
parts = defaultdict(list)
for i in range(len(keys)):
    parts[tuple(j for j,(_,_,e,_) in enumerate(order) if e in roster[i])].append(i)


def modified(times):
    out = tags.copy()
    for k in names:
        # Floor in milliseconds. Integer minute edges leave bin membership intact.
        stamps = [t+int(times[e]//1) if e in times else t for e,t in starts[k]]
        out[k] = p['rebin'](tags[k],stamps)
    return out


def local(moves,rows):
    current = modified(moves)
    test = check['samples'](current,{'241':names})
    assert keys==test[0]
    y = test[2][rows]
    probs = check['forecast'](fitting,test)[0][rows,1:3,:]
    logits = np.log(probs)-np.log1p(-probs)
    single = y.sum(1)==1
    loss = np.logaddexp(0,(logits[:,:,0]-logits[:,:,1])*(1-2*y[:,0,None]))
    return int(single.sum()),float((loss[single,0]-loss[single,1]).sum())


# Each row depends only on its incident events. A global bit means
# switch that event from its original side, including all uses.
mask = np.arange(1<<n,dtype=np.uint32)
singles = np.zeros(len(mask),np.int32)
total = np.zeros(len(mask))
for involved,rows in parts.items():
    select = np.zeros(len(mask),np.uint8)
    assert len(involved)<=8
    for bit,j in enumerate(involved):
        select |= (((mask>>j)&1)<<bit).astype(np.uint8)
    table = []
    for code in range(1<<len(involved)):
        edits = {}
        for bit,j in enumerate(involved):
            k,t,e,b = order[j]
            if (code>>bit)&1:
                edits[e] = 1000 if b>0 else -1000
        table.append(local(edits,rows))
    singles += np.asarray([s for s,g in table],int)[select]
    total += np.asarray([g for s,g in table])[select]
assert singles.min()>=20
gain = total/singles
bad = mask[gain<=0].tolist()
least = min(m.bit_count() for m in bad)
assert len(bad)==3190 and least==7
assert min(abs(gain))>1e-10
assert abs(gain[0]-.009393173)<1e-9
print('assignments',len(mask),'nonpositive',len(bad),'min switches',least)
print('singles',singles.min(),singles.max(),'min/max gain %.9f %.9f'%(gain.min(),gain.max()),
      'nearest to zero %.12g'%min(abs(gain)),flush=True)
if phase=='signs':
    sys.exit(0)

def intervals(m):
    bounds = {k:[] for k in names}
    for j,(k,t,e,b) in enumerate(order):
        later = (b<=0) != bool((m>>j)&1)
        bounds[k].append((t,b,later))
    return bounds


def requirement(rows):
    # A lower bound at i and a strict upper bound at j require
    # K*abs(time_i-time_j) > b_i-b_j for every such pair.
    rates = [Q(0)]
    up,down = True,True
    for ti,bi,li in rows:
        if not li:
            continue
        for tj,bj,lj in rows:
            if lj or bi<bj:
                continue
            if ti==tj:
                raise ValueError('coincident incompatible observations')
            rates.append(Q(bi-bj,abs(ti-tj)))
            if ti<=tj:
                up = False
            if ti>=tj:
                down = False
    return max(rates),up,down


def possible(rows,k):
    # Independent forward reachability of an interval. Endpoints scaled
    # by k's denominator use integer arithmetic. Only the right can be open.
    unit = k.denominator
    last = rows[0][0]
    lo,hi,strict = -1000*unit,1000*unit,False
    for t,b,later in rows:
        step = (t-last)*k.numerator
        last = t
        lo,hi = max(-1000*unit,lo-step),hi+step
        if hi>1000*unit:
            hi,strict = 1000*unit,False
        if later:
            lo = max(lo,b*unit)
        elif hi>=b*unit:
            hi,strict = b*unit,True
        if lo>hi or (lo==hi and strict):
            return False
    return True


def ceiling(rate):
    return Q((rate*1000000).__floor__()+1,1000000)


curves,monotone = [],[]
for m in bad:
    bounds = intervals(m)
    rates = [requirement(rows) for rows in bounds.values()]
    if all(up or down for r,up,down in rates):
        monotone.append(m)
    rate = max(x[0] for x in rates)
    assert rate>0
    assert not all(possible(rows,rate) for rows in bounds.values())
    assert all(possible(rows,ceiling(rate)) for rows in bounds.values())
    curves.append((rate,m))
best,selected = min(curves)
kappa = ceiling(best)
print('CV-02 monotone loses',len(monotone),'of',len(bad))
print('infimum rate',str(best),'%.9f ppm'%(1e6*best),'not attained',
      'minimizers',sum(k==best for k,m in curves))
print('witness ppm',int(1000000*kappa),'switches',selected.bit_count(),
      'pair gain %.9f'%gain[selected])
print('forward interval checks PASS',len(curves))
if phase=='rates':
    sys.exit(0)

def witness(m,monotonic=False):
    shifts = {}
    maxslope = Q(0)
    for k,constraints in intervals(m).items():
        lows = [(t,b) for t,b,later in constraints if later]
        if not monotonic:
            def value(t):
                return max([Q(-1000)]+[b-kappa*abs(t-i) for i,b in lows])
            maxslope = kappa
        else:
            _,up,down = requirement(constraints)
            assert up or down
            labels = {}
            for t,b,later in constraints:
                labels[t] = max([-1000]+[v for i,v in lows if (i<=t if up else i>=t)])
            times = sorted(labels)
            for t,u in zip(times,times[1:]):
                maxslope = max(maxslope,Q(abs(labels[t]-labels[u]),u-t))

            def value(t):
                if t<=times[0] or t>=times[-1]:
                    return Q(labels[times[0] if t<=times[0] else times[-1]])
                for i,j in zip(times,times[1:]):
                    if i<=t<=j:
                        return labels[i]+Q((labels[j]-labels[i])*(t-i),j-i)
                raise ValueError

        assert all((value(t)>=b)==later for t,b,later in constraints)
        previous = None
        count = 0
        for e,t in sorted(starts[k],key=lambda x:x[1]):
            v = value(t)
            assert abs(v)<=1000
            if previous is not None:
                t0,v0 = previous
                assert abs(v-v0)<=maxslope*(t-t0)
                assert (t+v>t0+v0)==(t>t0)
            previous = t,v
            shifts[e] = v
            origin = int(tags[k].t[0])*100
            position = (t+v-origin)//60000
            assert position==(t+(v//1)-origin)//60000
            count += position!=(t-origin)//60000
        print(k,'all changed bins',count)
    assert maxslope<1
    trial = modified(shifts)
    ref = p['evaluate'](trial,'241',train,np.random.default_rng(241))
    assert abs(ref[1]-gain[m])<=1e-10
    p['direct']('monotone' if monotonic else 'variable',trial,train,'RETIRE')


print('CV-03 continuous bounded error, replay of all gates')
witness(selected)
if monotone:
    witness(min(monotone),True)
print('order, masks and both scorers PASS')
