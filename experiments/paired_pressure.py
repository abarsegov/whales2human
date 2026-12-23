"""TP-01. python -I paired_pressure.py DATA_ROOT"""
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal
from hashlib import sha256
from itertools import combinations, product
from math import ceil, floor, log, log1p, isfinite
from pathlib import Path
from statistics import median
from typing import NamedTuple
import csv
import sys
import numpy as np
from scipy.io import loadmat

S19 = 'S19A/dswp-2014-2016-retagged-maor-2025.csv'
PINS = {
    S19: '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'deployments.csv': 'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee',
    'S06/sw15_090aprh10.mat': '3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371',
    'S06/sw15_090bprh10.mat': '277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8',
}
PAIRS = [(2058,2343,16),(2136,2421,10),(2217,2504,12)]


class Mark(NamedTuple):
    row: int
    tag: str
    time: float
    end: float
    gaps: tuple
    focal: int


def read(root):
    for name,digest in PINS.items():
        assert sha256((root/name).read_bytes()).hexdigest()==digest
    with (root/S19).open(encoding='utf-8-sig') as f:
        marks = {}
        for line,r in enumerate(csv.DictReader(f),2):
            tag = r['Tag']
            if tag not in ('sw090a','sw090b'):
                continue
            n = int(float(r['nClicks']))
            t = float(r['TsTo'])
            gaps = tuple(Decimal(r[f'ICI{k}']) for k in range(1,n))
            marks[line] = Mark(line,tag[-1],t,t+float(r['Duration']),gaps,int(float(r['Focal'])))
    with (root/'deployments.csv').open() as f:
        wear = {r['tag'][-1]:(int(r['on_whale_s'])+30,int(r['off_whale_s'])-30)
                for r in csv.DictReader(f) if r['tag'].startswith('sw15_090')}
    tags = [Tag([m for m in marks.values() if m.tag==k],wear[k],
                loadmat(root/f'S06/sw15_090{k}prh10.mat',squeeze_me=True,
                        variable_names=['p','pitch','fs'])) for k in 'ab']
    return marks,tags


def clocks(marks):
    banned = [marks[i] for a,b,k in PAIRS for i in (a,b)]
    def keep(m):
        return (len(m.gaps)>=2 and all(z.is_finite() and z>0 for z in m.gaps)
                and all(m.tag!=y.tag or abs(m.time-y.time)>21 for y in banned))
    aa,bb = [[m for m in marks.values() if m.tag==tag and keep(m)] for tag in 'ab']
    votes = [(a,b,b.time-a.time) for a,b in product(aa,bb) if len(a.gaps)==len(b.gaps)
             and all(abs(u-v)<Decimal('.002') for u,v in zip(a.gaps,b.gaps))]
    counts = Counter(round(d) for _,_,d in votes).most_common()
    print('eligible A B / candidates / top modes',len(aa),len(bb),len(votes),counts[:3])
    if not counts or counts[0][1]<5 or len(counts)>1 and counts[0][1]==counts[1][1]:
        return []
    mode = counts[0][0]
    good = [(a,b,d) for a,b,d in votes if abs(d-mode)<=1.5]
    one = Counter(m.row for a,b,_ in good for m in (a,b))
    pairs = [(a.time,d) for a,b,d in good if one[a.row]==one[b.row]==1]
    print('within mode / unique / displaced',len(good),len(pairs),
          sum(abs(d-mode-30)<=1.5 for _,_,d in votes))
    return pairs


def clock(t,pairs):
    choose = sorted([(x,y) for x,y in pairs if abs(x-t)<=900],key=lambda z:(abs(z[0]-t),z))[:10]
    slopes = [(b-a)/(y-x) for (x,a),(y,b) in combinations(choose,2) if abs(x-y)>=10]
    if len(choose)<3 or not slopes:
        print('unresolved clock',len(choose),len(slopes))
        return None
    slope = median(slopes)
    offset = median(y-slope*(x-t) for x,y in choose)
    def mapped(u):
        return u+offset+slope*(u-t)
    residual = median(abs(mapped(x)-x-y) for x,y in choose)
    print('anchor count, interval from A, slope ppm, median error, predicted B-A',
          len(choose),round(min(x-t for x,y in choose),2),round(max(x-t for x,y in choose),2),
          round(slope*1e6,4),round(residual,6),round(offset,6))
    return mapped if residual<=.1 else None

class History(NamedTuple):
    z: float
    v: float
    w: float
    pitch: float
    gap: float
    own: int
    other: int
    t: float

    def scaled(self):
        return (self.z/10,self.v/.15,self.w/.15,self.pitch/.25,log(self.gap),
                log1p(self.own),log1p(self.other),self.t/900)


class Tag:
    def __init__(self,marks,wear,data):
        self.on,self.off = wear
        self.fs = float(data['fs'])
        assert self.fs==10
        self.p,self.pitch = data['p'].astype(float),data['pitch'].astype(float)
        m = sorted(marks,key=lambda x:(x.time,x.row))
        self.times = [r.time for r in m]
        self.ends = np.maximum.accumulate([r.end for r in m])
        self.own = np.r_[0,np.cumsum([r.focal for r in m])]

    def idx(self,t):
        return ceil(round(t*self.fs,8))

    def med(self,t,pitch=False):
        i,j = self.idx(t-1),self.idx(t)
        x = self.pitch if pitch else self.p
        assert i>=0 and j<=len(x) and j-i==10
        return float(np.median(x[i:j]))

    def history(self,t,control=False):
        if t-60<self.on or t+1>self.off:
            return
        i = bisect_left(self.times,t)
        if control and i!=bisect_right(self.times,t+1):
            return
        gap = min(300,t-self.ends[i-1]) if i else 300
        if gap<10:
            return
        p = self.p[self.idx(t-11):self.idx(t-1)]
        if not np.all((p>=2)&(p<=200)):
            return
        z,q,r,angle = self.med(t-1),self.med(t-5),self.med(t-21),self.med(t-1,True)
        if not all(map(isfinite,[z,q,r,angle])):
            return
        j = bisect_left(self.times,t-60)
        own = int(self.own[i]-self.own[j])
        return History(z,(z-q)/4,(z-r)/20,angle,gap,own,i-j-own,t)

    def trace(self,t):
        if t-22<self.on or t+21>self.off:
            return
        # t is the opening. Median over [t,t+1) is the decision anchor.
        x = np.array([self.med(t+k+1) for k in range(-22,21)])
        if np.all(np.isfinite(x)):
            return x


