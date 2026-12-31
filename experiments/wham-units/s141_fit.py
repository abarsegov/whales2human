"""One reconstruction per method of the S139 kernel readout on A draws 0 to 11."""
from pathlib import Path
import sys,time
import numpy as np
from scipy.linalg import cho_factor,cho_solve
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s139_fit import labels
from s140_fit import calibration
from s141_common import P,sha,dump,save,array,sealed,standardized,SHAPE,WIDTH,METHODS,TOL


def make_reader(x,y):
    square=np.einsum('ij,ij->i',x,x)*.5
    def gram(a):
        g=a@x.T
        g-=square[None,:]
        g-=np.einsum('ij,ij->i',a,a)[:,None]*.5
        return np.exp(np.minimum(g,0.))
    k=gram(x)
    k[np.diag_indices(len(y))]=1.01
    mu=y.mean()
    coef=cho_solve(cho_factor(k,lower=True),y-mu)
    def predict(q):
        flat=q.reshape(-1,x.shape[1])
        return (gram(flat)@coef+mu).reshape(q.shape[:-1])
    return predict


def main():
    start=time.process_time()
    ids,old=sealed()
    y=np.repeat(labels(12)[:,:,:,None,:],2,axis=3).ravel()
    assert y.shape==(2880,)
    out=np.empty((2,*SHAPE))
    with (np.load(P/'s140-cells.npz',allow_pickle=False) as prior,
          np.load(P/'s141-cells.npz',allow_pickle=False) as cross,
          np.load(P/'s140-scales.npz',allow_pickle=False) as scale):
        for a,m in enumerate(METHODS):
            x,params=calibration(ids,m)
            assert x.shape==(2880,WIDTH[m])
            for (mu,s),v,t in zip(params,scale[m+'_mean'],scale[m+'_scale'],strict=True):
                assert np.max(abs(mu-v))<=TOL and abs(s-t)<=TOL
            predict=make_reader(x,y)
            orig,extra=prior[m],cross[m]
            for key in np.ndindex(2,12,2):
                out[(a,*key)]=predict(standardized(orig,extra,key,m,scale))
            del orig,extra,predict
    assert np.isfinite(out).all()
    err=float(np.max(abs(out[...,[0,3]]-old.swapaxes(-1,-2))))
    assert err<=TOL
    save('s141-predictions.npy',array(out))
    lock=dict(cells=sha('s141-cell-lock.json'),methods=METHODS,predictions=sha('s141-predictions.npy'),
              shape=list(out.shape),diagonal_error=err)
    save('s141-lock.json',dump(lock))
    print('PASS S141 sealed predictions',sha('s141-lock.json'),'diagonal',err,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
