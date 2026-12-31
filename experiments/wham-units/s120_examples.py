"""S120 small combinatorial and likelihood checks, independent of all experiment seeds."""
from pathlib import Path
import sys
from itertools import product
from math import comb
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s120_core import weight,consensus,count,limits,raw,DEN,THRESH,f,exact


def test():
    for n in range(1,6):
        all_sub=np.array(list(product([0,1],repeat=n)))
        for v in product([-2,-1,0,1,2],repeat=n):
            d=np.array(v)
            sums=all_sub@d
            assert count(d)==int((sums<=0).sum()) and count(d,True)==int((sums<0).sum())
            assert count(-d)+count(d,True)==2**n
            z=(1.-2*all_sub)@d
            assert (z>=sum(d)).sum()==count(d)
    d=np.array([.000001,-.002,.17,-.348,.91,-.5,.003,-.003,0.])
    subs=np.array(list(product([0,1],repeat=len(d))))
    hi,lo=limits(d)
    exact_sums=subs@d
    assert hi>=(exact_sums<=0).sum()>=(exact_sums<0).sum()>=lo
    assert np.array_equal(weight(d),-weight(-d))
    assert count(np.zeros(48,int))==DEN and count(np.ones(48,int))==1
    assert count(-np.ones(48,int))==DEN and THRESH*40<DEN<(THRESH+1)*40
    assert raw(np.r_[np.ones(32),np.zeros(16)])==sum(comb(48,i) for i in range(32,49))<=THRESH
    q=np.ones((48,2,2))
    q[0,1,1]=0
    q[1,0,1]=-2
    q[2,1,0]=.05
    assert consensus(q).tolist()==[0,0,.05]+[1.]*45
    assert np.array_equal(consensus(-q),-consensus(q))
    m=np.array([.008,.02,.2,.95])
    paths=np.array(list(product([-1.,1.],repeat=4)))*m
    flips=paths[:,1:]*paths[:,:-1]<0
    p=.5+.4*f(m[1:])*f(m[:-1])
    g=.5*np.prod(np.where(flips,.9,.1),axis=1)
    s=.5*np.prod(np.where(flips,p,1-p),axis=1)
    assert abs(g.sum()-1)<1e-13 and abs(s.sum()-1)<1e-13
    gs=exact(paths)[:,0]
    assert np.max(abs(gs-np.log(g/s)))<1e-12
    likelihood=g[:,None]*s[None,:]
    odds=likelihood/(likelihood+likelihood.T)
    assert np.max(abs(2*odds-1-np.tanh((gs[:,None]-gs[None,:])/2)))<1e-12


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    test()
    print('PASS S120 subset enumeration, ties, orientation, bounds and consensus')
