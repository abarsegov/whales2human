"""TA-01. python -IB tempo_pair_weights.py S01_CSV S19A_CSV"""
from collections import defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import fsum, isfinite, log
from pathlib import Path
import re
from statistics import median, fmean
import sys

REF = {
    'S01':('1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
           3774,1706,.31676,.31090),
    'S19A':('17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
            3189,1423,.27986,.27276),
}


@dataclass
class Call:
    line: int
    day: str
    episode: str
    tag: str
    caller: str
    start: float
    gaps: tuple
    z: float = 0.

    @property
    def kind(self):
        cutoff = 1.5*median(self.gaps)
        return tuple(x>cutoff for x in self.gaps)

    @property
    def value(self):
        return log(fmean(self.gaps))


def parse(path,name):
    assert sha256(path.read_bytes()).hexdigest()==REF[name][0]
    with path.open(encoding='utf-8-sig',newline='') as src:
        for line,d in enumerate(csv.DictReader(src),2):
            who = d['Whale'].strip()
            if who.lower() in {'','na','#n/a'}:
                continue
            rec = d['REC'].strip()
            if name=='S01':
                m = re.match(r'sw\d+',rec,re.I)
                if not m:
                    continue
                date,ep,tag = m[0].lower(),rec,rec
            else:
                tag,bout = d['Tag'].strip(),d['Bout'].strip()
                if not tag:
                    continue
                date = (tag[:-1] if len(tag)>1 and tag[-1].isalpha() else tag).lower()
                ep = tag+':'+bout if bout else (rec or tag)
            try:
                start,n = float(d['TsTo']),float(d['nClicks'])
                if not isfinite(start) or not n.is_integer() or n<3:
                    continue
                gaps = tuple(float(d[f'ICI{k}']) for k in range(1,int(n)))
            except (ValueError,KeyError,TypeError):
                continue
            if all(isfinite(x) and x>=.015 for x in gaps):
                yield Call(line,date,ep,tag,who,start,gaps)


def select(path,name):
    banks = defaultdict(list)
    excluded = set()
    for r in parse(path,name):
        key = (r.tag if name=='S01' else r.day,len(r.gaps))
        prior = banks[key]
        for q in prior:
            if (name=='S01' or q.tag!=r.tag) and all(abs(x-y)<=.002 for x,y in zip(r.gaps,q.gaps)):
                excluded.add(r.line)
                if name=='S19A':
                    excluded.add(q.line)
        if name=='S19A' or r.line not in excluded:
            prior.append(r)
    kept = {r.line:r for arr in banks.values() for r in arr if r.line not in excluded}
    assert len(kept)==REF[name][1], (name,len(kept))
    scores = defaultdict(list)
    for r in kept.values():
        scores[r.kind].append(r.value)
    centers = {k:fmean(v) for k,v in scores.items()}
    for r in kept.values():
        r.z = r.value-centers[r.kind]
    return kept


def members(rows):
    episodes = defaultdict(list)
    for r in rows.values():
        episodes[r.episode].append(r)
    past,future,far = defaultdict(list),defaultdict(list),set()
    for seq in episodes.values():
        for a,b in combinations(sorted(seq,key=lambda r:r.start),2):
            if a.caller==b.caller:
                continue
            lag = b.start-a.start
            if 0<lag<=5:
                past[b.line].append(a.line)
                future[a.line].append(b.line)
            if lag>15:
                far.update([a.line,b.line])
    groups = defaultdict(list)
    for i in sorted(past.keys() & future.keys() & far):
        groups[rows[i].day].append(i)
    return groups,past,future


def account(focal,past,future,z):
    weights = defaultdict(lambda:[Fraction(),Fraction()])
    direct = [[],[]]
    for i in focal:
        for j,ids in enumerate([past[i],future[i]]):
            w = Fraction(1,len(focal)*len(ids))
            direct[j].append(fmean(abs(z[i]-z[k]) for k in ids))
            for k in ids:
                pair = (k,i) if j==0 else (i,k)
                weights[pair][j] += w
    totals = list(map(fmean,direct))
    pd,fd,shared,exclusive = [],[],[],[]
    common = Fraction()
    mp,mf = [],[]
    for (i,k),(p,f) in weights.items():
        d = abs(z[k]-z[i])
        common += min(p,f)
        pd.append(float(p)*d)
        fd.append(float(f)*d)
        mp.append(float(p-min(p,f))*d)
        mf.append(float(f-min(p,f))*d)
        (shared if p*f else exclusive).append(float(f-p)*d)
    for j,side in enumerate([pd,fd]):
        assert sum(w[j] for w in weights.values())==1
        assert abs(fsum(side)-totals[j])<1e-12
    assert abs((fsum(shared)+fsum(exclusive))-(totals[1]-totals[0]))<1e-12
    assert abs((fsum(mf)-fsum(mp))-(totals[1]-totals[0]))<1e-12
    both = [w for w in weights.values() if w[0]*w[1]]
    assert common<=1
    metrics = [*totals,float(common),fsum(mp),fsum(mf),fsum(shared),fsum(exclusive),
               fsum(float(a) for a,b in both),fsum(float(b) for a,b in both)]
    counts = [sum(a>0 for a,b in weights.values()),sum(b>0 for a,b in weights.values()),len(both)]
    return metrics,counts


def prepare(path,name):
    rows = select(path,name)
    groups,past,future = members(rows)
    z = {i:r.z for i,r in rows.items()}
    n = sum(map(len,groups.values()))
    _,_,want,p,f = REF[name]
    assert n==want,(name,n)
    days = {day:account(ids,past,future,z) for day,ids in groups.items()}
    means = list(map(fmean,zip(*(x for x,c in days.values()))))
    assert max(abs(means[0]-p),abs(means[1]-f))<1e-5,means[:2]
    print('check',name,'rows days focal past future',len(rows),len(groups),n,
          f'{means[0]:.8f}',f'{means[1]:.8f}')
    return days,means


def result(name,data):
    days,means = data
    p,f,s,a,b,inner,edge,r,t = means
    counts = list(map(sum,zip(*(c for v,c in days.values()))))
    print('counts',name,'past future both',*counts)
    print('weights',name,'share_past share_future common',f'{r:.8f}',f'{t:.8f}',f'{s:.8f}')
    print('difference',name,'total shared_only one_side_only',
          *(f'{x:+.8f}' for x in (f-p,inner,edge)))
    print('residual',name,'past future difference',
          *(f'{x/(1-s):+.8f}' for x in (a,b,b-a)))
    for day,(v,c) in sorted(days.items()):
        print('day',name,day,'counts',*c,'past future common shared_delta unique_delta',
              *(f'{v[k]:+.8f}' for k in (0,1,2,5,6)))
    loo = []
    for d in sorted(days):
        avg = list(map(fmean,zip(*(v for k,(v,c) in days.items() if k!=d))))
        loo.append((avg[2],avg[1]-avg[0],d))
    for k,label in enumerate(['common','difference']):
        span = [(r[k],r[2]) for r in loo]
        print('omit',name,label,*min(span),*max(span))
    return s>=.50


if __name__=='__main__':
    data = {n:prepare(Path(p),n) for n,p in zip(REF,sys.argv[1:],strict=True)}
    passed = [result(n,v) for n,v in data.items()]
    print('decision',passed,all(passed))
