"""Reconstruct the frozen S139 fit and lock crossed predictions. No held outcome labels."""
from pathlib import Path
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s140_common import P,sha,read,dump,save,array,CELL,WIDTH,METHODS,checked
from s139_fit import block,labels,regression


def features(x,params):
    parts=np.split(x,len(params),axis=-1)
    return np.concatenate([(p-mu)/s for p,(mu,s) in zip(parts,params)],axis=-1)/np.sqrt(len(parts))


def calibration(ids,key):
    keys=[key,key+'S'] if key in 'HD' else ['U']
    x=[block(ids,k)[:2880].copy() for k in keys]
    pack=[]
    for a in x:
        mean=a.mean(axis=0)
        scale=float(np.sqrt(np.sum((a-mean)**2)/len(a)))
        assert scale>0
        pack.append((mean,scale))
    return features(np.hstack(x),pack),pack


def stored_params(family,archive):
    return list(zip(archive[family+'_mean'],archive[family+'_scale']))


def main():
    start=time.process_time()
    ids=checked()
    y=np.repeat(labels(12)[:,:,:,None,:],2,axis=3).ravel()
    old=np.load(P/'s139-predictions.npy',allow_pickle=False)
    out=np.empty((4,*CELL))
    params={}
    with np.load(P/'s140-cells.npz',allow_pickle=False) as z:
        for key in 'HDU':
            train,pack=calibration(ids,key)
            names=('U','W') if key=='U' else (key,)
            rows=[train]
            for m in names:
                params[m+'_mean']=np.stack([mu for mu,s in pack])
                params[m+'_scale']=np.asarray([s for mu,s in pack])
                rows.append(features(z[m].reshape(-1,WIDTH[m]),pack))
            x=np.vstack(rows)
            del rows
            result=regression(x,y)
            del x
            for m,pred in zip(names,np.split(result,len(names))):
                out[METHODS.index(m)]=pred.reshape(CELL)
    assert np.isfinite(out).all()
    worst=0.
    for a,side,i in np.ndindex(3,2,2):
        p=out[a,side,...,i,i]
        ref=old[a,...,2*side+i]
        worst=max(worst,float(np.max(abs(p-ref))))
    assert worst<=1.e-7
    assert np.max(abs(out[2:,...,0,:]-out[2:,...,1,:]))<=1.e-7
    assert np.max(abs(out[2,...,2]-out[3,...,2]))<=1.e-7
    save('s140-predictions.npy',array(out))
    with (P/'s140-scales.npz').open('xb') as stream:
        np.savez(stream,**params)
    obj=dict(cells=sha('s140-cell-lock.json'),predictions=sha('s140-predictions.npy'),
             scales=sha('s140-scales.npz'),methods=METHODS,shape=list(out.shape),diagonal_error=worst)
    save('s140-lock.json',dump(obj))
    print('PASS S140 sealed predictions',sha('s140-lock.json'),'diagonal',worst,
          'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
