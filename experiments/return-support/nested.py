"""FL165. A common slope benchmark and fully nested choice of timing profile."""
from collections import Counter
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from projection import fit,held,load,project,weights,fmt,NAMES,V
from bounds import piece

G = F(4,100)


def optimum(lines,w):
    cuts = sorted(set().union(*(c for c,f in lines)))
    def vector(k):
        return [v for _,f in lines for v in f(k)]
    def inner(a,b):
        return sum(u*v*p for u,v,p in zip(a,b,w,strict=True))
    assert sum(w)==1
    best = None
    for i,left in enumerate(cuts):
        right = cuts[i+1] if i<len(cuts)-1 else left+1
        a,b = vector(left),vector(right)
        d = [y-x for x,y in zip(a,b)]
        den = inner(d,d)
        if i==len(cuts)-1:
            assert not den
        steps = [F(0),F(1)]
        if den:
            root = -inner(a,d)/den
            if 0<root<1:
                steps.append(root)
        for t in steps:
            k = left+(right-left)*t
            r = [x+t*u for x,u in zip(a,d)]
            value = (inner(r,r),k)
            if best is None or value<best:
                best = value
    return best


def apply(h,z,sign,j,k):
    raw = h-sign*float(k)*z[:,None]*V[j]
    return np.array([project(x,.04) for x in raw])


def select(p,cases):
    # The selected k is specific to a direction and shared across dates.
    raw,y,z = held(p,cases)
    w = weights(cases)
    h = raw[:,0]
    counts = Counter(c.day for c in cases)
    w2 = [F(1,2*len(counts)*counts[c.day]) for c in cases for _ in range(2)]
    answers = []
    for sign in [1,-1]:
        info = []
        for j,v in enumerate(V):
            lines = [piece(x,sign*s,r,v,G) for x,s,r in zip(h,z,y)]
            loss,k = optimum(lines,w2)
            direct = apply(h,z,sign,j,k)
            orig = apply(h,z,sign,j,0)
            check = w@np.mean((direct-y)**2,axis=1)
            assert abs(float(loss)-check)<1e-8 and check<=w@np.mean((orig-y)**2,axis=1)+1e-9
            info.append((loss,j,k))
        answers.append(info)
    return answers


def outer(p,cases,day):
    train = [c for c in cases if c.day!=day]
    test = [c for c in cases if c.day==day]
    assert all(t.day!=day for t in train)
    choice = [min(x) for x in select(p,train)]
    raw,_,z = fit(train,test)
    pred = [np.array([project(r,.04) for r in raw[:,0]]),raw[:,-1]]
    for sign,(_,j,k) in zip([1,-1],choice,strict=True):
        pred.append(apply(raw[:,0],z,sign,j,k))
    return choice,np.stack(pred,axis=1)


def panel(p,cases):
    print('number of scored cases',len(cases))
    print('single answer-informed slope, T P R losses and k values')
    for label,info in zip(('advance','delay'),select(p,cases),strict=True):
        print(label,fmt([x[0] for x in info]),'k',fmt([x[2] for x in info]))
    print('held date, selected advance and delay (profile, seconds per SD), MSE history mean advance delay')
    losses = []
    for day in sorted({r.day for r in cases}):
        choice,pred = outer(p,cases,day)
        # Replace only held-date labels while preserving the case set.
        altered = [replace(c,result=(99.,-100.)) if c.day==day else c for c in cases]
        other,second = outer(p,altered,day)
        assert other==choice and np.array_equal(pred,second)
        labels = np.array([r.result for r in cases if r.day==day])
        error = ((pred-labels[:,None,:])**2).mean(axis=(0,2))
        losses.append(error)
        print(day,*('%s %.8f'%(NAMES[j+1],k) for q,j,k in choice),fmt(error))
    h,m,a,d = np.mean(losses,axis=0)
    wins = sum(x[2]<x[0] for x in losses)
    print('nested',fmt([h,m,a,d]),'advance improves on history',wins,'of',len(losses))
    assert abs(h-(16.613819554 if len(cases)==14 else 4.202606671))<1e-8
    assert abs(m-(10.323153014 if len(cases)==14 else 14.108182772))<1e-8
    return bool(a<=.98*min(h,m,d) and 2*wins>len(losses))


def main(*args):
    p,real,less,_ = load(*args)
    checks = [panel(p,rows) for rows in [real,less]]
    print('passes both panels',all(checks),'held-date label replacement left every forecast unchanged')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
