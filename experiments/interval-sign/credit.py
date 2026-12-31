"""FL125. Preserve every click and rebuild eligibility after editing a credit."""
from collections import Counter
from dataclasses import replace
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import cdf
import later
import offmark
import parts
import trains
from coverage import earlier
from support import decode,load_inputs


def roster(s,clip,bad):
    checks = later.audit(clip,bad)
    out = {}
    issued = s.opportunities([clip],set(),bad)
    assert len(checks)==len(issued)
    for c in issued:
        k,a,h,state = checks[c.b]
        assert c.k==k and (a is None or (a,h)==(c.a,c.h))
        assert state==('eligible' if c.y is not None else c.state)
        if c.y is None:
            continue
        t = D(c.t)
        pre = [replace(r,times=[u for u in r.times if u<=t],complete=False)
               for r in clip if r.times[0]<=t]
        x, = [u for u in s.opportunities([pre],set(),bad) if u.b==c.b]
        assert (x.a,x.k,x.h,x.t,x.features)==(c.a,c.k,c.h,c.t,c.features)
        wait = min([D('.6')]+[u-t for r in clip if r.role==1 for u in r.times if u>t])
        day = c.date
        key = day,c.rec,c.b,c.a,c.k,c.h,t
        out[key] = cdf.Trial(day,day,c.features,decode(c.features[:-1]),c.y,float(wait))
    return out


def shift(clip,changes):
    def stream(group):
        return Counter(t for r in group for t in r.times)
    moves = {(i,k):j for _,i,k,j,_ in changes}
    assert len(changes)==len(moves)
    dest = {r.line:[] for r in clip}
    for r in clip:
        for k,t in enumerate(r.times,1):
            dest[moves.get((r.line,k),r.line)].append(t)
    revised = [replace(r,times=sorted(dest[r.line])) for r in clip]
    assert stream(clip)==stream(revised)
    if any(len(r.times)<3 or any(not D('.001')<=v-u<=3 for u,v in zip(r.times,r.times[1:]))
           for r in revised):
        return None
    return revised


def moves(rows,root,ids,tests):
    inv = {v:k for k,v in ids.items()}
    paths = {name for name,*_ in tests}
    bank = trains.features(rows,paths,root,ids)
    actions = []
    for name,marks,_,pre in tests:
        for line,k in marks:
            alt, = {r for r,j in marks if r!=line}
            vote,stable = trains.decide(bank,(line,k),pre,set(marks),(9,12),True)
            actions.append((name,inv[line],k,inv[alt],vote if stable else 'other'))
    assert len({x[1:3] for x in actions})==54==len(actions)
    assert Counter(x[-1] for x in actions)==Counter(listed=7,rival=1,other=46)
    return actions


def predict(train,trials):
    data = list(trials.values())
    zero = [replace(r,x=(*r.x[:-1],0.)) for r in data]
    losses = {}
    for a in 'ABDSZ':
        test = zero if a=='Z' else data
        arm = 'S' if a=='Z' else a
        e,fc = parts.predict(train,test,arm)
        ref = cdf.curves(train,test,'across',arm)
        losses[a] = []
        for r,f,(_,check,_) in zip(test,fc,ref):
            loss = parts.crps(e,f,r.across)
            assert abs(loss-check)<1e-9
            losses[a].append(loss*1000)
    return {k:tuple(losses[l][j]-losses[h][j] for l,h in ('DS','ZS','AB'))
            for j,k in enumerate(trials)}


def evaluate(roster,scores):
    by = {d:[scores[key(r)] for r in roster.values() if r.day==d] for d in ('140','143')}
    if not by['140']:
        return None,None
    first = tuple(map(mean,zip(*by['140'])))
    second = tuple(map(mean,zip(*by['143'])))
    return first,tuple((u+v)/2 for u,v in zip(first,second)) if second else None


def key(r):
    return r.day,r.x,r.inferred,r.across


