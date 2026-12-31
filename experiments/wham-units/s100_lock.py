"""S100 raw feature extraction and fixed instrument lock before target access."""
from pathlib import Path
import sys
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s100_common import ARMS,TICK,sha,index as indices,load as read,put,h,matched,encode,CODE,ident,OLD,directions
DATA=ROOT/'s100-events.npz'
LOCK=ROOT/'s100-lock.json'



def extract():
    from s100_preflight import manifest,digest
    from s100_source import grid,SHIFTS
    from s89_lock import weight,ears
    assert not any(p.exists() for p in (LOCK,DATA,ROOT/'s100-blind.npz'))
    pre=manifest()
    idx=indices()
    seal=read('s100-seal.json')
    assert seal['preflight']==sha(ROOT/'s100-preflight.json')
    assert 0<seal['seconds']<3600 and len(seal['files'])==24
    bank={}
    for d in range(24):
        path=ROOT/f's100-chunk-{d:02d}.npz'
        assert sha(path)==seal['files'][path.name]
        with np.load(path,allow_pickle=False) as z:
            assert len(z.files)==145
            h=z['projection']
            for c,j,r in np.ndindex(6,2,2):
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


def anonymous():
    return sorted(tuple(int(i) for i in row) for row in indices().transpose(0,1,3,2).reshape(-1,2))


def predict(z,pairs):
    weights=directions()
    pred={}
    assert sorted(v for pair in pairs for v in pair)==list(range(576))
    for i,j in pairs:
        times=[z[f'{v}_{a}'] for v in (i,j) for a in ('wh','ac')]
        if not matched(*times):
            pred[str(i)]=np.empty((len(ARMS),2,0))
            continue
        rows=[]
        for a in ARMS:
            x=normalize(np.stack([z[f'{v}_{a}'] for v in (i,j)]))
            rows.append(weights[a]@x.T if x is not None else np.zeros((2,len(times[0]))))
        pred[str(i)]=np.stack(rows)
        assert np.isfinite(pred[str(i)]).all()
    return pred


def freeze(check):
    pre=read('s100-preflight.json')
    assert pre['scripts']==ident(CODE)
    with np.load(DATA,allow_pickle=False) as z:
        assert len(z.files)==4608
        pred=predict(z,anonymous())
    path=ROOT/'s100-blind.npz'
    if check:
        with np.load(path,allow_pickle=False) as p:
            assert set(pred)==set(p.files) and all(np.array_equal(p[k],v) for k,v in pred.items())
    else:
        with path.open('xb') as f:
            np.savez_compressed(f,**pred)
    result=dict(old=ident(OLD),events=sha(DATA),predictions=sha(path),seal=h('s100-seal.json'),preflight=h('s100-preflight.json'))
    put(LOCK.name,encode(result),check)
    print('PASS S100 locked instrument scores',sha(LOCK))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        freeze(True) if len(sys.argv)>1 else extract()
