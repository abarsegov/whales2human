"""S43. Fixed generalized eigenproblem for a paired and a shifted mark readout."""
from pathlib import Path
import sys,json,time
import numpy as np
from scipy.linalg import eigh
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s43_acoustic import code,sha,CAL,MODEL,PIN


def main():
    start=time.process_time()
    assert not PIN.exists() and not MODEL.exists()
    pairing=ROOT/'s43-pairing.json'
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
    D=np.concatenate((h,other),axis=0)
    D-=D.mean(1,keepdims=True)
    D=D.reshape(-1,1280)
    w=U[:,0]
    t=D@w
    beta=D.T@t/(t@t)
    z=D-t[:,None]*beta
    assert np.max(abs(z.T@t))/len(t)<1e-9
    L,B=np.split(z,2)
    gram=z.T@z
    reg=.1*np.trace(gram)/1280
    g=gram+reg*np.eye(1280)
    target=x@A[:,1]

    def fit(right):
        cross=L.T@right
        C=cross+cross.T
        roots,v=eigh(C,g,subset_by_index=(1278,1279),driver='gvx')
        gap=float(roots[1]-roots[0])
        assert gap>=1e-8
        v=v[:,1]
        err=np.linalg.norm(C@v-roots[1]*(g@v))/np.linalg.norm(C@v)
        assert err<1e-8 and roots[1]<=1+1e-10
        u=v-w*(beta@v)
        scale=np.std(raw@u)
        rho=np.corrcoef(raw@u,target)[0,1]
        assert scale>0 and abs(rho)>=1e-8
        u=u*np.sign(rho)/scale
        assert abs(np.std(raw@u)-1)<1e-10
        assert abs(np.dot(D@u,t))/len(t)<1e-9
        return np.stack([w,u],1),dict(roots=roots[::-1].tolist(),gap=gap,orientation=abs(rho),
                                      residual=float(err))

    R,aligned=fit(B)
    S,sham=fit(np.roll(B.reshape(24,230,1280),115,axis=1).reshape(-1,1280))
    ref=np.stack([(raw@R).mean(0),(raw@S).mean(0),(x@A).mean(0),(raw@U).mean(0)])
    assert np.allclose(ref[[3,2]],old_ref[[0,2]],atol=1e-10,rtol=0)
    with MODEL.open('xb') as f:
        np.savez(f,R=R,S=S,A=A,U=U,ref=ref,bias=np.array([1.,0.]),reg=reg)
    stamp=dict(training=meta['training'],pairing=sha(pairing),fit=code(Path(__file__)),
               acoustic=code(ROOT/'s43_acoustic.py'),examples=sha(CAL),weights=sha(MODEL),
               count=len(raw),reg=reg,R=aligned,S=sham,cpu=time.process_time()-start)
    with PIN.open('x') as f:
        json.dump(stamp,f,indent=2,allow_nan=False)
    print('Sealed S43 pair fit',len(raw),sha(PIN))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1):
        main()
