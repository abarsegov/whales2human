"""Analytic examples without opening any recorded scores."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s113_score import comparisons,strata,conditional,contact,endpoints,ARMS,N


def test():
    y=np.arange(1,31)*160.*np.tile([1,-1],15)
    m=abs(y)
    k=np.floor(3*m/5000)
    ones=np.ones_like(m)
    offset=m+20000*np.sign(y)
    sign=np.sign(y)
    a=np.stack([m,-m,y,k,offset,sign,m,ones,m])
    b=a.copy()
    b[6]=-m
    b[8]=ones
    h,l,g,bins,side,z,tie=comparisons(y,np.stack((a,b),axis=-1))
    counts,bounds=strata(g,side,z,tie)
    assert np.array_equal(k,bins)
    assert np.array_equal(bounds[[0,1]],np.eye(2))
    assert not bounds[[2,4,5,6,7,8]].any()
    assert np.array_equal(counts[0,:,4,1]>0,[True,True,False,True])
    assert (counts[0,:,6,4]==counts[0,:,6,0]).all()
    assert (counts[0,:,7:,3]==counts[0,:,7:,0]).all()
    assert contact(bounds[0],bounds[1])==0 and contact(bounds[1],bounds[1])==1
    assert counts[1,:,0,0].sum()==29 and (counts[1,:,0,0]==0).sum()==2
    for t in range(2):
        obs,rand,den=conditional(h,l,bins,side,z,t,0)
        assert den[0]==den[1]>0
        assert np.allclose(obs[[0,1,2,4,5,6,7,8]],[1,-1,0,1,0,0,0,0])
        assert np.allclose(rand[:,0],-rand[:,1])
        assert np.max(abs(rand[:,0]))<1.
        if t==1:
            assert obs[3]==0 and not rand[:,3].any()
    try:
        strata(g,side*0,z,tie)
    except AssertionError:
        pass
    else:
        raise AssertionError('missing stratum accepted')
    n=len(ARMS)
    v=np.zeros((48,n,2))
    v[:24,:,0]=v[24:,:,1]=1.
    q,x,*_=endpoints(v,np.zeros((48,2,n)),np.zeros((2,N,n)))
    assert (q==1).all() and np.allclose(x,11/23)
    print('PASS S113 signs, offset, sparse cells, ties, flips, conditional and cross-draw fixtures')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    test()
