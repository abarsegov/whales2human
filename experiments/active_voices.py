"""AV. Separate the most recent companion from other clock contributions."""
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import sha256
from math import fsum
from pathlib import Path
import runpy
import sys
import numpy as np

if not __debug__:
    raise RuntimeError('Enable assertions')
stage, source, data = sys.argv[1:]
root = Path(source)
pins = {
    'after-overlap/score.py': 'fd3d285f5c71c84e951797786c40df54595b5f83b3fb886c01f75354d6808333',
    'after-overlap/inputs.sha256': '3b38b39570f013b8859c09ef14fba72fb5f8eed44ace7448c7f7cabd90f97627',
    'first-slot/forecast.py': 'edfbc27d6257eec3672ca0a76f601b8a7d850fcdbc4abcd70ed6e2d62f0247cf',
    'occupied-roles/compare.py': '162e2d034c39f90d6e7ad12ab96e9621c0469acab1d75d072b8074905802c34b',
    'occupied-roles/geometry.py': 'adaed1d21a5df393e200f25cf7dddde3eb90c55402b7e3135d5940fc237d2d57'}
for path, digest in pins.items():
    assert sha256((root / path).read_bytes()).hexdigest() == digest, path
parent = runpy.run_path(str(root/'occupied-roles/compare.py'))
geo = parent['geo']
api, study = parent['inputs'](Path(data), root/'first-slot/forecast.py')
assert len(study.all) == 846 and len(study.cases) == 806
assert [(len(v),sum(k.y for k in v)) for v in
        ([k for k in study.cases if k.cue == j] for j in [1,0])] == [(262,98),(544,323)]


@dataclass
class Slot:
    joined: int
    day: str
    outcome: tuple
    top: tuple
    n: int
    parts: list
    total: tuple


def components(k, clock, lo, hi):
    # W, most recent C (including ties), older C, newcomer, all C from last second.
    now = k.t+1
    voices = []
    for series in k.home.voices.values():
        prior = [u for u in series if u.t <= now]
        if not prior or prior[-1].focal is None or now-prior[-1].t > 30:
            continue
        v = prior[-1]
        side = 1-v.focal
        voices.append((side, now-v.t, clock.curve(side,v.prev,v.recent)))
    assert len(k.run) == len(voices)
    ages = [age for side,age,_ in voices if side]
    assert len(voices) == 1+len(ages) and len(ages)
    if k.cue:
        assert min(ages) <= 1
    boundaries = {lo,hi}
    for _,age,_ in voices:
        for b in range(int(4*(age+lo))+1, min(120,int(4*(age+hi)))+1):
            x = D(b)/4-age
            if lo < x < hi:
                boundaries.add(x)
    cuts = sorted(boundaries)
    parts = []
    for l,r in zip(cuts,cuts[1:]):
        mid = (l+r)/2
        block = [0.,0.,0.,clock.newcomer,0.]
        for side,age,curve in voices:
            rate = curve[min(120,int(4*(age+mid)))]
            dest = 0 if not side else (1 if age == min(ages) else 2)
            block[dest] += rate
            if side and age <= 1:
                block[4] += rate
        parts.append((float(r-l),tuple(block)))
    total = tuple(fsum(dt*rate[j] for dt,rate in parts) for j in range(5))
    w,c = api['integrated'](k,clock,np.array([float(lo),float(hi)]))[:,0]
    assert max(abs(w-total[0]),abs(c-fsum(total[1:4]))) < 1e-8
    return len(ages), parts, total


def collect(width=.25, omit=None, adjacent=False):
    out = []
    for k in study.cases:
        if k.date == omit:
            continue
        remove = {k.date}
        if omit:
            remove.add(omit)
        if adjacent:
            # Parent roster has only one contiguous same-year pair.
            if k.date in ('090','091'):
                remove.update(['090','091'])
        clock = study.clocks(*sorted(remove))
        lo,hi,obs,top = parent['counts'](k,width,False)
        assert obs == api['actual'](k,width,False)[:2]
        n,parts,total = components(k, clock, lo, hi)
        out.append(Slot(k.cue,k.date,obs,top,n,parts,total))
    return out


def group(rows, joined=1):
    return [s for s in rows if s.joined == joined]


def totals(rows):
    return [[sum(getattr(s,name)[i] for s in rows) for i in (0,1)] for name in ('outcome','top')]


