"""Untrained directed neighborhoods on the archived synthetic S131 and S135 events."""
from pathlib import Path
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from s136_fit import inputs,views,read,sha,dump,save,table,array

CODE=['s142-plan.md']+['s142_'+s+'.py' for s in ('graph','audit','score','verify','examples')]
OLD={'s136_fit.py':'fb667a76162e5479a6b0341de2ff996dab808b261117b57996a57aa74947941a',
     's136_verify.py':'b4b4b03eda4f9a3d2ee921211269701e7c7aba629c55379b038a7b52ca7ad303'}
METHODS='HDUTCQ'
N=30
K=3
PERIOD=24576000
SIZE=(6,2,2,12,2,2,30,30)


def source():
    assert all(sha(n)==v for n,v in OLD.items())
    files,ids,checks=inputs()
    assert all(v['allowed']==(0 if v['panel']=='N' else 48) for v in checks)
    return {**files,**OLD},ids,checks


def pin():
    return {n:sha(n) for n in CODE}


def locked():
    files,ids,checks=source()
    lock=read('s142-lock.json')
    assert lock['code']==pin() and files==lock['inputs']
    assert lock['graphs']==sha('s142-graphs.npz') and lock['support']==sha('s142-support.csv')
    assert table(checks)==(P/'s142-support.csv').read_bytes()
    with np.load(P/'s142-graphs.npz',allow_pickle=False) as f:
        d,e=f['distance'],f['edge']
    assert d.shape==e.shape==SIZE and d.dtype==np.int64 and e.dtype==np.float64
    assert np.isfinite(e).all()
    return d,e


def quantized(x):
    norm=np.einsum('...ij,...ij->...i',x,x)
    d=norm[...,None]+norm[...,None,:]-2*(x@x.swapaxes(-1,-2))
    assert np.isfinite(d).all() and np.min(d)>-1.e-8 and np.max(d)<1.e8
    return np.rint(1.e6*d).astype(np.int64)


def ticks(t,phase=False):
    d=abs(t[...,None]-t[...,None,:])
    if phase:
        d=d%PERIOD
        d=np.minimum(d,PERIOD-d)
    return d


def membership(d):
    assert d.shape[-2:]==(N,N) and np.all(d>=0)
    assert np.array_equal(d,d.swapaxes(-1,-2)) and not np.any(np.diagonal(d,axis1=-2,axis2=-1))
    a=d.copy()
    a[...,np.arange(N),np.arange(N)]=np.iinfo(np.int64).max
    third=np.partition(a,K-1,axis=-1)[...,K-1,None]
    strict=a<third
    same=a==third
    e=strict.astype(float)+same*((K-strict.sum(-1,keepdims=True))/same.sum(-1,keepdims=True))
    assert np.max(abs(e.sum(-1)-K))<1.e-12 and np.all((e>=0)&(e<=1))
    assert not np.any(np.diagonal(e,axis1=-2,axis2=-1))
    return e


def generate(ids):
    distances=np.empty(SIZE,dtype=np.int64)
    for s,n in enumerate((131,135)):
        for a,m in enumerate('HDU'):
            x=views(s,ids[s],m)[12:]
            distances[a,s]=quantized(x).swapaxes(0,1)
            del x
        with np.load(P/f's{n}-events.npz',allow_pickle=False) as z:
            t=np.stack([z[str(u)+'_wh'] for u in ids[s][12:].flat]).reshape(12,2,2,2,N)
            assert np.issubdtype(t.dtype,np.integer) and np.all(np.diff(t,axis=-1)>0)
            distances[3,s]=ticks(t).swapaxes(0,1)
            distances[4,s]=ticks(t,True).swapaxes(0,1)
        distances[5,s]=ticks(np.arange(N))
    return distances,membership(distances)


def main():
    start=time.process_time()
    data,ids,support=source()
    code=pin()
    d,e=generate(ids)
    with (P/'s142-graphs.npz').open('xb') as stream:
        np.savez_compressed(stream,distance=d,edge=e)
    save('s142-support.csv',table(support))
    save('s142-lock.json',dump(dict(code=code,inputs=data,graphs=sha('s142-graphs.npz'),
        support=sha('s142-support.csv'),methods=METHODS,shape=list(SIZE))))
    print('PASS S142 locked 1152 graphs',sha('s142-lock.json'),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
