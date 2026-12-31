"""Conditional early-cell tails preserving the multiplicity of each later row."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, prod

import numpy as np
from numpy.polynomial import Polynomial

from inputs import checked, read
from fit import matrix
from sampling import combine, extrema, output


def conditional(p,m,k):
    assert 1 <= k <= min(3,m)
    hits = Counter()
    for seq in product(range(3),repeat=m):
        if len(set(seq))==k:
            hits[0 in seq] += prod(p[j] for j in seq)
    # Independent check by exact support of the observed seconds.
    ie = Counter()
    for cells in combinations(range(3),k):
        ie[0 in cells] += sum((-1)**(k-s)*sum(p[t] for t in subset)**m
                              for s in range(k+1) for subset in combinations(cells,s))
    assert ie==hits and sum(hits.values())>0
    return hits[True]/sum(hits.values())


def laws(ps):
    alone = combine([{0:1-p,1:p} for p in ps])
    common = Counter()
    cut = sorted({F(),F(1),*ps})
    for x,y in zip(cut,cut[1:]):
        common[sum(p>x for p in ps)] += y-x
    for law in (alone,common):
        assert sum(law.values())==1 and sum(t*p for t,p in law.items())==sum(ps)
    return ({k:v for k,v in alone.items() if v},dict(common))


def blend(pair,w):
    a,b = pair
    return {k:(1-w)*a.get(k,0)+w*b.get(k,0) for k in a.keys()|b.keys()}


def conditional_tail(parts):
    return sum((v for k,v in combine(parts).items() if k>=8),F())


def distribution(data):
    # Monomial coefficients via direct multiplication of the count polynomials.
    all_laws = [laws(ps) for ps in data]
    poly = {(0,0):F(1)}
    for a,b in all_laws:
        nxt = Counter()
        for (t,j),x in poly.items():
            for i in a.keys()|b.keys():
                nxt[t+i,j] += x*a.get(i,0)
                nxt[t+i,j+1] += x*(b.get(i,0)-a.get(i,0))
        poly = {k:v for k,v in nxt.items() if v}
    # Independent conditioning on the subset of shared uniforms.
    base = [a for a,b in all_laws if a==b]
    switch = [(a,b) for a,b in all_laws if a!=b]
    n = len(switch)
    by_count = Counter()
    for mask in product((0,1),repeat=n):
        parts = base+[pair[i] for i,pair in zip(mask,switch,strict=True)]
        by_count[sum(mask)] += conditional_tail(parts)
    coef = [sum((v for (t,k),v in poly.items() if t>=8 and k==j),F()) for j in range(n+1)]
    bern = [by_count[i]/comb(n,i) for i in range(n+1)]
    for k in range(n+1):
        assert coef[k]==sum((-1)**(k-i)*comb(n-i,k-i)*by_count[i] for i in range(k+1))
    def evaluate(w):
        return sum(v*w**i for i,v in enumerate(coef))
    grid = []
    for w in (F(),F(1,4),F(1,2),F(3,4),F(1)):
        x = evaluate(w)
        assert x == conditional_tail([blend(z,w) for z in all_laws])
        grid.append(x)
    print("nontrivial groups",n,"Bernstein",*(f"{float(v):.8f}" for v in bern))
    print("tails by w",*(f"{float(v):.8f}" for v in grid))
    target = F(1,20)
    if all(b>=a for a,b in zip(bern,bern[1:])):
        if grid[0]>=target:
            print("already at threshold")
        elif grid[-1]<target:
            print("no crossing")
        else:
            left,right=F(0),F(1)
            for _ in range(60):
                mid=(left+right)/2
                if evaluate(mid)>=target:
                    right=mid
                else:
                    left=mid
            assert evaluate(left)<target<=evaluate(right)
            print("first crossing",f"{float(right):.9f}")
    else:
        roots = (Polynomial(np.array(coef,float))-float(target)).roots()
        real = [float(z.real) for z in roots if abs(z.imag)<1e-8 and 0<=z.real<=1]
        assert all(abs(evaluate(w)-float(target))<1e-8 for w in real)
        print("monotonicity not certified, roots",real)


def run():
    p = (F(1,3),)*3
    assert conditional(p,1,1)==conditional(p,2,1)==F(1,3)
    assert conditional(p,2,2)==F(2,3) and conditional(p,3,3)==1
    assert laws([p[0]])[0]==laws([p[0]])[1]
    assert laws([F(1,2)]*2)[1]=={0:F(1,2),2:F(1,2)}
    plants,ids,cells,records = checked()
    separate = defaultdict(list)
    for row in records:
        separate[row[:-1]].append(row[-1])
    layout = defaultdict(list)
    for key,seconds in separate.items():
        layout[key[0]].append((len(seconds),len(set(seconds))))
    hist = Counter(z for g in layout.values() for z in g)
    assert sum(m*n for (m,k),n in hist.items())==24 and sum(k*n for (m,k),n in hist.items())==20
    print("later rows",len(separate),"multiplicities",sorted(hist.items()))
    raw = [r for r in read("cases.csv") if 0<=float(r["lag"])<3]
    keys = [Counter((r["recorder"],r["recording"],r[side]) for r in raw)
            for side in ("earlier","later")]
    assert len(keys[1])==len(separate)
    print("distinct earlier, later",*map(len,keys),"reused within each role",
          *(sum(n>1 for n in c.values()) for c in keys),"in both roles",len(keys[0].keys()&keys[1].keys()))
    cols = matrix(plants,4)[0]
    for name,p in (("uniform",output(cols,(F(1),)*12)),("primary",extrema(cols,True,True)[1][2])):
        print(name,"cells ignoring shared later")
        distribution([[p[0]]*sum(r[0]==e for r in cells) for e in ids])
        print(name,"preserving shared later")
        prob = {z:conditional(p,*z) for z in sorted(hist)}
        print("row probabilities",*(f"{z}={float(v):.7f}" for z,v in prob.items()))
        distribution([[prob[z] for z in layout[e]] for e in ids])


if __name__=="__main__":
    run()
