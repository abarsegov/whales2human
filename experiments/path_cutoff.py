"""PS-05. Same arguments as path_strength.py."""
import csv,sys
from collections import Counter,defaultdict
from decimal import Decimal as D
from itertools import product
from math import floor
from pathlib import Path
from typing import NamedTuple
from path_strength import DAYS,geometry,reconstruct,check,load

EPS = D('.002000000001')
HALF = D('.5')

class M(NamedTuple):
    line:int
    start:D
    end:D
    gaps:tuple
    role:int

def parse(file):
    seq = defaultdict(list)
    tags = {k for a,b,_ in DAYS for k in (a,b)}
    with file.open(encoding='utf-8-sig') as f:
        for line,r in enumerate(csv.DictReader(f),2):
            k = r['Tag'][2:]
            n = int(r['nClicks'])
            if k not in tags or not 3<=n<=41: continue
            gaps = tuple(D(r['ICI%d'%i]) for i in range(1,n))
            if min(gaps)<=0: continue
            role = 1 if (r['Focal'],r['Whale'])==('1.0','1') else (
                -1 if r['Focal']=='0.0' and r['Whale'] not in ('','1') else 0)
            t = D(r['TsTo'])
            seq[k].append(M(line,t,t+sum(gaps),gaps,role))
    return seq

def issue(y):
    return floor((y.end+1)*10)

def graph(A,B,offset):
    compatible = [(x,y) for x in A for y in B if
                  all(abs(a-b)<=EPS for a,b in zip(x.gaps,y.gaps))]
    edges = [(x,y) for x,y in compatible if abs(x.start-y.start-offset)<=HALF
             and abs(x.end-y.end-offset)<=HALF]
    veto = [(x,y) for x,y in compatible if x.role==y.role==1]
    return edges,veto

def links(edges,veto,a_end,b_end):
    blocked = {r.line for x,y in veto if x.end<=a_end and y.end<=b_end for r in (x,y)}
    eligible = [(x,y) for x,y in edges if x.end<=a_end and y.end<=b_end]
    cnt = Counter(r.line for pair in eligible for r in pair)
    return [(x,y) for x,y in eligible if (x.role,y.role)==(1,-1)
            and all(cnt[r.line]==1 and r.line not in blocked for r in (x,y))]

def literal(A,B,off):
    # Count neighbors afresh from the truncated lists without using graph or links.
    nearby = defaultdict(list)
    banned = set()
    for x in A:
        for y in B:
            if abs(x.start-y.start-off)>HALF and (x.role,y.role)!=(1,1): continue
            if max(map(abs,(p-q for p,q in zip(x.gaps,y.gaps))))>EPS: continue
            if x.role==y.role==1: banned.add(x.line)
            if max(abs(x.start-y.start-off),abs(x.end-y.end-off))<=HALF:
                nearby[x.line].append(y)
                nearby[y.line].append(x)
    out = []
    for x in A:
        if x.role!=1 or x.line in banned or len(nearby[x.line])!=1: continue
        y = nearby[x.line][0]
        if y.role==-1 and len(nearby[y.line])==1: out.append((x,y))
    return out

