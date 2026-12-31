"""S91. Blind distances for synchronized candidate comparisons in the shared coordinate system of the frozen model."""
from pathlib import Path
import sys,json,time,hashlib
import numpy as np
from scipy.signal import firwin
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s91_source import sha,order,SHIFTS,grid,origin,DEN
from s91_preflight import manifest,PRE,digest,inventory
SEAL=ROOT/'s91-seal.json'
LOCK=ROOT/'s91-lock.json'
SCORES=ROOT/'s91-scores.npz'
ARMS='HDJKUL'
CONDS=('Free','Held','Burst')
CLOCKS=('Own','Common')
MODES=('Same','Shift')
BANDS=[firwin(257,q,fs=16000,pass_zero=False) for q in
       [(i-500,i+500) for i in (3000,4000,5000,6000)]+[(2500,4500),(4500,6500)]]
SCALE=10**8


def validate():
    mark=manifest()
    s=json.loads(SEAL.read_text())
    assert s['preflight']==sha(PRE) and 0<s['seconds']<1500
    files=s['files']
    assert set(files)=={f's91-chunk-{d:02d}.npz' for d in range(24)}
    assert all(sha(ROOT/n)==h for n,h in files.items())
    assert s['reused']==20 and s['fresh']==4
    for n,f in inventory().items():
        assert files[n.replace('s90','s91')]==f['sha256']
    return mark


def weight(ticks,times):
    dt=(ticks[None,:]-times[:,None])/(16*DEN)
    def lobe(c):
        z=np.exp(-.5*((dt-c)/10)**2)*(abs(dt)<=45)
        assert np.all(z.sum(1)>0)
        return z/z.sum(1,keepdims=True)
    return lobe(12)-lobe(-12)


def ears(x,t,shift):
    at=t[:,None]//DEN-origin(shift)+np.arange(-640,641)
    assert np.min(at)>=128 and np.max(at)<len(x)-128
    centers=[]
    for b in BANDS:
        energy=np.square(np.convolve(x,b,mode='same')[at])
        assert np.all(energy.sum(1)>0)
        centers.append((energy@np.arange(-640,641))/energy.sum(1))
    f=np.column_stack(centers)
    return f[:,:4]-f[:,:4].mean(1,keepdims=True),f[:,5:6]-f[:,4:5]


def read_bank(d,idx,mark):
    bank={}
    with np.load(ROOT/f's91-chunk-{d:02d}.npz',allow_pickle=False) as z:
        assert len(z.files)==1+32*3+24*3
        projection=z['projection']
        assert projection.shape==(1280,)
        for c,k,r in np.ndindex(4,2,4):
            i=idx[d,c,k,r]
            v={a:z[f'{i}_{a}'] for a in (('wh','ac','track','x','h','d') if c!=3 else ('wh','ac','track'))}
            for a in ('wh','ac'):
                assert v[a].dtype==np.int64 and np.all(np.diff(v[a])>0)
            if c!=3:
                assert v['h'].shape==(459,1280) and v['d'].shape==(459,32)
                assert v['h'].dtype==v['d'].dtype==np.float32
                assert np.max(abs(v['h'].astype(float)@projection-v['track']))<1e-8
                assert digest(v['x'])==mark['pairs'][i][0]
            bank[c,k,r]=v
    return bank


def readings(v,t,k,m):
    w=weight(grid(k),t)
    out=[w@v['h'],w@v['d']]
    if m:
        out.extend(ears(v['x'],t,k))
    return out


def distances(left,right):
    # The two pairs of recordings are anonymous alternatives at every slot.
    x=np.stack(left,axis=1).astype(float)
    y=np.stack(right,axis=1).astype(float)
    z=np.square(x[:,:,None,:]-y[:,None,:,:]).sum(-1)
    maximum=z.max((1,2),keepdims=True)
    return np.divide(z,maximum,out=np.zeros_like(z),where=maximum>0)


def encode(bank,m,c,key):
    base=np.sort([bank[c,0,r][key] for r in range(4)],axis=0)
    common=(base[1]+base[2])//2
    out={}
    for k,r in np.ndindex(2,4):
        v=bank[c,k,r]
        for mode,t in enumerate((v[key],common)):
            out[k,r,mode]=readings(v,t,SHIFTS[k],m)
    return out


def extract():
    mark=validate()
    idx=order()
    val=np.zeros((24,8,2,3,2,2,30,2,2))
    counts=np.zeros((24,2,4,2,4),int)
    for d in range(24):
        bank=read_bank(d,idx,mark)
        for m,key in enumerate(('wh','ac')):
            for c,k,r in np.ndindex(4,2,4):
                counts[d,m,c,k,r]=len(bank[c,k,r][key])
            if not np.all(counts[d,m,:3]==30):
                continue
            for c in range(3):
                out=encode(bank,m,c,key)
                for k,l in np.ndindex(2,2):
                    val[d,6+m,0,c,k,l]=distances(
                        [bank[c,k,r][key][:,None] for r in (0,1)],
                        [bank[c,l,r][key][:,None] for r in (2,3)])
                    for a,w in np.ndindex(2+2*m,2):
                        val[d,2*m+a,w,c,k,l]=distances(
                            [out[k,r,w][a] for r in (0,1)],
                            [out[l,r,w][a] for r in (2,3)])
    assert np.isfinite(val).all() and val.min()>=0 and val.max()<=1
    return dict(val=val,q=np.rint(val*SCALE).astype(np.int64),counts=counts)


def binding():
    return dict(seal=sha(SEAL),scores=sha(SCORES),preflight=sha(PRE))


def main(check):
    start=time.process_time()
    if not check:
        assert not LOCK.exists() and not SCORES.exists()
    out=extract()
    if check:
        with np.load(SCORES,allow_pickle=False) as z:
            assert set(z.files)==set(out) and all(np.array_equal(z[k],v) for k,v in out.items())
    else:
        with SCORES.open('xb') as f:
            np.savez_compressed(f,**out)
        with LOCK.open('x',encoding='utf8',newline='') as f:
            json.dump(binding(),f,indent=2)
    assert json.loads(LOCK.read_text())==binding()
    print('PASS blind score arrays',sha(LOCK),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))