def original(rows):
    lo,hi = totals(rows)
    polys = [geo['region'](s.total[0],fsum(s.total[1:4])) for s in rows]
    return geo['separation'](polys,lo,hi)[0]


rows = collect()
j,p = group(rows),group(rows,0)
assert totals(j) == [[182,120],[186,126]] and totals(p) == [[245,342],[252,357]]
assert abs(original(j)-15.75006688) < 1e-5 and original(p) < 1e-5
if stage in ('reproduce','all'):
    print('AV-01 hashes and integrations verified. 846 anchors, 806 resolved, 98/323 C first')
    for name,pop in [('joined',j),('plain',p)]:
        print(name,len(pop), 'W C and edge maxima', *totals(pop),
              'gap',f'{original(pop):.8f}')
if stage == 'reproduce':
    sys.exit()

def limits(v, option, floor=0.):
    w,latest,other,new,lastsecond = v
    all_c = fsum([latest,other,new])
    lower = dict(full=all_c, optional_old=latest+new, optional_new=latest+other,
                 optional_both=latest, keep_second=max(lastsecond,latest))[option]
    assert 0 <= lower <= all_c+1e-10
    return w+floor, min(lower,all_c)+floor, all_c+floor


def program(pop, option):
    return [(*limits(s.total,option),s.outcome,s.top) for s in pop]


def gap(pop, option='optional_both', variable=False, floor=0.):
    polys = []
    for s in pop:
        pairs = []
        parts = s.parts if variable else [(1.,s.total)]
        for dt, v in parts:
            w,low,high = limits(v,option,floor)
            if max(w,high)>0:
                pairs.extend([(w,low),(w,high)])
        if not pairs:
            raise ValueError('Both hazards absent in an occupied slot')
        polys.append(geo['varying'](pairs))
    return geo['separation'](polys,*totals(pop))[0]


options = ['full','optional_old','optional_new','optional_both','keep_second']


def decompose():
    print('AV-02 n, one C label, zero W, W observed at zero W')
    print('distances in counts:', *options)
    for name,pop in [('joined',j),('plain',p)]:
        one = [s for s in pop if s.n == 1]
        print(name,len(pop),len(one),sum(s.total[0]==0 for s in pop),
              sum(s.outcome[0] for s in pop if s.total[0]==0))
        values = [gap(pop,o) for o in options]
        assert abs(values[0]-original(pop))<1e-5
        assert values[3] <= min(values[1],values[2],values[4])+1e-6
        print('  gaps', *(f'{x:.7f}' for x in values))
        if one:
            print('  one C only, full and optional', *(f'{gap(one,o):.7f}' for o in
                                                       ('full','optional_both')))


if stage in ('decompose','all'):
    decompose()
if stage == 'decompose':
    sys.exit()

def line(text,pop,var=False,add=0.):
    print(text, len(pop),*(f'{gap(pop,o,var,add):.7f}' for o in ('full','optional_both')))


def challenges():
    print('AV-03 joined n baseline and optional both')
    for left in study.dates:
        line('omit '+left,group(collect(omit=left)))
    line('exclude adjacent',group(collect(adjacent=True)))
    line('within-slot',j,True)
    line('within-slot plus .001/s',j,True,.001)
    line('nonzero W', [s for s in j if s.total[0] > 0])
    line('one second',group(collect(width=1)))


if stage in ('challenge','all'):
    challenges()
if stage == 'challenge':
    sys.exit()

def verify():
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from av_lp import verify as linear
    for w,lo,hi,y,cost in [(0.,0.,1.,(1,0),1.), (1.,0.,1.,(1,0),0.),
                           (1.,1.,1.,(1,0),.5), (1.,1.,1.,(1,1),0.),
                           (0.,1.,1.,(0,1),0.)]:
        linear([(w,lo,hi,y,y)],cost)
        g = geo['varying']([(w,lo),(w,hi)])
        assert abs(geo['separation']([g],y,y)[0]-cost)<1e-5
    errors = []
    for pop in (j,p):
        for subset,opts in [(pop,options),([s for s in pop if s.n == 1],['full','optional_both'])]:
            for o in opts:
                expected = gap(subset,o)
                actual = linear(program(subset,o),expected)
                errors.append(abs(expected-actual))
    print('AV-04 verified 5 synthetic corners and',len(errors),
          'field programs, max discrepancy below 0.00001')
    assert max(errors)<1e-5


if stage in ('verify','all'):
    verify()
assert stage in ('reproduce','decompose','challenge','verify','all')
