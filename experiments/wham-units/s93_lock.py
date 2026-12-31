"""S93. Single-event width extraction. No target access in this file."""
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
from scipy.signal import firwin
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
S = 88200
STEP = 1536*16000
K = (0,3,256,259)
ARMS = 'HDJKUEWA'
DETECTOR = (0,0,1,1,1,1,0,1)
ANCHOR = '47e5b862490105ec328d28f3bd5ba1eeb16e679b8274f554ad4d71af33d0919b'
DATA = ROOT/'s93-moments.npz'
LOCK = ROOT/'s93-lock.json'
BANDS = [firwin(257,[c-500,c+500],pass_zero=False,fs=16000) for c in (3000,4000,5000,6000)]
CODE = ['s93-plan.md']+['s93_'+s+'.py' for s in ('lock','raw','score','verify','examples')]
SRC = ['s89-'+s+'.json' for s in ('ledger','lock','seal','preflight')]


def sha(p):
    with p.open('rb') as f:
        h=hashlib.sha256()
        while part:=f.read(1048576):
            h.update(part)
        return h.hexdigest()


def read(n):
    return json.loads((ROOT/n).read_text(encoding='utf8'))


def put(p,b,check):
    if check:
        assert p.read_bytes()==b,p.name
    else:
        with p.open('xb') as f:
            f.write(b)


def packed(d):
    return (json.dumps(d,indent=2,allow_nan=False)+'\n').encode()


def bind():
    return dict(sources={n:sha(ROOT/n) for n in SRC}, code={n:sha(ROOT/n) for n in CODE},
                moments=sha(DATA))


def chain():
    assert sha(ROOT/SRC[0])==ANCHOR
    ledger,lock,seal,pre=[read(n) for n in SRC]
    assert sha(ROOT/SRC[1])==ledger['lock']
    assert sha(ROOT/SRC[2])==lock['seal']
    assert sha(ROOT/SRC[3])==lock['preflight']==seal['preflight']
    assert ledger['truth']==seal['truth']
    assert set(seal['files'])=={f's89-chunk-{d:02d}.npz' for d in range(24)}
    return seal,pre


def index():
    return np.random.default_rng([26123089,24,91]).permutation(768).reshape(24,4,4,2)


def nearest(t,k):
    start=min(96,14+(441*k+384)//768)
    edge=(24000-160*k)*S+(np.arange(458,dtype=np.int64)+start+1)*STEP
    i=np.argmin(abs(t[:,None]-edge),axis=1)
    ix=i[:,None]+np.arange(-2,3)
    assert ix.min()>=0 and ix.max()<len(edge)
    assert abs(edge[ix]-t[:,None]).max()<=45*16*S
    return ix,abs(t-edge[i])


def acoustic(x,t,k):
    assert np.all(t%S==0)
    offset=np.arange(-640,641)
    ids=t[:,None]//S-24000+k*160+offset
    assert ids.min()>=128 and ids.max()<len(x)-128
    p=x[ids]**2
    assert np.all(p.sum(1)>0)
    mu=(p@offset)/p.sum(1)
    var=(p*(offset-mu[:,None])**2).sum(1)/p.sum(1)
    q=[]
    for b in BANDS:
        y=np.convolve(x,b,'same')[ids]**2
        assert np.all(y.sum(1)>0)
        q.append((y@offset)/y.sum(1))
    return np.column_stack([*q,mu,var])


def sd(w):
    a=np.arange(-2,3)
    den=w.sum(-1)
    den=np.where(den>0,den,1.)
    m=(w*a).sum(-1)/den
    return np.sqrt((w*(a-m[...,None])**2).sum(-1)/den)*(768/44.1)


def reduce_stats(powers,peaks,native):
    # axes draw, arm or detector, panel, placement-context, peak
    assert powers.shape==(24,4,3,8,30,5) and native.shape==(24,3,8,30,6)
    assert peaks.shape==(24,2,3,8,30)
    assert (powers>=0).all() and (native[...,5]>=0).all()
    q=np.empty((24,8,3,8,30))
    q[:,:4]=sd(powers)
    q[:,4]=np.std(native[...,:4],axis=-1)/16
    q[:,5]=np.sqrt(native[...,5])/16
    for v in range(8):
        t=peaks[:,:,:,v]
        q[:,6:,:,v]=nearest(t.ravel(),K[v//2])[1].reshape(t.shape)/(16*S)
    assert np.isfinite(q).all() and q.max()<100
    return np.rint(q*1e6).astype(np.int64)


def extract(seal,pre):
    idx=index()
    powers=np.empty((24,4,3,8,30,5))
    peaks=np.empty((24,2,3,8,30),np.int64)
    native=np.empty((24,3,8,30,6))
    counts=np.empty((24,2,4,8),np.int64)
    for d in range(24):
        path=ROOT/f's89-chunk-{d:02d}.npz'
        assert sha(path)==seal['files'][path.name]
        with np.load(path,allow_pickle=False) as z:
            assert len(z.files)==169
            projection=z['projection']
            assert projection.shape==(1280,)
            for c,v in np.ndindex(4,8):
                k=K[v//2]
                i=idx[d,c,v//2,v%2]
                for m,name in enumerate(('wh','ac')):
                    t=z[f'{i}_{name}']
                    assert t.dtype==np.int64 and t.ndim==1 and (np.diff(t)>0).all()
                    counts[d,m,c,v]=len(t)
                    if c<3:
                        assert len(t)==30
                        peaks[d,m,c,v]=t
                if c==3:
                    continue
                x=z[f'{i}_x']
                assert x.shape==(160000,) and x.dtype==np.float64
                assert hashlib.sha256(x.tobytes()).hexdigest()==pre['pairs'][i][0]
                native[d,c,v]=acoustic(x,peaks[d,1,c,v],k)
                for a,name in enumerate(('h','d')):
                    f=z[f'{i}_{name}']
                    assert f.dtype==np.float32 and f.shape==(459,(1280,32)[a])
                    y=f.astype(float)
                    if a==0:
                        assert np.max(abs(y@projection-z[f'{i}_track']))<1e-8
                    energy=np.square(np.diff(y,axis=0)).sum(1)
                    for m in (0,1):
                        ix,_=nearest(peaks[d,m,c,v],k)
                        powers[d,2*m+a,c,v]=energy[ix]
    assert np.isfinite(powers).all() and np.isfinite(native).all()
    q=reduce_stats(powers,peaks,native)
    with DATA.open('xb') as f:
        np.savez_compressed(f,powers=powers,peaks=peaks,native=native,counts=counts,q=q)


def main(check):
    seal,pre=chain()
    if not check:
        assert not LOCK.exists() and not DATA.exists()
        extract(seal,pre)
    with np.load(DATA,allow_pickle=False) as z:
        assert np.array_equal(z['q'],reduce_stats(z['powers'],z['peaks'],z['native']))
        assert z['counts'].shape==(24,2,4,8) and (z['counts'][:,:,:3]==30).all()
    put(LOCK,packed(bind()),check)
    print('PASS S93 locked 138240 scalar readings',sha(LOCK))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions and optional --check')
    with threadpool_limits(1):
        main(len(sys.argv)>1)
