"""S112 deterministic fixtures using generated matrices only."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_lock import train,predict
from s112_score import orders,cross,paired,differences,aggregate,decision


def main():
    # A high-variance shared coordinate and a smaller, perfectly transferable contrast.
    v=np.linspace(-2.,2.,30)
    a=np.zeros((3,4,4,30,2))
    a[...,0]=10*v
    a[...,1]=np.arange(4)[None,:,None,None]*v
    a-=a.mean(1,keepdims=True)
    w,meta=train(a)
    assert np.allclose(w,[0,1]) and meta['leading']>0 and abs(meta['unpenalized']-1)<1.e-12
    x=np.array([np.column_stack([v,v]),np.column_stack([-v,v])])
    assert np.max(abs(predict(x,w)[0]-predict(x,w)[1]))<1.e-12
    rng=np.random.default_rng(719)
    y=rng.uniform(-5000,5000,(24,2,4,30))
    score=np.repeat(y[...,None],2,-1)
    flips=np.ones((3,48))
    flips[1,1::2]=-1
    flips[2,:]=-1
    for name in ('I','matched'):
        g,z=differences(y,score,name)
        cells,c,r=orders(g,z,'all')
        assert (paired(c,r)==1).all() and np.array_equal(cross(c,r,flips),[1.,.5,1.])
        assert (paired(c[:,::-1],r[:,::-1])==1).all()
        _,cc,rr=orders(g,-z,'all')
        assert np.array_equal(paired(cc,rr),paired(c,r))
        row,_=aggregate('H',name,'all',cells,c,r,flips)
        assert row['X']==1. and row['pooled_stable']==1.
        z[:,0,:,1]*=-1
        cells,c,r=orders(g,z,'all')
        assert not paired(c,r).any() and (cells[:,0,4]==g.shape[-1]).all()
        cells,c,r=orders(g,0*z,'all')
        assert np.all(cells[...,3]==g.shape[-1]) and not c.any() and not r.any()
    q=np.ones(24)
    assert decision(dict(U=1,T=0,H=1),dict(H=q,B=q,D=0*q))['contrasts'][1]['advantage']
    print('PASS S112 matched direction, global reversal, cross-draw counts, ties and placement fixtures')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
