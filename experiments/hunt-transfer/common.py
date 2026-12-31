"""FL130. Count jointly admissible improvements across the same schedule pair."""
from itertools import combinations
from math import prod
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import direct
import once


def independent(events):
    rows = sorted(events)
    nxt = float('-inf')
    top = 0
    for t,*_ in rows:
        if t>=nxt:
            top += 1
            nxt = t+60
    roles = sorted({x[1] for x in rows})
    kept = []
    for subset in combinations(rows,top):
        if any(a[0]+60>b[0] for a,b in zip(subset,subset[1:])):
            continue
        if {x[1] for x in subset}!=set(roles):
            continue
        kept.append({d:tuple(sum(x[j] for x in subset if x[1]==d)/
                             sum(x[1]==d for x in subset) for j in (3,4)) for d in roles})
    u,n,c,ref = once.schedules(rows)
    assert u==n==top and c==len(kept)>0
    def table(data):
        return np.array(sorted(tuple(x[d][j] for d in roles for j in (0,1)) for x in data))
    np.testing.assert_allclose(table(kept),table(ref),rtol=0,atol=1e-9)
    return kept


def matrix(pool,roles,j,start,end):
    # Lexicographic product of the per-hunt combination indices.
    indices = np.arange(start,end,dtype=np.int64)
    values = {d:[] for d in roles}
    for k,rows in reversed(sorted(pool.items())):
        indices,local = np.divmod(indices,len(rows))
        for d in rows[0]:
            values[d].append(np.array([v[d][j] for v in rows])[local])
    assert not indices.any()
    return [np.stack(values[d][::-1],axis=1) for d in roles]


def limits(h,eps):
    # nG(p) = min_k [2 sum(first k nonnegative parts)+(n-2k)p].
    n = h.shape[1]
    cumulative = np.cumsum(np.sort(np.maximum(h,0),axis=1),axis=1)
    lo = np.full(len(h),eps)
    hi = np.full(len(h),np.inf)
    for k in range(1,n+1):
        rhs = n*eps-2*cumulative[:,k-1]
        if n>2*k:
            lo = np.maximum(lo,rhs/(n-2*k))
        elif n<2*k:
            hi = np.minimum(hi,rhs/(n-2*k))
        else:
            hi[rhs>=0] = 0.
    return lo,np.where(hi>lo,hi,0.)


def delta(x,q):
    return (np.abs(x)-np.abs(x-q)).mean(axis=-1)


def prefix(bounds,length,point):
    # Query stored open intervals in the first length positions.
    lo,hi = bounds
    answer = np.zeros(len(point),np.int64)
    if not len(point):
        return answer
    if np.all(point>max(lo)):
        # In this case, only the upper end matters.
        if max(hi)<=min(point):
            return answer
        if min(hi)>max(point):
            return length.copy()
    if len(set(hi))<=64:
        for y in np.unique(hi):
            if y<=0:
                continue
            idx = np.flatnonzero(hi==y)
            if min(point)>max(lo[idx]):
                answer += (point<y)*np.searchsorted(idx,length)
                continue
            break
        else:
            return answer
        answer.fill(0)
    # Decompose each prefix into disjoint intervals of dyadic length.
    stride = 1
    while stride<=len(hi):
        rows = np.flatnonzero(length&stride)
        left = length[rows]//(2*stride)*(2*stride)
        order = np.argsort(left)
        begins,first = np.unique(left[order],return_index=True)
        for i,a in enumerate(begins):
            w = rows[order[first[i]:first[i+1] if i+1<len(first) else None]]
            valid = hi[a:a+stride]>0
            u = np.sort(lo[a:a+stride][valid])
            v = np.sort(hi[a:a+stride][valid])
            answer[w] += np.searchsorted(u,point[w])-np.searchsorted(v,point[w],side='right')
        stride *= 2
    assert np.all((answer>=0)&(answer<=length))
    return answer


def prep(d,eps):
    q = d.mean(axis=1)
    order = np.argsort(q,kind='stable')
    assert min(q)>7*eps
    return q[order],order,[limits(d[order]*sign,eps) for sign in (1,-1)]


def solve(b,c,lookup,eps):
    q,order,dom = lookup
    cutoff = np.minimum(limits(b,eps)[1],limits(c,eps)[1])
    n = np.searchsorted(q,cutoff)
    p = (b.mean(axis=1)+c.mean(axis=1))/2
    count = np.zeros(len(p),np.int64)
    for sign,intervals in zip((1,-1),dom):
        at = (n>0)&(sign*p>0)
        count[at] = prefix(intervals,n[at],sign*p[at])
    return n,count


def verify(b,c,d,eps):
    n,count = solve(b,c,prep(d,eps),eps)
    q = d.mean(axis=1)
    for j,(x,y) in enumerate(zip(b,c)):
        wanted = (x.mean()+y.mean())/2
        both = (delta(x,q[:,None])>eps)&(delta(y,q[:,None])>eps)
        assert sum(both)==n[j]
        assert sum(both&(delta(d,wanted)>eps))==count[j]