def report(title,records,orig,scores):
    valid = [(m,r) for m,r in records if r is not None]
    print(title,'eligible changes',len(valid),'of',len(records))
    if not valid:
        return
    def identity(k):
        return k[:3]
    base = {identity(k):k for k in orig}
    changes = Counter()
    for m,r in valid:
        post = {identity(k):k for k in r}
        deleted,added = base.keys()-post.keys(),post.keys()-base.keys()
        both = base.keys()&post.keys()
        shifted = sum(base[k]!=post[k] for k in both)
        changes[len(deleted),len(added),shifted,len(both)-shifted] += 1
    print('deleted/added/shifted/exact, counts',sorted(changes.items()))
    for j,tag in enumerate(('140','equal')):
        data = [evaluate(r,scores)[j] for m,r in valid]
        vals = [x for x in data if x is not None]
        print(tag,'supported',len(vals),'D-S >=0',sum(x[0]>=0 for x in vals),
              'min max D-S Z-S A-B',*('%.6f'%u for z in zip(*vals) for u in (min(z),max(z))))


def main(args):
    sys.path.extend(args[5:])
    s,_,_ = load_inputs(args[:3])
    train = cdf.panel(args[:3])
    root = Path(args[3])
    rows = later.sheets(root,Path(args[4]))
    clips,bad = later.convert(s,rows)
    ids,_,_,_,_ = earlier(rows,root)
    items = offmark.build(s,clips,bad,rows,ids)
    actions = moves(rows,root,ids,items)
    focus = [a for a in actions if a[0]=='sw140b_Coda_25' and
             (a[-1]=='rival' or {rows[a[1]].line,rows[a[3]].line}=={13,14})]
    assert len(focus)==6
    orig = {k:v for g in clips.values() for k,v in roster(s,g,bad).items()}
    assert len(orig)==12
    def rebuild(plan):
        if not plan:
            return orig
        name, = {a[0] for a in plan}
        revised = shift(clips[name],plan)
        if revised is None:
            return None
        return {**{k:v for k,v in orig.items() if k[1]!=name},**roster(s,revised,bad)}
    singles = [((a,),rebuild([a])) for a in actions]
    joint = [(a,rebuild(a)) for n in range(7) for a in combinations(focus,n)]
    assert len(joint)==64
    trials = {key(t):t for _,r in singles+joint if r is not None for t in r.values()}
    scores = predict(train,trials)
    def show(r):
        if r is None:
            return 'invalid'
        return [None if z is None else tuple(round(q,6) for q in z) for z in evaluate(r,scores)]
    print('distinct predictions',len(scores),'baseline day/equal D-S Z-S A-B',show(orig))
    assert abs(evaluate(orig,scores)[0][0]+15.59683114)<1e-6
    assert abs(evaluate(orig,scores)[1][0]+7.13622823)<1e-6
    for (a,),r in singles:
        if a in focus:
            print('B25 source row / rank / rival row / support',rows[a[1]].line,a[2],
                  rows[a[3]].line,a[-1],'same keys',r is not None and r.keys()==orig.keys(),show(r))
            assert r==dict(joint)[(a,)]
    report('single',singles,orig,scores)
    for v in ('listed','rival','other'):
        report('single '+v,[p for p in singles if p[0][0][-1]==v],orig,scores)
    def guard(m):
        return any(a[-1]=='rival' for a in m) and not any(a[-1]=='listed' for a in m)
    subset = [(m,r) for m,r in joint if guard(m)]
    for tag,records in [('single',singles),('joint',joint),('honor stable',subset)]:
        if tag!='single':
            report(tag,records,orig,scores)
        report(tag+' exact keys',[(m,r) for m,r in records if r is not None
                                   and r.keys()==orig.keys()],orig,scores)
    print('event multisets, issue clocks, single/joint identities and scores verified')


if __name__=='__main__':
    main(sys.argv[1:])
