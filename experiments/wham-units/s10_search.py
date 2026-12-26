"""Label-free exhaustive S10 search. Inputs are four unannotated feature streams."""
from itertools import combinations, product
from math import sqrt
import numpy as np

PAIRS=tuple(combinations(range(4),2))


def normalize(data):
    x=np.asarray(data,dtype=np.float64)
    if x.ndim!=3 or x.shape[0]!=4 or x.shape[-1]<1 or not np.isfinite(x).all():
        raise ValueError('four finite sequences required')
    x=x-x.mean(axis=1,keepdims=True)
    length=np.linalg.norm(x,axis=2,keepdims=True)
    return np.divide(x,length,out=np.zeros_like(x),where=length>1e-12)


def surface(sums):
    # Each edge of the complete graph contributes once. Axes are stream starts.
    ab,ac,ad,bc,bd,cd=sums
    left=ab[:,:,None]+ac[:,None,:]+bc[None,:,:]
    right=ad[:,None,:]+bd[None,:,:]
    out=left[:,:,:,None]+right[:,:,None,:]
    out+=cd[None,None,:,:]
    return out


def optimize(x,lo,hi):
    n=x.shape[1]
    if not 1<=lo<=hi<=n:
        raise ValueError('invalid search bounds')
    dots=np.stack([x[a]@x[b].T for a,b in PAIRS])
    sums=np.zeros_like(dots)
    best=-np.inf
    for length in range(1,hi+1):
        m=n+1-length
        sums[:,:m,:m]+=dots[:,length-1:,length-1:]
        if length<lo:
            continue
        scores=surface(sums[:,:m,:m])
        flat=int(np.argmax(scores))
        scale=6*sqrt(length)
        score=float(scores.flat[flat]/scale)
        if score>best:
            best=score
            starts=[int(k) for k in np.unravel_index(flat,scores.shape)]
            best_length=length
            profiles=[scores.max(axis=tuple(j for j in range(4) if j!=a))/scale
                      for a in range(4)]
            baseline=float(np.median(np.concatenate(profiles)))
    if not np.isfinite([best,baseline]).all():
        raise ArithmeticError('nonfinite score')
    return dict(starts=starts,length=best_length,score=best,baseline=baseline,
                prominence=best-baseline)


def search(data):
    x=normalize(data)
    if x.shape[1]!=40:
        raise ValueError('expected 40 bins')
    return optimize(x,12,28)


def oracle(x,lo,hi):
    # Slow direct enumeration for tiny artificial examples only.
    best=-np.inf
    for length in range(lo,hi+1):
        starts=range(x.shape[1]+1-length)
        values={}
        for loc in product(starts,repeat=4):
            values[loc]=sum(float(np.dot(x[a,loc[a]+j],x[b,loc[b]+j]))
                            for j in range(length) for a,b in PAIRS)/(6*sqrt(length))
        win=max(values,key=values.get)
        if values[win]>best:
            best=values[win]
            where,span=list(win),length
            base=float(np.median([max(v for k,v in values.items() if k[a]==u)
                                  for a in range(4) for u in starts]))
    return where,span,best,base


def self_test():
    rng=np.random.default_rng(10053)
    for raw in [rng.normal(size=(4,7,3)),np.ones((4,7,1)),
                rng.integers(0,2,size=(4,7,1)).astype(float)]:
        x=normalize(raw)
        direct=oracle(x,2,5)
        result=optimize(x,2,5)
        if result['starts']!=direct[0] or result['length']!=direct[1]:
            raise AssertionError('winner')
        np.testing.assert_allclose([result['score'],result['baseline']],direct[2:],atol=1e-12)
    for x in [np.ones((4,40,1)),np.tile([1.,-1.],(4,20))[:,:,None]]:
        if abs(search(x)['prominence'])>1e-12:
            raise AssertionError('uniform agreement has no localized peak')
    print('direct enumeration, tied starts and uniform controls passed')


if __name__=='__main__':
    self_test()
