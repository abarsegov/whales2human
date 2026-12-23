"""UR-01 | python -IB uneven_context.py S01_CSV"""
from bisect import bisect_right
from collections import Counter,defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from math import fsum,prod
from pathlib import Path
from random import Random
from statistics import mean
import sys

TAGS = ('sw106a','sw114b','sw119a','sw061b','sw078a','sw085a','sw090a')
PIN = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'


@dataclass(frozen=True)
class Call:
    line: int
    rec: str
    t: Q
    role: int
    third: Q | None
    u: Q | None


@dataclass(frozen=True)
class Trial:
    b0: Call
    b1: Call
    a: Call
    b: Call | None

    @property
    def tag(self):
        return self.a.rec[:6]

    @property
    def history(self):
        return (self.b0.u+self.b1.u)/2

    def loss(self,signal):
        return abs((3*self.history+signal)/4-self.b.u)


def data(path):
    if sha256(path.read_bytes()).hexdigest()!=PIN:
        raise ValueError('expected S01 dialogues')
    recs = defaultdict(list)
    with path.open(newline='',encoding='utf-8-sig') as fp:
        for k,row in enumerate(csv.DictReader(fp),2):
            name = row['REC']
            if name[:6] not in TAGS:
                continue
            t = Q(row['TsTo'])
            try:
                role = Q(row['Whale'])
                who = int(role) if role>0 and role.denominator==1 else 0
            except (ValueError,ZeroDivisionError):
                who = 0
            u = third = None
            if int(row['nClicks'])>=3:
                try:
                    g,h = Q(row['ICI1']),Q(row['ICI2'])
                    if min(g,h)>0:
                        third = t+g+h
                        u = abs(g-h)/(g+h)
                except (ValueError,ZeroDivisionError):
                    pass
            recs[name].append(Call(k,name,t,who,third,u))
    for g in recs.values():
        g.sort(key=lambda z:(z.t,z.line))
    return recs


def forecasts(recs):
    decisions = []
    for rec,seq in sorted(recs.items()):
        count = Counter(v.t for v in seq)
        for j in range(2,len(seq)):
            v,w,a = seq[j-2:j+1]
            if not (v.role==w.role!=a.role and w.role and a.role):
                continue
            if any(count[z.t]!=1 or z.third is None for z in (v,w,a)):
                continue
            if max(w.t-v.t,a.t-w.t)>10 or v.third>=w.t or w.third>=a.t:
                continue
            if j+1<len(seq) and seq[j+1].t<=a.third:
                continue
            b = next((q for q in seq[j+1:] if q.role==w.role),None)
            if b and (b.t>a.third+5 or count[b.t]!=1 or b.third is None):
                b = None
            decisions.append(Trial(v,w,a,b))
    return decisions


def avg(trials,fn):
    dates = defaultdict(list)
    for r in trials:
        dates[r.tag].append(fn(r))
    return mean(mean(v) for v in dates.values())


def rebuild(recs):
    decisions = forecasts(recs)
    t = [r for r in decisions if r.b is not None]
    dates = Counter(r.tag for r in t)
    counts = [dates[tag] for tag in TAGS]
    print('check decisions returns per-date',len(decisions),len(t),*counts)
    assert (len(decisions),len(t),counts)==(140,90,[3,1,1,51,7,16,11])
    scores = [avg(t,lambda r:r.loss(r.history)),avg(t,lambda r:r.loss(r.a.u)),avg(t,lambda r:r.loss(r.b1.u))]
    shown = [f'{float(v):.5f}' for v in scores]
    print('check history actual recent',*shown)
    assert shown==['0.02723','0.02558','0.02810']
    return t


def tail(curves):
    goal = fsum(x[0] for x in curves)+1.e-12
    left,right = [],[]
    sizes = [1,1]
    for c in sorted(curves,key=len,reverse=True):
        side = int(sizes[1]<sizes[0])
        (left,right)[side].append(c)
        sizes[side] *= len(c)
    if max(sizes)>2_000_000:
        rng = Random(1887)
        samples = 200000
        return sum(fsum(rng.choice(c) for c in curves)<=goal for _ in range(samples)),samples,'sampled'
    right_scores = sorted(fsum(v) for v in product(*right))
    count = sum(bisect_right(right_scores,goal-fsum(v)) for v in product(*left))
    return count,prod(sizes),'exact'


def test(t,block):
    groups = defaultdict(list)
    ns = Counter(r.tag for r in t)
    for r in sorted(t,key=lambda z:(z.a.rec,z.a.t)):
        key = (r.tag,)
        if block!='date':
            key += (r.a.rec,)
        if block=='roles':
            key += (r.a.role,r.b.role)
        groups[key].append(r)
    movable = [r for g in groups.values() if len(g)>1 for r in g]
    dates = len(set(r.tag for r in movable))
    can_change = sum(len(g) for g in groups.values() if len(set(r.a.u for r in g))>1)
    curves = []
    by_day = Counter()
    by_rec = Counter()
    nvar = 0
    for key,g in groups.items():
        n = len(g)
        d = key[0]
        losses = [sum(r.loss(g[(j+step)%n].a.u) for j,r in enumerate(g))/ns[d]
                  for step in range(n)]
        nvar += len(set(losses))>1
        gain = mean(losses)-losses[0]
        by_day[d] += gain
        by_rec[g[0].a.rec] += gain
        curves.append([float(x) for x in losses])
    count,total,mode = tail(curves)
    observed = fsum(c[0] for c in curves)/len(ns)
    typical = fsum(mean(c) for c in curves)/len(ns)
    print('support',block,'blocks varying movable recs dates different',
          len(groups),nvar,len(movable),len(set(r.a.rec for r in movable)),dates,can_change)
    print('summary',block,'observed mean gain% tail',f'{observed:.8f}',f'{typical:.8f}',
          f'{100*(1-observed/typical):.4f}',mode,count,total,f'{count/total:.7f}')
    if block=='date':
        assert (count,total,mode)==(1145,188496,'exact')
        return
    gains = sum(by_day.values())
    removed = []
    for d in TAGS:
        removed.append((gains-by_day[d])/(len(ns)-1))
        print('day',block,d,'gain omit_gain',f'{float(by_day[d]):+.8f}',f'{float(removed[-1]):+.8f}')
    largest = max(by_rec.values())
    without = (gains-largest)/len(ns)
    ok = observed<=.95*typical and count/total<=.05 and min(removed)>0 and without>0
    verdict = 'inconclusive' if len(movable)<30 or dates<4 else ('passes' if ok else 'fails')
    print('decision',block,verdict,'without largest REC',f'{float(without):+.8f}')


if __name__=='__main__':
    t = rebuild(data(Path(sys.argv[1])))
    for block in ['date','record','roles']:
        test(t,block)
