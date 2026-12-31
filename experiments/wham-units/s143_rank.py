"""Freeze full ranks, additive residuals and time-controlled residuals before comparison."""
from pathlib import Path
import sys,time
import numpy as np
from scipy.stats import rankdata
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s143_source import P,sha,dump,save,code,original,INDEX,S,N,L


def ranks(d):
    i,j=INDEX
    v=d[...,i,j].reshape(*d.shape[:-2],30,29)
    center=2*rankdata(v,axis=-1,method='average')-30
    assert np.array_equal(center,np.rint(center))
    x=np.zeros(d.shape,dtype=np.int64)
    x[...,i,j]=center.reshape(*d.shape[:-2],870).astype(np.int64)
    assert np.max(abs(x))<=28 and not np.any(x.sum(-1))
    assert np.max((x*x).sum((-2,-1)))<=L
    return x


def residual(x):
    h=x.sum(axis=-2)
    a=S*x-h[...,None]-29*h[...,None,:]
    a[...,np.arange(30),np.arange(30)]=0
    assert not np.any(a.sum(-1)) and not np.any(a.sum(-2))
    assert np.max(abs(a))<100000
    return a


def design():
    i,j=INDEX
    return np.column_stack((np.eye(30)[i],np.eye(30)[j],np.eye(29)[abs(i-j)-1]))


def trim(x):
    i,j=INDEX
    out=np.zeros_like(x,dtype=float)
    dims=np.empty(x.shape[1:-2],dtype=np.uint8)
    fixed=design()
    for at in np.ndindex(dims.shape):
        key=(slice(None),*at)
        data=x[key][:,i,j].T.astype(float)
        mat=np.column_stack((fixed,data[:,3:6]))
        q,s,_=np.linalg.svd(mat,full_matrices=False)
        used=s>s[0]*1.e-11
        dims[at]=used.sum()
        q=q[:,used]
        r=data-q@(q.T@data)
        assert np.max(abs(r[:,3:]))<=1.e-7
        out[key][:,i,j]=r.T
    return out,dims


def main():
    start=time.process_time()
    d,pins=original()
    frozen=code()
    x=ranks(d)
    a=residual(x)
    t,dim=trim(x)
    assert np.array_equal(x[5,0,0,0,0,0],x[5,1,1,-1,1,1])
    assert not np.any(x[5,:,0]-x[5,:,1])
    with (P/'s143-ranks.npz').open('xb') as f:
        np.savez_compressed(f,rank=x.astype(np.int16),adjusted=a.astype(np.int32),time=t,dimension=dim)
    save('s143-lock.json',dump(dict(inputs=pins,code=frozen,ranks=sha('s143-ranks.npz'),scale=L,
                                    adjusted_denominator=S,shape=list(x.shape))))
    print('PASS S143 sealed full ranks',sha('s143-lock.json'),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