def fixture():
    rng = np.random.default_rng(7314)
    for e in (0.,1e-7):
        b = rng.integers(-5,7,(40,7)).astype(float)
        c = rng.integers(-7,6,(40,5)).astype(float)
        d = rng.integers(1,8,(34,8)).astype(float)
        d[:9] = 2
        d[9:13] = [-3,-2,-1,0,0,3,5,8]
        b[0] = c[0,0] = 1.
        c[0] = 1.
        b[1] = 0.
        verify(b,c,d,e)
    for m in (7,35,200):
        l = rng.integers(0,50,m)
        h = rng.integers(0,150,m)
        h[h<=l] = 0
        k = rng.integers(0,m+1,300)
        p = rng.integers(0,160,300)
        expected = [sum((l[:i]<v)&(h[:i]>v)) for v,i in zip(p,k)]
        np.testing.assert_array_equal(prefix((l,h),k,p),expected)


def extrema(x,possible):
    median = np.median(x,axis=1)
    idx = np.searchsorted(possible,median)
    left = possible[np.maximum(idx-1,0)]
    right = possible[np.minimum(idx,len(possible)-1)]
    smallest = min(np.min(delta(x,possible[0])),np.min(delta(x,possible[-1])))
    largest = max(np.max(delta(x,left[:,None])),np.max(delta(x,right[:,None])))
    return float(smallest),float(largest)


def run(plans,j):
    med = {k:v for k,v in plans.items() if k[0]=='253'}
    dom = {k:v for k,v in plans.items() if k[0]=='140'}
    nm,nd = [prod(map(len,x.values())) for x in (med,dom)]
    assert (nm,nd)==(6220800,65536)
    d, = matrix(dom,['140b>a'],j,0,nd)
    prepared = [prep(d,e) for e in (0.,1e-7)]
    print('phase' if j else 'side','schedule pairs',nm*nd)
    totals = [[0,0,0,0] for _ in prepared]
    sample = set()
    limits_by_direction = [[] for _ in range(3)]
    for start in range(0,nm,200000):
        b,c = matrix(med,['253b>a','253c>a'],j,start,min(nm,start+200000))
        if not start:
            for e in (0.,1e-7):
                verify(b[:300:3],c[:300:3],d[::419],e)
        for t,x in enumerate((b,c)):
            limits_by_direction[t].append(extrema(x,prepared[0][0]))
        limits_by_direction[2].append(extrema(d,np.sort((b.mean(axis=1)+c.mean(axis=1))/2)))
        for ix,(lookup,eps) in enumerate(zip(prepared,(0.,1e-7))):
            n,count = solve(b,c,lookup,eps)
            result = totals[ix]
            result[0] += int(np.sum(n))
            result[1] += int(np.sum(count))
            result[2] += int(np.sum(n>0))
            result[3] += int(np.sum(count>0))
            if ix not in sample and np.any(count):
                i = int(np.flatnonzero(count)[0])
                p = (mean(b[i])+mean(c[i]))/2
                q = d.mean(axis=1)
                ok = ((delta(b[i],q[:,None])>eps)&(delta(c[i],q[:,None])>eps)&(delta(d,p)>eps))
                assert sum(ok)==count[i]
                k = int(np.flatnonzero(ok)[0])
                gains = [mean(abs(v)-abs(v-hat) for v in values)
                         for values,hat in [(b[i],q[k]),(c[i],q[k]),(d[k],p)]]
                assert min(gains)>eps
                print('eps, zero-based indices Med and Dom, forecasts for Med and Dom, gains',
                      eps,start+i,k,*('%.9f'%v for v in (q[k],p,*gains)))
                sample.add(ix)
    for eps,results in zip((0.,1e-7),totals):
        print('eps',eps,'pairs both, all, Med schedules with both, all',*results)
    targets = [[(-8.5259958,2.6443937),(-11.7747995,.6207953),(-4.8964492,5.0910075)],
               [(-11.4336474,-.2199023),(-10.5511672,2.6138814),(-5.1443847,3.4744442)]]
    for name,items,expected in zip(direct.SELECT,limits_by_direction,targets[j]):
        bounds = min(v[0] for v in items),max(v[1] for v in items)
        np.testing.assert_allclose(bounds,expected,atol=1e-6,rtol=0)
        print(name,'independent gain extrema','%.7f %.7f'%bounds)
    print('same classification counts at both tolerances',totals[0]==totals[1])


def main(path):
    fixture()
    _,pairs = direct.load(Path(path))
    plans = {k:independent(events) for k,events in once.collect(pairs).items()}
    print('local schedule counts',*[len(v) for k,v in sorted(plans.items())])
    run(plans,0)
    run(plans,1)
    print('joint counts, Cartesian fixtures, sampled checks and individual extrema verified')


if __name__=='__main__':
    main(sys.argv[1])