def replay(aa,bb,offset):
    A,B = ([r for r in seq if len(r.gaps)==4] for seq in (aa,bb))
    guardA,guardB = (min(r.end for r in seq if r.role==1) for seq in (aa,bb))
    options = sorted((v for v in B if v.role==-1),key=lambda v:(issue(v),v.line))
    edges,veto = graph(A,B,offset)
    # Only A completions that can affect an edge, a veto or the guard change state.
    possible = {x.end for x,y in edges+veto}|{guardA}
    points = {-HALF,D(0),HALF}
    for v in options:
        for end in possible:
            e = end-D(issue(v))/10-offset
            if -HALF<=e<=HALF: points.add(e)
    def run(e):
        picked,paired,priors = set(),set(),set()
        last = -100000
        for v in options:
            tick = issue(v)
            bt = D(tick)/10 if e is not None else D('Infinity')
            at = bt+offset+(e or 0)
            if guardA>at or guardB>bt: continue
            items = links(edges,veto,at,bt)
            if e==0:
                subA = [r for r in A if r.end<=at]
                subB = [r for r in B if r.end<=bt]
                assert set(items)==set(literal(subA,subB,offset))
            for u,y in items:
                if y!=v: continue
                paired.add((u.line,v.line))
                prior = [(x.end,x.line,z.line,x,z) for x,z in items
                         if 0<=u.start-x.end<=60 and z.end<=v.start]
                if not prior: continue
                _,_,_,x,z = max(prior)
                record = (u.line,v.line,x.line,z.line,sum(u.gaps)>sum(x.gaps))
                priors.add(record)
                if tick-last<50: continue
                assert D(floor(u.end*10))/10<=at
                picked.add(record)
                last = tick
        return tuple(map(frozenset,(paired,priors,picked)))
    return run(None),run(D(0)),{run(e) for e in points},len(points)

def combine(parts):
    return tuple(frozenset().union(*s) for s in zip(*parts))

def evaluate(picked,marks,axes):
    losses = defaultdict(list)
    for i,j,x,z,flag in sorted(picked):
        a,u = marks[i]
        b,v = marks[j]
        s,t = floor(u.end*10),issue(v)
        m = (geometry(axes[a],s)+3*geometry(axes[b],t))/4
        y = geometry(axes[b],t+50)
        losses[b[:3]].append((abs(y-m),abs(y-(m+.2*flag*(1-m)))))
    assert len(losses)==3
    avg = [sum(sum(r[i] for r in val)/len(val) for val in losses.values())/3 for i in (0,1)]
    return *avg,avg[0]-avg[1]

if __name__=='__main__':
    table,*dirs = map(Path,sys.argv[1:])
    calls,axes = load(table,dirs)
    ref = reconstruct(calls,axes)
    check(ref)
    seq = parse(table)
    marks = {r.line:(k,r) for k,v in seq.items() for r in v}
    full,nominal,variants = [],[],[]
    for a,b,lag in DAYS:
        for left,right,off in [(a,b,D(str(lag))),(b,a,-D(str(lag)))]:
            base,now,poss,n = replay(seq[left],seq[right],off)
            print(left,right,'cutoffs',n,'states',len(poss),'full',[len(s) for s in base],
                  'nominal',[len(s) for s in now],'symmetric differences',[len(i^j) for i,j in zip(base,now)])
            full.append(base)
            nominal.append(now)
            variants.append(poss)
    full,nominal = combine(full),combine(nominal)
    assert len(full[0])==123 and len(full[1])==102
    assert {(r.first,r.second,r.da>0) for r in ref}=={(i,j,f) for i,j,x,z,f in full[2]}
    for label,state in [('full',full),('prefix',nominal)]:
        pick = state[2]
        print(label,'accepted',len(pick),'longer',sum(r[-1] for r in pick),
              '1482',any(r[1]==1482 for r in pick),'errors and gain',*evaluate(pick,marks,axes))
    assert abs(evaluate(full[2],marks,axes)[2]+.00591977456946)<1e-9
    for k in (1,2):
        common = {(i,j) for i,j,*_ in full[k]}&{(i,j) for i,j,*_ in nominal[k]}
        print('stage',k,'lost added',len(full[k])-len(common),len(nominal[k])-len(common),
              'changed prior or flag',len(common)-len(full[k]&nominal[k]),
              'flag flips',sum(a[:2]==b[:2] and a[-1]!=b[-1] for a in full[k] for b in nominal[k]))
    outcomes = {combine(parts)[2] for parts in product(*variants)}
    gains = [evaluate(s,marks,axes)[2] for s in outcomes]
    print('distinct accepted states',len(outcomes),'gain range',min(gains),max(gains),
          '1482 always',all(any(r[1]==1482 for r in s) for s in outcomes))
