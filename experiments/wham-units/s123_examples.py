"""S123 path marginalization and sign fixtures. No archived observations."""
from pathlib import Path
from itertools import product
from collections import defaultdict
import sys,math
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s123_info import f,binary,gap_table
from s123_score import report,consensus,tails,RANGES,contrast


def hidden(m,c):
    h=f(m)
    use=m>c
    smooth=.5+.4*h[1:]*h[:-1]
    observed=defaultdict(lambda:np.zeros(2))
    for pattern in product([1,-1],repeat=len(m)):
        path=np.array(pattern)
        flips=path[1:]!=path[:-1]
        g=np.where(flips,.9,.1).prod()/2
        s=np.where(flips,smooth,1-smooth).prod()/2
        observed[tuple(path[use])]+=np.array([g,s])
    assert np.max(abs(sum(observed.values())-1))<1.e-13
    exact=sum(g*math.log(g/s) for g,s in observed.values())
    ids=np.flatnonzero(use)
    expected=0.
    for i,j in zip(ids,ids[1:]):
        r=.8**(j-i)
        expected+=binary(r,r*h[i]*h[j]*(h[i+1:j]**2).prod())
    assert abs(exact-expected)<1.e-12


def test():
    for n in range(2,8):
        m=np.array([.4,.003,.117,.8,.076,.002,.56])[:n]
        for c in [0,.025,.2,.5,1]:
            hidden(m,c)
    assert np.allclose(gap_table(1.),0.)
    assert abs(gap_table(0.,4).sum()-3*gap_table(0.,2).sum())<1.e-12
    for n in range(1,9):
        for k in range((n+1)//2,n+1):
            prob=sum(abs(sum(s))>=2*k-n for s in product([-1,1],repeat=n))/2**n
            p,_,ok=tails(n,k)
            assert abs(float(p)-prob)<1.e-12 and (prob<=.0125)==ok
    assert report(np.zeros(7))['accuracy'] is None
    assert consensus(np.array([[1,-1,1,0],[-1,-1,2,1]])).tolist()==[0,-1,1,0]
    m=np.array([125,126,250,251,1000,1001,4999])
    assert [int(((m>l)&(m<=r)).sum()) for a,l,r in RANGES if a=='bin']==[1,2,2,2]
    m=np.tile([1,5000],720)
    v=np.tile([0,1],720)
    assert contrast(v,m)[0]['passed']==1 and contrast(-v,m)[0]['passed']==0
    print('PASS S123 exhaustive hidden signs, boundaries, exact tails, abstention and contrasts')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    test()
