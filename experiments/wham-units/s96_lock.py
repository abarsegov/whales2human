"""S96 raw feature extraction and gap lock before target access."""
from pathlib import Path
import sys
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s96_gap import TICK,DATA,LOCK,freeze,sha,indices,read
from s96_preflight import manifest,digest
from s96_source import grid,SHIFTS
from s89_lock import weight,ears


def extract():
    assert not any(p.exists() for p in (LOCK,DATA,ROOT/'s96-blind.json'))
    pre=manifest()
    idx=indices()
    seal=read('s96-seal.json')
    assert seal['preflight']==sha(ROOT/'s96-preflight.json')
    assert 0<seal['seconds']<3600 and len(seal['files'])==24
    bank={}
    for d in range(24):
        path=ROOT/f's96-chunk-{d:02d}.npz'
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


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        extract()
