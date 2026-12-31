"""S97 raw feature extraction and gap lock before target access."""
from pathlib import Path
import sys
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s97_common import ARMS,TICK,sha,index as indices,load as read,models,native,put,h,matched,apply,encode
DATA=ROOT/'s97-events.npz'
LOCK=ROOT/'s97-lock.json'



def extract():
    from s97_preflight import manifest,digest
    from s97_source import grid,SHIFTS
    from s89_lock import weight,ears
    assert not any(p.exists() for p in (LOCK,DATA,ROOT/'s97-blind.json'))
    native()
    pre=manifest()
    idx=indices()
    seal=read('s97-seal.json')
    assert seal['preflight']==sha(ROOT/'s97-preflight.json')
    assert 0<seal['seconds']<3600 and len(seal['files'])==24
    bank={}
    for d in range(24):
        path=ROOT/f's97-chunk-{d:02d}.npz'
        assert sha(path)==seal['files'][path.name]
        with np.load(path,allow_pickle=False) as z:
            assert len(z.files)==97
            h=z['projection']
            for c,j,r in np.ndindex(4,2,2):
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


def predict():
    maps=models()
    idx=indices()
    pred={}
    with np.load(DATA,allow_pickle=False) as z,np.load(ROOT/'s97-acoustic.npz',allow_pickle=False) as ac:
        assert len(z.files)==3072
        for d,c,r in np.ndindex(24,4,2):
            ids=idx[d,c,:,r]
            times=[z[f'{i}_{det}'] for i in ids for det in ('wh','ac')]
            if c<3:
                prefix=f'{d}_{r}_{c}'
                for j,i in enumerate(ids):
                    assert np.array_equal(z[f'{i}_ac'],ac[prefix+f'_t{j}'])
                    assert np.max(abs(z[f'{i}_U']-ac[prefix+f'_u{j}']),initial=0.)<1.e-7
            key=f'{d}_{r}_{c}'
            if not matched(*times):
                pred[key]=np.empty((7,2,0))
                continue
            signals=[]
            for a in 'U'+ARMS:
                x=np.stack([z[f'{i}_'+('H' if a=='X' else a)] for i in ids])
                q=maps['U'][d,0] if a=='U' else maps[a][d]
                signals.append(np.stack([apply(v,x) for v in q]))
            pred[key]=np.stack(signals)
            assert np.isfinite(pred[key]).all()
    return pred


def freeze(check):
    native()
    pred=predict()
    path=ROOT/'s97-predictions.npz'
    if check:
        with np.load(path,allow_pickle=False) as p:
            assert set(pred)==set(p.files) and all(np.array_equal(p[k],v) for k,v in pred.items())
    else:
        with path.open('xb') as f:
            np.savez_compressed(f,**pred)
    result=dict(fit=h('s97-fit.json'),native=h('s97-native.json'),events=sha(DATA),predictions=sha(path),
                seal=h('s97-seal.json'),preflight=h('s97-preflight.json'))
    put(LOCK.name,encode(result),check)
    print('PASS S97 blind predictions',sha(LOCK))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        freeze(True) if len(sys.argv)>1 else extract()
