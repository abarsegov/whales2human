"""S108 deterministic examples with artificial frames and permutation fixtures only."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s108_common import ARMS,SUPPORT,K,encode,tab
from s108_lock import STEP,grid,kernel_data,window
from s108_score import center,dot,rank_metrics,decision,signed


def main():
    t=grid(0)
    assert np.all(np.diff(t)==STEP)
    at=t[np.arange(10,310,10)]+(np.arange(30)%2)*(STEP//2)
    g=np.random.default_rng(888)
    f=g.standard_normal((459,11))
    for width in [5,6]:
        ix,mask,basis,sinc,size=window(t,at,width)
        assert set(size)=={5,6}
        assert np.array_equal(ix[1],np.arange(18,18+width))
        m,_=kernel_data(t,at,f,f,np.ones((30,1)),g.normal(size=(30,4)),width)
        assert all(np.linalg.eigvalsh(v).min()>-1.e-9 for v in m)
        assert np.max(abs(m[:3]-m[3:6]))<1.e-10
        assert np.max(abs(m[0]-m[1]-m[2]))>1.e-4
        assert np.allclose(np.diag(m[0]),np.square(mask*f[ix]).sum((1,2)))
        assert abs(sinc[0,width])>1.e-3
        for k in range(30):
            assert np.allclose(sinc[k*width:(k+1)*width,k*width:(k+1)*width],np.eye(width))
    v=g.normal(size=(30,7))
    w,bad=center(v@v.T)
    u,_=center((v+3)@(v+3).T)
    assert not bad and np.allclose(u,w) and np.max(abs(w.sum(0)))<1.e-11
    assert np.isclose(dot(w,u),1) and center(np.ones((30,30)))[1]
    y=np.stack([np.arange(30)-14.5,g.permutation(np.arange(30)-14.5)])
    q,bad=center(y[:,:,None]*y[:,None,:])
    data=np.broadcast_to(q[:,None,None,None],(2,2,2,len(ARMS),30,30))
    stats=rank_metrics(data,y)
    assert np.allclose(stats['physical'],1.) and np.allclose(stats['rank'],1.)
    assert stats['slot'].max()<.3
    sig=signed(data[0],y[0],77,19,11)
    assert sig.shape==(4096,2,9) and sig[0].min()>.6
    assert np.array_equal(sig,signed(data[0],-y[0],77,19,11))
    draws=[]
    results=[]
    for b in K:
        for s in SUPPORT:
            for a in ARMS:
                for d in range(24):
                    draws.append(dict(bank=b,support=s,arm=a,draw=d,physical=1. if a in 'QU' else .2,
                                      joint=int(a in 'QU')))
                results.append(dict(bank=b,support=s,arm=a,passed=int(a in 'QU')))
    rows,changes,gates=decision(draws,[],results)
    assert gates['codec_increment'] and encode(gates) and tab(rows) and tab(changes)
    assert not decision(draws,[dict(eligible=1)],results)[-1]['residual_geometry']
    print('PASS S108 sinc, mixed projections, rank, randomization and decision fixtures')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
