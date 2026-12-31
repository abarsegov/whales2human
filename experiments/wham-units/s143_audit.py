"""Independent midrank counting, additive fit and full least-squares controls."""
from pathlib import Path
import sys,time
import numpy as np
from scipy.linalg import lstsq
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s143_source import sealed


def count_rank(d):
    mask=~np.eye(30,dtype=bool)
    z=np.zeros(d.shape,dtype=np.int64)
    rows=d[...,mask].reshape(-1,29)
    q=np.empty_like(rows)
    for start in range(0,len(rows),720):
        a=rows[start:start+720]
        less=(a[:,None,:]<a[:,:,None]).sum(-1)
        more=(a[:,None,:]>a[:,:,None]).sum(-1)
        q[start:start+720]=less-more
    z[...,mask]=q.reshape(*d.shape[:-2],870)
    return z


def reference(x):
    # Fit the additive design by QR. Use a separate SVD solver for the joint time projection.
    off=[(i,j) for i in range(30) for j in range(30) if i!=j]
    matrix=np.array([[int(a==i) for a in range(30)]+[int(b==j) for b in range(30)] for i,j in off],float)
    lag=np.array([[int(abs(i-j)==k) for k in range(1,30)] for i,j in off],float)
    q=np.linalg.qr(matrix[:,:59],mode='reduced')[0]
    mask=~np.eye(30,dtype=bool)
    rows=x[...,mask].astype(float)
    fitted=rows-(rows@q)@q.T
    adj=np.zeros_like(x)
    assert np.max(abs(840*fitted-np.rint(840*fitted)))<=1.e-8
    adj[...,mask]=np.rint(840*fitted).astype(np.int64)
    time_res=np.zeros_like(x,dtype=float)
    dim=np.empty(x.shape[1:-2],dtype=int)
    for at in np.ndindex(dim.shape):
        v=rows[(slice(None),*at)].T
        design=np.column_stack([v[:,[5,4,3]],lag,matrix])
        coef,_,rank,_=lstsq(design,v,cond=1.e-11,lapack_driver='gelss')
        dim[at]=rank
        y=v-design@coef
        target=time_res[(slice(None),*at)]
        target[:,mask]=y.T
        assert np.max(abs(y[:,3:]))<=1.e-7
    return adj,time_res,dim


def main():
    start=time.process_time()
    d,x,a,t,r=sealed()
    assert np.array_equal(count_rank(d),x)
    b,v,u=reference(x)
    assert np.array_equal(a,b) and np.array_equal(u,r)
    err=float(np.max(abs(v-t)))
    assert err<=1.e-8
    print('PASS S143 all midranks, exact additive residuals, time projection, max difference',err,
          'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