def distance(x,y):
    if y is None or abs(x.z-y.z)>40 or abs(x.v-y.v)>.5 or not .25<=x.gap/y.gap<=4:
        return float('inf')
    return sum(abs(v-w) for v,w in zip(x.scaled(),y.scaled()))


def controls(tags,t,u,clock):
    aa,bb = tags
    a,b = aa.history(t),bb.history(u)
    assert a and b
    options = []
    for q in range(ceil(t-900),floor(t-45)+1):
        v = clock(q)
        d = distance(a,aa.history(q,True))+distance(b,bb.history(v,True))
        if isfinite(d):
            options.append((d,-q))
    chosen = []
    for d,neg in sorted(options):
        q = -neg
        if all(abs(q-s)>=45 for s,cost in chosen):
            chosen.append((q,d))
            if len(chosen)==5:
                break
    print('eligible / chosen controls (lag s, distance)',
          len(options),[(round(t-s,3),round(d,3)) for s,d in chosen])
    return [s for s,d in chosen]


def measure(a,b):
    x = np.stack([a,b])
    assert x.shape==(2,43)
    pre = x[:,1:21]-x[:,[0]]
    post = x[:,23:]-x[:,[22]]
    def rms(y):
        return float(np.mean((y[0]-y[1])**2)**.5)
    ix = [next((j for j,v in enumerate(r) if abs(v)>=3),None) for r in post]
    cross = [None if j is None else (j+1)*int(np.sign(row[j])) for row,j in zip(post,ix)]
    prior = pre[:,-1]
    ongoing = (None not in cross and cross[0]*cross[1]>0 and
               all(abs(d)>=1 and d*k>0 for d,k in zip(prior,cross)))
    return dict(k=cross,prior=prior,ongoing=bool(ongoing),anchor=x[0,22]-x[1,22],
                before=rms(pre),after=rms(post),peak=max(abs(post[0]-post[1])),
                last=post[:,-1])


def show(name,z):
    print(name,'signed k',z['k'],'prior',*np.round(z['prior'],3),'end',*np.round(z['last'],3),
          'anchor, before/after RMS and peak',
          *(f"{z[key]:.4f}" for key in ['anchor','before','after','peak']),
          'ongoing',z['ongoing'])


def synthetic():
    y = np.arange(43)/4
    assert measure(y,y)['after']==measure(y,y+10)['after']==0
    assert measure(y,y+10)['ongoing']
    assert measure(y,-y)['k']==[12,-12] and not measure(y,-y)['ongoing']
    a = y.copy()
    a[:21] = 2
    assert not measure(a,a)['ongoing']

def main(root):
    synthetic()
    marks,tags = read(root)
    pairs = clocks(marks)
    data = []
    for i,j,k in PAIRS:
        a,b = marks[i],marks[j]
        assert a.tag=='a' and b.tag=='b' and a.focal==b.focal==0
        print('opening',i,j)
        fn = clock(a.time,pairs)
        if fn is not None:
            err = b.time-fn(a.time)
            print('withheld B residual seconds',round(err,6))
            if abs(err)>.1:
                fn = None
        selected = controls(tags,a.time,b.time,fn) if fn else []
        data.append((i,j,k,a.time,b.time,fn,selected))
    aa,bb = tags
    def readout(t,u):
        a,b = aa.trace(t),bb.trace(u)
        if a is not None and b is not None:
            return measure(a,b)
    flags = []
    used = []
    for i,j,k,t,u,fn,selected in data:
        recorded = readout(t,u)
        show(f'original {i}/{j}',recorded)
        assert list(map(abs,recorded['k']))==[k,k]
        if fn is None:
            print('missing alignment')
            continue
        used.extend(selected)
        for shift in (0.,-.5,.5):
            cue = readout(t,fn(t)+shift)
            if cue is None:
                print('missing observation',shift)
                continue
            show(f'B shift {shift}',cue)
            results = [readout(q,fn(q)+shift) for q in selected]
            if not results or any(z is None for z in results):
                print('comparison unavailable',len(results))
                continue
            diffs = [z['after'] for z in results]
            delta = cue['after']-median(diffs)
            ok = cue['ongoing'] and cue['after']<=1 and delta<=.5
            print('controls RMS',*np.round(diffs,4),'median, excess',
                  round(median(diffs),4),round(delta,4),'pass',ok)
            if shift==0:
                flags.append(ok)
                for ix,z in enumerate(results,1):
                    show(f'control {ix}',z)
    print('controls total, distinct, different starts <45 s apart',
          len(used),len(set(used)),sum(0<abs(a-b)<45 for a,b in combinations(used,2)))
    print('qualified, supported, conclusion',len(flags),sum(flags),
          ('pass' if sum(flags)>=2 else 'fail') if len(flags)==3 else 'inconclusive')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main(Path(sys.argv[1]))
