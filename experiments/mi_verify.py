"""Independent numerical check of MI after the scores. Reuse the verified PT input only."""
import os
os.environ['OPENBLAS_NUM_THREADS'] = '1'
from pathlib import Path
import json
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pt_read import inventory


def dataset(stream, two_sided):
    duration = stream.frames//1920
    indices = np.arange(duration//64+1)*64 + 16
    indices = indices[indices+32<=duration]
    positions = np.arange(16)[None,:]+indices[:,None]
    centers = positions.ravel()
    def marked(role):
        ticks = np.array([t//32 for t,c in stream.points if c==role], dtype=int)
        return np.isin(np.arange(duration),ticks).astype(float)
    a,b = marked(0),marked(1)
    y = b[centers].copy()
    a[centers] = b[centers] = np.nan
    span = np.r_[np.arange(-16,0),np.arange(16,32)] if two_sided else np.arange(-16,0)
    ids = np.repeat(indices[:,None]+span[None,:],16,axis=0)
    offset = ids-centers[:,None]
    def summary(x):
        f = x[ids]
        assert np.isfinite(f).all()
        cols = [f.mean(axis=1)]
        for period in [2,3,4,6,8,12,16]:
            use = offset%period==0
            cols.append((f*use).sum(axis=1)/np.maximum(1,use.sum(axis=1)))
        return cols
    own = [np.ones(len(y)),*summary(b),b[centers-16],(centers%64-16)/15]
    partner = [np.where(centers%64>16,a[np.maximum(0,centers-17)],0)]
    if two_sided:
        own.append(b[centers+16])
        partner.append(np.where(centers%64<31,a[np.minimum(duration-1,centers+17)],0))
    design = np.column_stack(own+summary((a+b)/2)+partner)
    assert np.isfinite(design).all()
    return design,y,len(own)


def fitted(x,y):
    pen = np.full(x.shape[1],2.)
    pen[0] = .01
    def objective(beta):
        eta=x@beta
        dev=np.sum(np.logaddexp(0,eta)-y*eta)+.5*np.sum(pen*beta**2)
        return dev,x.T@(expit(eta)-y)+pen*beta
    x0 = np.zeros(x.shape[1])
    result = minimize(objective,x0,jac=True,method='BFGS',options={'gtol':1e-7,'maxiter':400})
    assert np.max(abs(result.jac)) < 1e-4
    return result.x


def check(path, results):
    source = [s for s in inventory(path) if s.panel=='core']
    expected = json.loads((results/'mi_real.json').read_text())
    for mode in ('forecast','interpolation'):
        data = [(s.day,*dataset(s,mode=='interpolation')) for s in source]
        for row in expected[mode]['days']:
            test = row['day']
            def subset(flag):
                a,b,c=zip(*[(u,v,w) for d,u,v,w in data if (test==d)==flag])
                return np.vstack(a),np.concatenate(b),c[0]
            xr,yr,n=subset(False)
            xt,yt,_=subset(True)
            assert len(yt)==row['bins'] and int(yt.sum())==row['hits']
            losses=[]
            for size in (n,n+8,xt.shape[1]):
                coeff=fitted(xr[:,:size],yr)
                pred=np.clip(expit(xt[:,:size]@coeff),1e-5,1-1e-5)
                losses.append(-np.mean(np.log2(np.where(yt,pred,1-pred))))
            delta=max(abs(np.array(row['loss_own_baseline_augmented'])-losses))
            print(mode,test,len(yt),int(yt.sum()),'maximum absolute loss difference',f'{delta:.3g}')
            assert delta < 1e-7


if __name__=='__main__':
    check(Path(sys.argv[1]),Path(sys.argv[2]))
