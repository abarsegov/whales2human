"""Stress the 20-cell interpretation under equal true starts per second."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, isclose

import numpy as np
from scipy.optimize import linprog
from scipy.stats import binom

from fit import matrix
from inputs import checked, counts3


def tail(q,N=20,J=8):
    exact = sum(comb(N,i)*q**i*(1-q)**(N-i) for i in range(J,N+1))
    assert isclose(float(exact),binom.sf(J-1,N,float(q)),abs_tol=2e-14)
    return exact


def combine(laws):
    # Each law maps number of early cells to probability.
    poly = {0:F(1)}
    for law in laws:
        new = Counter()
        for i,p in poly.items():
            for j,w in law.items():
                new[i+j] += p*w
        poly = new
    assert sum(poly.values())==1
    return poly


def vertices(n,q):
    m = n*q
    if m.denominator==1:
        yield {int(m):F(1)}
    for lo,hi in combinations(range(n+1),2):
        if lo < m < hi:
            yield {lo:(hi-m)/(hi-lo),hi:(m-lo)/(hi-lo)}


def dependence(sizes,q,j):
    laws = [list(vertices(n,q)) for n in sizes]
    for n,options in zip(sizes,laws,strict=True):
        for z in options:
            assert sum(z.values())==1 and sum(i*p for i,p in z.items())==n*q
    tails = [sum((v for i,v in combine(p).items() if i>=j),F()) for p in product(*laws)]
    low,high = min(tails),max(tails)
    assert low <= tail(q,sum(sizes),j) <= high
    return low,high,len(tails)


def output(cols,x):
    v = tuple(sum(p*u for p,u in zip(row,x,strict=True)) for row in zip(*cols,strict=True))
    assert sum(v)>0
    return tuple(k/sum(v) for k in v)


def profiles(cap):
    k = 2 if cap else 1
    return [tuple(F(i in ids,k) for i in range(4)) for ids in combinations(range(4),k)]


def optimize(cols,common,cap,balanced):
    # Scale a nonnegative input until total in-window detector output is one.
    m = np.array(cols,float).T
    eq, rhs = [m.sum(axis=0)], [1.]
    ones = np.ones(4)
    E = np.kron(np.eye(3),ones)
    if balanced:
        eq.extend([2*E[0]-E[1]-E[2],m[1]-m[2]])
        rhs.extend([0.,0.])
    else:
        eq.extend([E[0]-E[1],E[0]-E[2]])
        rhs.extend([0.,0.])
    if common:
        for j in range(4,12):
            eq.append(np.eye(12)[j]-np.eye(12)[j%4])
            rhs.append(0.)
    u = np.stack([2*np.eye(12)[j]-E[j//4] for j in range(12)]) if cap else None
    z = linprog(-m[0],A_eq=eq,b_eq=rhs,A_ub=u,b_ub=np.zeros(12) if cap else None,
                bounds=(0,None),method="highs")
    if z.status==2:
        return None
    assert z.success and min(z.x)>-1e-9
    x = z.x/z.x.sum()
    obs = m @ x
    obs /= obs.sum()
    assert abs(x[:4].sum()-1/3)<1e-9 and abs(obs[0]+z.fun)<1e-9
    if balanced:
        assert abs(obs[1]-obs[2])<1e-9
    else:
        assert np.allclose(E@x,[1/3]*3,atol=1e-9,rtol=0)
    if common:
        assert np.allclose(x,np.tile(x[:4],3),atol=1e-9,rtol=0)
    if cap:
        assert max(u@x)<1e-9
    return x,obs


def extrema(cols,common,cap):
    options = profiles(cap)
    choices = [(p,p,p) for p in options] if common else product(options,repeat=3)
    values = []
    for selection in choices:
        x = sum(selection,())
        shares = output(cols,x)
        values.append((shares[0],x,shares))
    low,high = min(values),max(values)
    trial = optimize(cols,common,cap,False)
    assert trial is not None and abs(trial[1][0]-float(high[0]))<1e-9
    return low,high


def show(name,v,x=()):
    print(name,"expected shares",*(f"{float(t):.7f}" for t in v),"tail",f"{float(tail(v[0])):.8f}")
    if len(x):
        print("  normalized input",*(f"{float(t/sum(x)):.7f}" for t in x))


def score():
    assert dependence([1,1,1],F(1,4),1)==(F(37,64),F(37,64),1)
    assert dependence([2],F(1,2),2)==(0,F(1,2),2)
    assert dependence([2],F(1,3),1)[:2]==(F(1,3),F(2,3))
    print("small-sample tests passed")
    plants,ids,fields,_ = checked()
    assert counts3(fields)==(8,6,6)
    sizes = [sum(t[0]==i for t in fields) for i in ids]
    print("encounter sizes",sizes)
    cols = matrix(plants,4)[0]
    a,b,c = [sum(f==k for _,_,f in plants) for k in range(3)]
    early = sum(lag<10000 for _,lag,_ in plants)
    r = F(a,early)/F(b+c,len(plants)-early)
    q = r/(2+r)
    show("pooled reference at fixed r",(q,(1-q)*F(b,b+c),(1-q)*F(c,b+c)))
    uniform = output(cols,(F(1),)*12)
    show("uniform",uniform)
    for common,cap in ((True,True),(True,False),(False,True),(False,False)):
        lo,hi = extrema(cols,common,cap)
        mode = ("same" if common else "separate")+(" capped" if cap else " unrestricted")
        show(mode+" minimum",lo[2])
        show(mode+" maximum",hi[2],hi[1])
        if common and cap:
            primary = hi[0]
    balanced = optimize(cols,False,False,True)
    if balanced is None:
        print("equal later means impossible")
    else:
        show("balanced reference",balanced[1],balanced[0])
    print("primary independent reaches .05", tail(primary)>=F(1,20))
    for title,prob in (("uniform",uniform[0]),("primary",primary)):
        l,h,k = dependence(sizes,prob,8)
        print(title,"grouped",k,"configurations",f"{float(l):.8f}",f"{float(h):.8f}")
    values = []
    for e in sorted({p[0] for p in plants}):
        subset = matrix([p for p in plants if p[0]!=e],4)[0]
        probs = (output(subset,(F(1),)*12)[0],extrema(subset,True,True)[1][0])
        vals = tuple(tail(p) for p in probs)
        values.append(vals)
        print("without plant group",e,"tails",*(f"{float(t):.8f}" for t in vals))
    print("deletions reaching .05 uniform, primary",*(sum(t>=F(1,20) for t in col) for col in zip(*values)))


if __name__=="__main__":
    score()
