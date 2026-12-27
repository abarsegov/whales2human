"""S44. Exclude a prespecified neighborhood of timing covariances."""
from pathlib import Path
import sys,json,time
import numpy as np
from scipy.linalg import eigh
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s44_acoustic import code,sha,CAL,MODEL,PIN


def main():
    start=time.process_time()
    assert not PIN.exists() and not MODEL.exists()
    pairing=ROOT/'s43-pairing.json'
    assert sha(pairing)=='f8ec4663cbeae1edbbcedfbd422f6002525ac692bb81fbca1a85d55f50621a43'
    meta=json.loads(pairing.read_text())
    assert meta['examples']==sha(CAL) and meta['code']==code(ROOT/'s43_pair.py')
    old=ROOT/'s42-calibration.json'
    assert sha(old)==meta['base']=='b128e6c5ee1df3c372ed436bd6e6b553088582e180d8ccdaf4c1598f358083d5'
    assert sha(ROOT/'s42-acoustic.npz')==json.loads(old.read_text())['weights']
    with np.load(ROOT/'s42-acoustic.npz',allow_pickle=False) as f:
        U,A=f['H'],f['A']
        old_ref=f['ref']
    with np.load(CAL,allow_pickle=False) as f:
        h,other,x=f['H'].astype(float),f['F'].astype(float),f['X'].reshape(-1,257)
        assert np.all(f['ticks'][0]-f['ticks'][1]==3000000)
    raw=h.reshape(-1,1280)
    w=U[:,0]
    whole=np.concatenate((h,other),axis=0)
    central=whole[:,3:-3,:].copy()
    central-=central.mean(1,keepdims=True)
    D=central.reshape(-1,1280)
    T=np.lib.stride_tricks.sliding_window_view(whole@w,7,axis=1).copy()
    assert T.shape==(48,224,7) and D.shape==(10752,1280)
    T-=T.mean(1,keepdims=True)
    T=T.reshape(-1,7)
    assert np.max(abs(D@w-T[:,3]))<1e-10
    target=x@A[:,1]

    def solve(context,roll):
        limits=T if context else T[:,3:4]
        N=D.T@limits
        assert np.linalg.matrix_rank(N)==N.shape[1]
        Q,_=np.linalg.qr(N,mode='reduced')
        projected=D-(D@Q)@Q.T
        L,B=np.split(projected,2)
        gram=projected.T@projected
        reg=.1*np.trace(gram)/1280
        assert reg>0
        g=gram+reg*np.eye(1280)
        if roll:
            B=np.roll(B.reshape(24,224,1280),112,axis=1).reshape(-1,1280)
        cross=L.T@B
        cov=cross+cross.T
        roots,v=eigh(cov,g,subset_by_index=(1278,1279),driver='gvx')
        gap=float(roots[1]-roots[0])
        assert gap>=1e-8 and 0<roots[1]<=1+1e-10
        u=v[:,1]-Q@(Q.T@v[:,1])
        err=np.linalg.norm(cov@u-roots[1]*(g@u))/np.linalg.norm(cov@u)
        assert err<1e-8
        scale=np.std(raw@u)
        rho=np.corrcoef(raw@u,target)[0,1]
        assert scale>0 and abs(rho)>=1e-8
        u*=np.sign(rho)/scale
        assert abs(np.std(raw@u)-1)<1e-10
        corrs=np.corrcoef(np.column_stack((D@u,T)),rowvar=False)[0,1:]
        excluded=np.max(abs(corrs)) if context else abs(corrs[3])
        assert excluded<=1e-8
        return np.column_stack((w,u)),dict(roots=roots[::-1].tolist(),gap=gap,reg=reg,
                rank=N.shape[1],orientation=abs(rho),lags=corrs.tolist(),
                max_excluded=float(excluded),residual=float(err))

    C,local=solve(True,False)
    S,sham=solve(True,True)
    Z,center=solve(False,False)
    ref=np.stack([(raw@C).mean(0),(raw@S).mean(0),(x@A).mean(0),(raw@Z).mean(0)])
    assert np.allclose(ref[2],old_ref[2],atol=1e-10,rtol=0)
    assert np.max(abs(ref[[0,1,3],0]-old_ref[0,0]))<1e-10
    with MODEL.open('xb') as f:
        np.savez(f,C=C,S=S,A=A,Z=Z,ref=ref,bias=np.array([1.,0.]))
    stamp=dict(training=meta['training'],pairing=sha(pairing),fit=code(Path(__file__)),
               acoustic=code(ROOT/'s44_acoustic.py'),examples=sha(CAL),weights=sha(MODEL),
               pairs=len(D)//2,count=len(raw),C=local,S=sham,Z=center,cpu=time.process_time()-start)
    with PIN.open('x') as f:
        json.dump(stamp,f,indent=2,allow_nan=False)
    print('Sealed S44 calibration',len(D)//2,sha(PIN))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1):
        main()
