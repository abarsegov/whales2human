"""S99 raw feature extraction and temporal prediction lock before target access."""
from pathlib import Path
import sys
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s99_common import ARMS,TICK,sha,index as indices,load as read,put,h,matched,encode,CODE,ident
DATA=ROOT/'s99-events.npz'
LOCK=ROOT/'s99-lock.json'



def extract():
    from s99_preflight import manifest,digest
    from s99_source import grid,SHIFTS
    from s89_lock import weight,ears
    assert not any(p.exists() for p in (LOCK,DATA,ROOT/'s99-blind.npz'))
    pre=manifest()
    idx=indices()
    seal=read('s99-seal.json')
    assert seal['preflight']==sha(ROOT/'s99-preflight.json')
    assert 0<seal['seconds']<3600 and len(seal['files'])==24
    bank={}
    for d in range(24):
        path=ROOT/f's99-chunk-{d:02d}.npz'
        assert sha(path)==seal['files'][path.name]
        with np.load(path,allow_pickle=False) as z:
            assert len(z.files)==121
            h=z['projection']
            for c,j,r in np.ndindex(5,2,2):
                i=idx[d,c,j,r]
                prefix=str(i)+'_'
                k=SHIFTS[j]
                x,f,g,wh,ac=[z[prefix+n] for n in ('x','h','d','wh','ac')]
                assert x.shape==(160000,) and digest(x)==pre['pairs'][i][0]
                assert f.shape==(459,1280) and g.shape==(459,32)
                assert f.dtype==g.dtype==np.float32
                assert np.max(abs(f.astype(float)@h-z[prefix+'track']))<1e-8
                for t,key in ((wh,'wh'),(ac,'ac')):
                    assert t.dtype==np.int64 and np.all(np.diff(t)>0)
                    bank[prefix+key]=t
                for t,u,v in ((wh,'H','D'),(ac,'J','K')):
                    w=weight(grid(k),t)
                    bank[prefix+u]=w@f.astype(float)
                    bank[prefix+v]=w@g.astype(float)
                bank[prefix+'U']=ears(x,ac,k)[0] if len(ac) else np.empty((0,4))
                delta=np.diff(ac)/TICK
                bank[prefix+'T']=(np.r_[np.median(delta) if delta.size else 0.,delta][:len(ac)])[:,None]
    with DATA.open('xb') as f:
        np.savez_compressed(f,**bank)
    freeze(False)


def normalize(x):
    a=x-x.mean(1,keepdims=True)
    scale=np.linalg.norm(a,axis=(1,2))
    if min(scale)<=0.:
        return None
    z=(a/scale[:,None,None]).mean(0)
    z-=z.mean(0)
    f=np.linalg.norm(z)
    return z/f if f>0 else None


def temporal(train):
    if not train:
        return None
    dim=train[0].shape[1]
    if dim==1:
        return np.ones(1)
    left=np.vstack([v[:-1] for v in train])
    right=np.vstack([v[1:] for v in train])
    g=left.T@right
    values,V=np.linalg.eigh(-.5*(g+g.T))
    if values[-1]<=0 or values[-1]-values[-2]<=1.e-9*np.max(abs(values)):
        return None
    v=V[:,-1]
    return v*np.sign(v[abs(v).argmax()])


def anonymous():
    idx=indices()
    return [sorted(tuple(int(k) for k in row) for row in idx[:,:,:,r].reshape(-1,2)) for r in (0,1)]


def predict(z,pairs):
    # Only anonymous placement pairs and fold identities enter fitting.
    obs={}
    seen=set()
    pred={}
    for fold in pairs:
        for i,j in fold:
            assert i not in seen and j not in seen and i!=j
            seen.update([i,j])
            times=[z[f'{v}_{a}'] for v in (i,j) for a in ('wh','ac')]
            if matched(*times):
                obs[i]={a:normalize(np.stack([z[f'{v}_{a}'] for v in (i,j)])) for a in ARMS}
            else:
                obs[i]=None
    assert seen==set(range(480))
    for a in ARMS:
        good=all(row[a] is not None for row in obs.values() if row is not None)
        vectors=[temporal([obs[i][a] for i,j in fold if obs[i] is not None]) if good else None for fold in pairs]
        if any(v is None for v in vectors) or any(np.linalg.norm(obs[i][a]@vectors[1-r])==0
                for r in (0,1) for i,j in pairs[r] if obs[i] is not None):
            pred[a]=np.array([])
            continue
        pred[a]=np.stack(vectors)
        for r in (0,1):
            for i,j in pairs[r]:
                scores=np.array([]) if obs[i] is None else obs[i][a]@vectors[1-r]
                assert np.isfinite(scores).all()
                pred[f'{i}_{a}']=scores
    return pred


def freeze(check):
    pre=read('s99-preflight.json')
    assert pre['scripts']==ident(CODE)
    with np.load(DATA,allow_pickle=False) as z:
        assert len(z.files)==3840
        pred=predict(z,anonymous())
    path=ROOT/'s99-blind.npz'
    if check:
        with np.load(path,allow_pickle=False) as p:
            assert set(pred)==set(p.files) and all(np.array_equal(p[k],v) for k,v in pred.items())
    else:
        with path.open('xb') as f:
            np.savez_compressed(f,**pred)
    result=dict(events=sha(DATA),predictions=sha(path),seal=h('s99-seal.json'),preflight=h('s99-preflight.json'))
    put(LOCK.name,encode(result),check)
    print('PASS S99 blind temporal predictions',sha(LOCK))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        freeze(True) if len(sys.argv)>1 else extract()
