"""Only audio and the frozen encoder outputs, never simulation metadata."""
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
ARMS='HDJKUBT'


def geometry(x):
    n=len(x)
    assert x.ndim==2 and np.isfinite(x).all()
    if n<2:
        return np.empty((0,0))
    centered=x-x.mean(axis=0)
    g=centered@centered.T
    scale=np.linalg.norm(g)
    if scale<1e-12:
        return np.empty((0,0))
    g/=scale
    v=np.diag(g)
    d=v[:,None]+v[None,:]-g-g.T
    assert d.min()>-1.e-10 and np.max(abs(d-d.T))<1e-10
    return d


def nearest(times):
    if len(times)<2:
        return np.zeros((len(times),1))
    gaps=np.diff(np.asarray(times,dtype=np.int64))
    assert np.all(gaps>0)
    return np.minimum(np.r_[gaps[0],gaps],np.r_[gaps,gaps[-1]])[:,None].astype(float)/88200


def capture(x,hf,df,projection,ticks,origin):
    from s61_features import features,weights
    from s61_audit import contrast
    from s80_bands import native4
    from scipy.spatial.distance import cdist
    track,times,grams,acoustic,b,errors=features(x,hf,df,projection,ticks,origin)
    result=dict(wh=np.array(times,np.int64),ac=np.array(acoustic,np.int64),track=track)
    vectors=[]
    worst=max(errors)
    for ts in (times,acoustic):
        for feats in (hf,df):
            v=weights(ticks,ts)@feats
            err=float(np.max(abs(v-contrast(feats,ticks,ts)),initial=0))
            assert err<1e-8
            worst=max(worst,err)
            vectors.append(v)
    for v,g in zip(vectors,grams):
        np.testing.assert_allclose(v@v.T,g,atol=1e-8,rtol=1e-9)
    vectors.extend([native4(x,acoustic,origin),b[:,None],nearest(acoustic)])
    for a,v in zip(ARMS,vectors):
        d=geometry(v)
        y=np.linalg.qr(v.T,mode='r').T if a in 'HJ' else v
        np.testing.assert_allclose(y@y.T,v@v.T,atol=1e-8,rtol=1e-9)
        if d.size:
            z=y-y.mean(axis=0)
            q=cdist(y,y,'sqeuclidean')/np.linalg.norm(z@z.T)
            gap=float(abs(d-q).max())
            assert gap<1e-10
            worst=max(worst,gap)
        result['x'+a]=y
        result['d'+a]=d
    return result,float(worst)
