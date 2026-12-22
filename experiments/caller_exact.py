"""DR-03. python -I caller_exact.py RETAGGED_CSV DOMINICA_CODAS_CSV."""
from itertools import product
from math import lcm
from pathlib import Path
import sys
import numpy as np
from scipy.stats import binomtest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import caller_calendar as cal
import caller_direction as dr


def bound(seqs,day=False,limit=3000000):
    units,totals,vectors = dr.counts(seqs,day)
    N = len(units)
    denom = lcm(*totals.values())
    edges = [[0]*N for i in range(N)]
    actual = const = 0
    for key,row in vectors.items():
        weight = denom//totals[key]
        actual += weight*sum(row)**2
        const += weight*sum(x*x for x in row)
        for i,x in enumerate(row):
            for j in range(i):
                edges[i][j] += 2*weight*x*row[j]
                edges[j][i] = edges[i][j]
    assert actual==const+sum(map(sum,edges))//2
    order = sorted(range(N),key=lambda i:-sum(map(abs,edges[i])))
    future = [[edges[i][j] for j in order[k+1:]] for k,i in enumerate(order)]
    rest = [0]*(N+1)
    for k in reversed(range(N)):
        rest[k] = rest[k+1]+sum(map(abs,future[k]))

    seen = 0
    def visit(k,partial,fields):
        nonlocal seen
        if seen>=limit:
            return 0,1<<(N-k)
        seen += 1
        radius = sum(map(abs,fields))+rest[k]
        if partial+radius<actual:
            return 0,0
        if partial-radius>=actual:
            return 1<<(N-k),1<<(N-k)
        assert k<N
        hit = possible = 0
        for sign in (1,-1):
            later = [x+sign*w for x,w in zip(fields[1:],future[k],strict=True)]
            a,b = visit(k+1,partial+sign*fields[0],later)
            hit += a
            possible += b
        return hit,possible

    a,b = visit(1,const,future[0])
    size = 1<<(N-1)
    assert 0<=a<=b<=size
    print('units / day / target / visited',N,day,'%.9f' % (actual/denom),seen)
    print('  lower / upper / total',a,b,size,'tail [%.10f, %.10f]' % (a/size,b/size))
    return a,b,size,actual,denom


def direct(seqs):
    _,totals,vectors = dr.counts(seqs,False)
    scale = lcm(*totals.values())
    def value(s):
        return sum((scale//totals[key])*sum(x*b for x,b in zip(row,s))**2
                   for key,row in vectors.items())
    actual = value([1]*len(seqs))
    return sum(value((1,)+s)>=actual for s in product((1,-1),repeat=len(seqs)-1))


def sample(seqs,actual,denom):
    _,totals,vectors = dr.counts(seqs,False)
    M = np.array(list(vectors.values()),dtype=float)
    n = np.array([totals[key] for key in vectors])
    limit = actual/denom
    gen = np.random.default_rng(221805)
    upper = 0
    for _ in range(200):
        signs = gen.choice([-1,1],(1000,len(seqs)))
        scores = ((signs@M.T)**2/n).sum(1)
        upper += int((scores>limit+1e-8).sum())
        for s in signs[abs(scores-limit)<=1e-8].tolist():
            truth = sum((denom//totals[key])*sum(x*b for x,b in zip(row,s))**2
                        for key,row in vectors.items())
            upper += int(truth>=actual)
    ci = binomtest(upper,200000).proportion_ci(.99,method='exact')
    print('MC upper / corrected / 99 percent',upper,(upper+1)/200001,ci.low,ci.high)


def main(s19,s01):
    data = cal.build(s19,cal.calendar(s19,s01))
    seqs = dr.select(data)
    assert len(seqs)==33 and len(set(d for d,s in seqs))==14
    assert sum(len(s) for d,s in seqs)==1044
    assert sum(len(g) for _,g in data.groupby(['Date','Whale']) if len(g)>=20)==2930
    a,b,_,_,_ = bound(seqs[:12])
    assert a==b==direct(seqs[:12])
    assert bound(seqs,True)[:3]==(416,416,8192)
    a,b,total,actual,denom = bound(seqs)
    assert abs(actual/denom-156.158113)<1e-6
    if a*40<=total<=b*40 and a!=b:
        sample(seqs,actual,denom)
    print('literal and whole-day cross-checks passed')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
