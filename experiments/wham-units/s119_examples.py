"""S119 analytic and toy checks. No access to simulation blocks or the archive."""
from pathlib import Path
from itertools import product
from math import comb
import sys
import numpy as np
from scipy.integrate import quad
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s119_core import f,exact,normalize,g_mean,affine,kernel,points,direction
from s119_score import critical,probability


def fixtures():
    assert abs(quad(f,0,1)[0]-1)<1.e-10
    assert abs(quad(lambda x:x*f(x),0,1)[0]-.5)<1.e-10
    m=np.array([.003,.017,.072,.35,.94])
    for fn in (f,np.sign):
        prob=0.
        for signs in product([-1,1],repeat=len(m)):
            x=m*np.array(signs)
            trans=.5+.4*fn(m[:-1])*fn(m[1:])
            coin=.5*np.where(x[1:]*x[:-1]<0,trans,1-trans).prod()
            assert abs(coin-kernel(fn(x))/2**len(m))<1.e-14
            prob+=coin
        assert abs(prob-1)<1.e-13
    for n in (2,3,5):
        z=np.array([[-1,*a,1] for a in product([-.75,0,.25,1],repeat=n-2)])
        for a,g in zip(z,g_mean(z)):
            cut=np.unique(a)
            q=sum(quad(lambda v:kernel(np.sign(a-v))*(n-1)/2/(1+abs(v))**n,l,r)[0]
                  for l,r in zip(cut[:-1],cut[1:]))
            assert abs(q+.2**(n-1)*2.**(1-n)-g)<1e-12
    y=np.arange(30)
    x=np.stack([np.sin(y*3.2),np.cos(y*1.2),y%3,y%2,np.linspace(-.5,.5,30)])
    v=affine(x)
    for t in (x[:,::-1],2.5*x+7,-1.7*x+4,-x,x*1.e-4):
        assert abs(affine(t)-v).max()<1.e-9
    assert np.max(abs(exact(x)-exact(-x)))<1.e-10
    for k in (16,32):
        r,t,w=points(30,k)
        assert abs(w.sum()-1)<1.e-12 and abs(w@r-29/31)<1.e-12
        assert abs(w@t)<1.e-12 and (abs(t)+r<=1).all()
    assert direction(np.array([0.,1.e-10,-1.e-9,-2.e-9,1.])).tolist()==[0,0,0,-1,1]
    assert probability(0)[0]==0 and probability(16384)[2]==1
    for n in [48,192,768]:
        k=critical(n)
        s=sum(comb(n,j) for j in range(k,n+1))
        assert 40*s<=2**n<40*(s+comb(n,k-1))
    try:
        normalize(np.ones((1,30)))
    except AssertionError:
        pass
    else:
        raise AssertionError('Flat input accepted')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    fixtures()
    print('PASS S119 sign enumeration, kernel, affine invariance, ties, integration and critical tails')
