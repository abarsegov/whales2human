"""FL164. Lower bounds with deliberately answer-informed slopes."""
from fractions import Fraction as F
from pathlib import Path
from itertools import chain
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from projection import NAMES,V,fmt,load,held,project,weights

SEP = F(15,1000)
TOP = F(16)-SEP


def clamp(x,a,b):
    return max(a,min(x,b))


def piece(h,z,y,v,g):
    x0,y0,t = (F(float(q)) for q in (*h,z))
    y0 -= SEP
    a,b = (-t*int(q) for q in v)
    truth = tuple(F(float(q)) for q in y)
    cuts = {F(0)}
    for start,slope in [(x0,a),(y0,b),((x0+y0)/2,(a+b)/2)]:
        if slope:
            cuts.update((k-start)/slope for k in (g,F(8),TOP) if (k-start)/slope>=0)
    if a!=b:
        q = (y0-x0)/(a-b)
        if q>=0:
            cuts.add(q)

    def residual(k):
        x,y = x0+a*k,y0+b*k
        u,w = clamp(x,g,F(8)),clamp(y,g,TOP)
        if u>w:
            u = w = clamp((x+y)/2,g,F(8))
        pred = u,w+SEP
        raw = np.array([float(x),float(y+SEP)])
        alt = project(raw,float(g))
        assert np.max(abs(alt-np.array(list(map(float,pred)))))<1e-8
        return tuple(p-r for p,r in zip(pred,truth))
    return cuts,residual


def optimum(lines,original):
    cuts = sorted(set().union(*(c for c,func in lines)))
    def vec(k):
        return tuple(chain.from_iterable(f(k) for c,f in lines))
    def mse(e):
        return sum(x*x for x in e)/len(e)
    base = mse(vec(F(0)))
    known = mse(vec(F(float(original))))
    assert original>=0
    best = base
    for j,left in enumerate(cuts):
        right = cuts[j+1] if j+1<len(cuts) else left+1
        start,end = vec(left),vec(right)
        mid = vec((left+right)/2)
        assert all(2*z==x+y for x,y,z in zip(start,end,mid))
        # Parameter u is affine on this interval, from zero to one.
        delta = [y-x for x,y in zip(start,end)]
        denom = sum(d*d for d in delta)
        if j+1==len(cuts):
            # Every moving component has reached its terminal bound.
            assert not denom and vec(right+1000)==start
        options = [mse(start),mse(end)]
        if denom:
            u = -sum(x*d for x,d in zip(start,delta))/denom
            if 0<u<1:
                actual = vec(left+(right-left)*u)
                assert all(z==x+d*u for x,d,z in zip(start,delta,actual))
                options.append(mse(actual))
        best = min(best,*options)
    assert best<=base and best<=known
    return best,known,base


def panel(p,cases,margin):
    g = F(margin)
    raw,y,z = held(p,cases)
    w = weights(cases)
    feasible = np.array([[project(x,float(g)) for x in row] for row in raw])
    losses = ((feasible-y[:,None,:])**2).mean(axis=2)
    score = w@losses
    ref,_ = p.evaluate(cases)
    bounds = []
    for day in sorted(ref):
        indices = [i for i,c in enumerate(cases) if c.day==day]
        byshape = []
        bycase = []
        for j,v in enumerate(V):
            lines = [piece(raw[i,0],z[i],y[i],v,g) for i in indices]
            k = -ref[day][2][j]
            best,known,base = optimum(lines,k)
            assert abs(float(known)-losses[indices,j+1].mean())<1e-8
            assert abs(float(base)-losses[indices,0].mean())<1e-8
            byshape.append(best)
            bycase.append([optimum([ln],k)[0] for ln in lines])
        independent = sum(map(min,zip(*bycase)))/len(indices)
        assert independent<=min(byshape)
        bounds.append([*byshape,min(byshape),independent])
        print(day,'best each shape, day choice, row choice',fmt(bounds[-1]))
    lower = np.array([float(sum(a)/len(a)) for a in zip(*bounds)])
    assert lower[4]<=lower[3]+1e-10 and lower[3]<=min(lower[:3])+1e-10
    print('n',len(cases),'guard',margin,'feasible H T P R mean',fmt(score))
    print('answer-informed bounds',fmt(lower),'last minus mean %.9f'%(lower[-1]-score[-1]),
          'cannot beat mean',bool(lower[-1]>score[-1]+1e-8))
    return score,losses


def main(*args):
    p,real,less,tight = load(*args)
    full,losses = panel(p,real,'.04')
    omit,other = panel(p,less,'.04')
    panel(p,tight,'.10')
    idx = [i for i,c in enumerate(real) if c.day!='2015-04-01']
    assert [real[i].key for i in idx]==[c.key for c in less]
    fixed = weights(less)@losses[idx]
    print('drop test date only H T P R mean',fmt(fixed))
    a,b,c = (s[0]-s[3] for s in [full,fixed,omit])
    print('H-R full test-only refit',fmt([a,b,c]))
    print('test change then training change',fmt([b-a,c-b]),'test alone flips',bool(a*b<0))
    print('every profile, projection and unbounded ray verified')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
