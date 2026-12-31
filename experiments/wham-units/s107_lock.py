"""S107 supervised S102 fit and transfer lock. S99 label file is hashed only."""
from pathlib import Path
import sys,time
import numpy as np
from scipy.linalg import cho_factor,cho_solve
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s107_common import ROOT,ARMS,K,anonymous,index,load,inputs,encode,put,h,supported

DIMS=dict(H=1280,D=32,U=4,T=1)


def perm(d,r):
    rng=np.random.Generator(np.random.PCG64([261231106,d,r]))
    while True:
        k=rng.permutation(30)
        if np.all(k!=np.arange(30)):
            return k


def maps(bank):
    ids=index(bank)
    out=np.empty((240*len(K[bank]),30),dtype=int)
    for d,r in np.ndindex(24,2):
        rng=np.random.Generator(np.random.PCG64([261231107,bank,d,r]))
        while True:
            seq=rng.permutation(30)
            if np.all(seq!=np.arange(30)):
                out[ids[d,:,:,r]]=seq
                break
    return out


def fit(x,y,width):
    assert len(x)==len(y) and x.shape[1]%width==0
    mu=x.mean(0)
    off=y.mean()
    xc=x-mu
    scatter=xc.T@xc
    penalties=.01*np.diag(scatter).reshape(-1,width).mean(1)
    assert min(penalties)>0
    scatter.flat[::scatter.shape[0]+1]+=np.repeat(penalties,width)
    w=cho_solve(cho_factor(scatter,lower=True),xc.T@(y-off))
    b=off-mu@w
    assert np.isfinite(w).all() and np.isfinite(b)
    return w,float(b),penalties.tolist()


def layout(bank,z):
    n=240*len(K[bank])
    assert len(z.files)==8*n
    counts={name:np.full(n,-1,dtype='i4') for name in ('wh','ac')}
    ready=np.zeros(n,dtype=bool)
    for fold in anonymous(bank):
        for g in fold:
            stamps=[]
            for i in g:
                for name in counts:
                    assert counts[name][i]<0
                    t=z[f'{i}_{name}']
                    counts[name][i]=len(t)
                    stamps.append(t)
            if supported(stamps):
                assert len(stamps[0])==30
                ready[list(g)]=True
    assert all((v>=0).all() for v in counts.values())
    return ready,counts


def assignments(mask):
    truth=load('s102-truth.json')
    idx=index(102)
    assert np.array_equal(idx,truth['index'])
    target=np.full((len(mask),30,2),np.nan)
    for d,r in np.ndindex(24,2):
        shuffle=perm(d,r)
        for c in range(4):
            y=np.asarray(truth['settings'][d][r]['delays'][c])*1000
            assert y.shape==(30,) and max(abs(y))<=5000 and mask[idx[d,c,:,r]].all()
            target[idx[d,c,:,r]]=np.stack([y,y[shuffle]],axis=1)
    active=np.isfinite(target).all(axis=(1,2))
    assert active.sum()==768
    return active,target[active].reshape(-1,2)


SPEC={'H':('H','ds'),'B':('H','d'),'M':('H','s'),'P':('H','dp'),
      'V':('H','ds'),'D':('D','ds'),'E':('D','d'),'U':('U','d'),'T':('T','d')}


def design(z,cache,bank,name,mask):
    a,blocks=SPEC[name]
    width=DIMS[a]
    data=np.empty((int(mask.sum()),30,len(blocks)*width))
    swaps=maps(bank) if name=='P' else None
    for row,i in enumerate(np.flatnonzero(mask)):
        for col,block in enumerate(blocks):
            u=z[f'{i}_{a}'] if block=='d' else cache[f'{bank}_{i}_{a}']
            assert u.dtype==np.float64 and u.shape==(30,width) and np.isfinite(u).all()
            data[row,:,col*width:(col+1)*width]=u if block!='p' else u[swaps[i]]
    return data.reshape(-1,data.shape[2])


def main(check):
    start=time.process_time()
    files=inputs()
    if not check:
        put('s107-fit-start.json',encode(files))
    saved={}
    report=[]
    with np.load(ROOT/'s102-events.npz',allow_pickle=False) as train,np.load(ROOT/'s99-events.npz',allow_pickle=False) as test:
        for bank,z in zip(K,[train,test]):
            valid,counts=layout(bank,z)
            saved[f'valid{bank}']=valid
            for key,v in counts.items():
                saved[f'{key}{bank}']=v
        active,y=assignments(saved['valid102'])
        held=saved['valid99']
        assert y.shape==(23040,2)
        with np.load(ROOT/'s107-cache.npz',allow_pickle=False) as cache:
            assert len(cache.files)==2880
            for name,(a,blocks) in SPEC.items():
                x=design(train,cache,102,name,active)
                w,b,reg=fit(x,y[:,int(name=='V')],DIMS[a])
                del x
                v=design(test,cache,99,name,held)
                pred=np.full((len(held),30),np.nan)
                pred[held]=(v@w+b).reshape(-1,30)
                assert np.isfinite(pred[held]).all()
                saved[name]=pred
                saved['coef'+name]=np.r_[w,b]
                report.append(dict(arm=name,dim=len(w),ridge=reg,intercept=b,norm=float(np.linalg.norm(w))))
                del v
    assert set(ARMS)==set(x['arm'] for x in report)
    path=ROOT/'s107-blind.npz'
    if check:
        with np.load(path,allow_pickle=False) as original:
            assert set(original.files)==set(saved)
            assert all(np.array_equal(original[k],a,equal_nan=True) for k,a in saved.items())
    else:
        with path.open('xb') as f:
            np.savez_compressed(f,**saved)
    assert files==inputs()
    put('s107-lock.json',encode(dict(files=files,fit=report,predictions=h(path.name))),check)
    cpu=time.process_time()-start
    assert cpu<1800
    print('PASS S107 training and transfer lock',h('s107-lock.json'),'CPU',round(cpu,1))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
