"""Artificial examples for the frozen k = 3 rule. No archive access."""
from pathlib import Path
import sys
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s142_graph import membership,quantized,ticks,PERIOD,SIZE
from s142_audit import row_edges
from s142_score import adjust,scores,describe,choose,DEN,null
from s142_verify import independent,projected


def main():
    rng=np.random.default_rng(73)
    n=30
    t=np.arange(n)
    wave=np.stack([np.cos(t*.2),np.sin(t*.2)],axis=-1)
    d=quantized(wave)
    e=membership(d)
    assert np.array_equal(e,row_edges(d))
    for order in (t[::-1],rng.permutation(n)):
        assert np.array_equal(membership(quantized(wave[order])),e[np.ix_(order,order)])
    assert ticks(np.array([1,PERIOD-2]),True)[0,1]==3
    assert ticks(np.array([1,PERIOD-2]))[0,1]==PERIOD-3
    q=membership(ticks(t))
    assert q[4,2]==q[4,6]==.5 and q[4,3]==q[4,5]==1 and q[0,3]==1
    u=membership(np.zeros((n,n),np.int64))
    assert np.max(abs(u-(1-np.eye(n))*3/29))<1.e-12
    b=np.linspace(-.01,.01,30)
    popular=u+(b[:,None]/29+b[None,:])*(1-np.eye(n))
    assert np.max(abs(popular.sum(-1)-3))<1.e-12 and np.max(abs(adjust(popular)))<1.e-12
    z=np.stack([e,q,popular,u])
    assert np.max(abs(adjust(z)[...,~np.eye(n,dtype=bool)]-projected(z)[1]))<1.e-12
    a=np.broadcast_to(q,SIZE).copy()
    for i in range(12):
        x=membership(quantized(rng.normal(size=(30,5))))
        a[0,:,:,i]=x
    mat=scores(a)
    assert np.array_equal(mat,independent(a))
    matched=mat[0,0,0,0,1]
    assert describe(matched)[2]>.5 and describe(np.roll(matched,1,axis=1))[2]<0
    assert describe(mat[5,0,0,0,1])[2]==0
    perms=np.stack([np.arange(12),np.arange(11,-1,-1)])
    assert null(matched,perms)==1 and null(mat[5,0,0,0,1],perms)==2
    h=DEN//50
    good=[h,h,1638,[1]*4,h//2,DEN//20,1638]
    assert choose(*good)=='pass'
    for i,bad in enumerate([h-1,h-1,1639,[1,1,0,1],h//2+1,DEN//20-1,1639]):
        cell=good.copy()
        cell[i]=bad
        assert choose(*cell)==('fail' if i<5 else 'inconclusive')
    print('PASS S142 copies, unrelated, order, ties, phase, additive popularity, alternate projection and threshold edges')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
