"""PS-04. Same arguments as path_strength.py."""
from math import ceil
from pathlib import Path
import sys
import numpy as np
from path_transfer import predict
from path_strength import load,reconstruct,check,geometry

def fractions(rows):
    factors = {}
    for day in sorted({r.day for r in rows}):
        preds = predict(rows,day)
        for r,(m,u,_,_) in zip([v for v in rows if v.day==day],preds,strict=True):
            factors[r] = (u-m)/(1-m)
    assert len(factors)==68 and sum(v>0 for v in factors.values())==25
    return factors

def compare(rows,axes,marks,updates,shift):
    result = []
    for r in rows:
        a,b = axes[r.a],axes[r.b]
        last_a,last_b = [ceil(10*marks[idx].t)-1 for idx in (r.first,r.second)]
        assert last_b/10<marks[r.second].t
        def gain(s,t):
            base = .25*geometry(a,s+shift)+.75*geometry(b,t+shift)
            y = geometry(b,t+50+shift)
            if shift==0 and (s,t)==(r.s,r.t): assert base==r.m and y==r.y
            return abs(y-base)-abs(y-(base+updates[r]*(1-base)))
        result.append((gain(r.s,r.t),gain(r.s-50,r.t-50),gain(last_a-50,last_b-50)))
    return np.array(result)

def report(rows,result,drop=False):
    dates = sorted({r.day for r in rows})
    scores = np.array([result[[r.day==d and not (drop and r.second==1482) for r in rows]].mean(axis=0)
                       for d in dates])
    fmt = lambda x:' '.join('%.9f'%v for v in x)
    if not drop:
        for d,val in zip(dates,scores): print(d,fmt(val))
    margins = scores[:,0,None]-scores[:,1:]
    worst = ((margins.sum(axis=0)-margins)/2).min(axis=0)
    print('excluding 1482' if drop else 'overall',fmt(scores.mean(axis=0)),
          'worst omission margins',fmt(worst),'passes',bool(min(worst)>0))
    return scores.mean(axis=0)[0]

if __name__=='__main__':
    table,*dirs = map(Path,sys.argv[1:])
    calls,axes = load(table,dirs)
    rows = reconstruct(calls,axes)
    check(rows)
    marks = {m.line:m for seq in calls.values() for m in seq}
    updates = fractions(rows)
    print('gain future earlier pre-onset')
    nominal = compare(rows,axes,marks,updates,0)
    assert abs(report(rows,nominal)-.001048342)<1e-9
    report(rows,nominal,True)
    for shift in (-5,5):
        result = compare(rows,axes,marks,updates,shift)
        print('shift ticks',shift,'sign reversals',*(result*nominal<0).sum(axis=0))
        report(rows,result)
