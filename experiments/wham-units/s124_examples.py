"""S124 toy cases only. No archive or simulated study paths."""
from pathlib import Path
from itertools import product
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import s124_channel as h
from s124_score import summary


def explicit(r,t):
    total=0.
    for x in product([-1,1],repeat=len(r)):
        hidden=np.array(x)
        total+=np.prod(1+hidden*r)*np.prod(1+t*hidden[:-1]*hidden[1:])
    return np.log(total/(2**len(r)))


def main():
    t=np.array([-.8,-.42,-.89])
    r=np.array(list(product([-1.,-.3,0.,.3,1.],repeat=4)))
    got=h.forward(r,t)
    ref=np.array([explicit(z,t) for z in r])
    assert np.max(abs(got-ref))<1e-12
    assert np.array_equal(h.forward(-r,t),got)
    assert h.forward(np.zeros(4),t)==h.marginal(np.zeros(4),t)==0
    assert abs(h.forward(np.array([1.,0.,0.,-1.]),t)-np.log(1-np.prod(t)))<1e-14
    assert h.marginal(np.array([1.,0.,0.,-1.]),t)==0
    toy=np.broadcast_to(r[:16].reshape(4,4,4),(5,4,4,4))
    out=h.fixed_scores(toy,np.tile(t,(4,1)))
    assert out.shape==(6,3,4) and np.array_equal(out[3],out[5])
    assert np.max(abs(out[0,0]-(h.forward(toy[0,0],np.full(3,-.8))-h.forward(toy[0,0],t)
                             -h.forward(toy[0,1],np.full(3,-.8))+h.forward(toy[0,1],t))))<1e-12
    y=np.array([[125.,250.,-1000.],[3400.,-4200.,-12.]])
    v=np.array([[0,0,-1],[-1,1,0]])
    assert h.strata(y).tolist()==[[0,1,2],[3,3,0]]
    assert h.statistic(v[None],y).tolist()==[[1,0,2,1,0,1]]
    assert h.permutations(v,y,5)[:,1].max()<=1
    assert h.permutations(np.ones_like(v),y,7).sum()==0
    assert [r['p'] for r in h.detect(np.array([[1]*6,[0]*6,[0]*6,[0]*6]))]==[.25]*2+[.5]*4
    x=np.array([-100.,-.5,0.,.5,100.])
    assert h.weight(x).tolist()==[-16,-4,0,4,16]
    for a in [[0,1,-2,-2,5],[0]*4,[-16,16],[-3,3,3,3,0]]:
        got=h.count(np.array(a))
        assert got==sum(np.dot(x,np.abs(a))>=sum(a) for x in product([-1,1],repeat=len(a)))
    q=np.full((h.R,6,3),h.DEN,dtype=np.int64)
    q[:,0,:2]=1
    power,null,comp,gate=summary(q,[dict(reject=1)])
    assert gate['archive_rejected'] and gate['controls'] and gate['adequate']['E']
    assert not gate['adequate']['B'] and not any(z['reject'] for z in comp)
    print('PASS S124 exhaustive signs, gaps, channel, edge cases and swaps')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
