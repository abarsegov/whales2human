"""S104 deterministic algebra and decision fixtures without archived observations."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s104_lock import train
from s104_common import encode,tab
from s104_score import measure,lag,test,analysis,matched,ALL


def main():
    y=np.arange(30)-14.5
    w=(y**2-np.mean(y**2))
    w*=np.linalg.norm(y)/np.linalg.norm(w)
    x=np.stack([np.column_stack([y,.5*j*w]) for j in (-1.,1.,1.,-1.)])
    v,info=train([x,x])
    assert np.allclose(v,[1,0]) and abs(info['leading']-.8/1.3)<1.e-12
    perm=np.random.default_rng(1).permutation(30)
    v2,alt=train([100*x[:,perm],.001*x[:,perm]])
    assert np.allclose(v2,v) and abs(alt['leading']-info['leading'])<1.e-12
    assert train([x[:,:,:1]])[1]['gap'] is None
    try:
        train([x[:,:,1:]])
    except AssertionError:
        pass
    else:
        raise AssertionError('nonpositive optimum')
    t=.1*np.stack([y,-y,w,-w])
    signal=np.repeat(t[:,None,:],4,axis=1)
    shared=np.repeat(signal[0:1],4,axis=0)
    row=matched(signal+.25*shared,t)
    assert row['success']==1 and row['orientation']==1 and row['correlation']>.99999
    assert matched(-signal,t)['orientation']==-1
    assert matched(shared,t)['correlation'] is None
    assert matched(shared,t)['success']==matched(10*shared+signal,t)['success']==0
    flip=signal.copy()
    flip[:,1,:]*=-1
    assert matched(flip,t)['orientation']==matched(flip,t)['success']==0
    assert matched(signal[:,:2],t)['success']==1
    b=measure(x@v,t[0])
    assert b['single']>.99999 and b['rho']>.99999
    assert measure((x@v)[:2],t[0])['opposite'] is None
    assert test([-1,0,1,1])==(2,1,.5)
    assert lag((-1.)**np.arange(30))==(1.,1.,0.)
    inds=[(bank,r,a,d) for bank in (102,99) for r in (0,1) for a in ALL for d in range(24)]
    data={(bank,r,a,c,d):dict(b) for bank,r,a,d in inds for c in 'GCSI'}
    paired={i:row for i in inds}
    for bank,r,a,d in inds:
        if a=='H' and bank==99:
            data[bank,r,a,'I',d]['sign']=-1.
    rows,gates=analysis(data,[],paired)
    assert len(rows['order'])==64 and len(rows['matched'])==32 and not gates['robust'] and not gates['candidate']
    assert not any(x['transfer'] for x in gates['by_bank_and_fold'])
    assert encode(gates) and all(tab(z) for z in rows.values())
    print('PASS S104 reproducibility, shared nuisance, sign and decision fixtures')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
