"""Synthetic ordinal examples and exact pairing tests, no measurement input."""
from pathlib import Path
import sys
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s143_rank import ranks,residual,trim
from s143_audit import count_rank,reference
from s143_score import matrices,verdict,DEN,BASE,summarize,null
from s143_verify import independently


def main():
    rng=np.random.default_rng(57)
    i=np.arange(30)
    d=np.abs(i[None,:]-i[:,None])
    q=ranks(d)
    assert np.array_equal(q[:3,:3],[[0,-28,-26],[-27,0,-27],[-23,-27,0]])
    assert q[0,1]-q[1,0]+q[1,2]-q[2,1]+q[2,0]-q[0,2]==2
    assert np.array_equal(q,ranks(7*d+12)) and np.array_equal(-q,ranks(31-d))
    assert np.array_equal(q,count_rank(d)) and not np.any(ranks(np.zeros_like(d)))
    order=rng.permutation(i)
    assert np.array_equal(ranks(d[np.ix_(order,order)]),q[np.ix_(order,order)])
    b=np.arange(-29,30,2)
    pop=b[:,None]+29*b[None,:]
    np.fill_diagonal(pop,0)
    assert not np.any(residual(pop))
    points=rng.integers(-50,51,size=(6,3,30))
    y=abs(points[...,None]-points[...,None,:])
    y[5]=d
    y[2]=y[4]
    x=ranks(y)
    assert np.array_equal(count_rank(y),x)
    a=residual(x)
    t,dim=trim(x)
    ar,v,r=reference(x)
    assert np.array_equal(ar,a) and np.array_equal(dim,r)
    assert np.max(abs(t-v))<=1.e-8 and np.max(abs(t[2:]))<=1.e-7
    draws=rng.normal(size=(12,30))
    wave=ranks(abs(draws[:,:,None]-draws[:,None,:]))
    assert np.all(np.sum(wave**2,axis=(-1,-2))==243600)
    data=np.broadcast_to(q,(6,2,2,12,2,2,30,30)).copy()
    data[0,:,0]=wave[:,None,None,:,:]
    data[0,:,1]=-wave[:,None,None,:,:]
    data[1,0]=data[0,0]
    data[1,1]=data[0,1,::-1]
    val,ctrl=matrices(data,residual(data),np.zeros_like(data,float))
    other,c=independently(data,np.zeros_like(data,float))
    assert np.array_equal(val,other) and np.array_equal(ctrl,c)
    # Only F was swapped. Across renderings one factor flips, within F both do.
    assert np.array_equal(val[0,4,:4],-val[1,4,:4])
    assert np.array_equal(val[0,4,4:],val[1,4,4:]) and not np.any(val[2:,4])
    mat=val[0,4,0,0]
    assert summarize(mat,2*BASE)[0]==2 and summarize(np.roll(mat,1,0),2*BASE)[2]<0
    perms=np.stack([np.arange(12),np.arange(11,-1,-1)])
    assert null(mat,perms)==1 and null(val[5,4,0,0],perms)==2
    lim=DEN//50
    ok=[lim,1638,1,[1]*4,[1,1],[0,lim//2],.01,DEN//20,1638]
    assert verdict(*ok)['result']=='pass'
    for j,u in enumerate([lim-1,1639,0,[1,0,1,1],[0,1],[0,lim//2+1],.00999,DEN//20-1,1639]):
        test=ok.copy()
        test[j]=u
        assert verdict(*test)['result']==('fail' if j<7 else 'inconclusive')
    print('PASS S143 ordinal cycle, ties, affine, reversal, copying, relabeling, additive and time effects, identity, sign and thresholds')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
