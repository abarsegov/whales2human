"""S74. Anonymous within-recording similarities before any correspondence."""
import sys,time,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s74_source import sha,code,ARMS,DEN
from s61_predict import vectors,part

BANK=ROOT/'s74-bank.npz'
SEAL=ROOT/'s74-seal.json'
PRED=ROOT/'s74-predictions.npz'
LOCK=ROOT/'s74-locked.json'


def load():
    seal=json.loads(SEAL.read_text())
    assert all(code(ROOT/name)==h for name,h in seal['scripts'].items())
    assert sha(BANK)==seal['bank']
    with np.load(BANK,allow_pickle=False) as f:
        data={k:f[k] for k in f.files}
    assert data['ticks'].shape==data['tracks'].shape==(2304,459)
    assert data['latent'].shape==(2304,459,32) and data['latent'].dtype==np.float32
    for k in ('times','H','D','native','B','J','K','U'):
        p=data[k+'_ptr']
        assert p.shape==(2305,) and p[0]==0 and p[-1]==len(data[k]) and np.all(np.diff(p)>=0)
    assert data['groups'].shape==(384,3,2)
    assert np.array_equal(np.sort(data['groups'].ravel()),np.arange(2304))
    return data


def matrices(data,i):
    arms=vectors(data,i)
    t=arms['B'][0]
    for a in ('J','K','U'):
        arms[a]=(t,part(data,a,i).reshape(len(t),len(t)))
    return arms


def unit(x):
    n=np.linalg.norm(x)
    return x/n if n>1e-10 else None


MODES=('R','C','V')
PERIOD=24576000
assert PERIOD*44100==768*16000*DEN


def basis(t,sham=False):
    assert len(t)>=10
    omega=(np.asarray(t,dtype=np.int64)%PERIOD)*(2.*np.pi/PERIOD)
    a=np.column_stack((np.sin(omega),np.cos(omega),np.sin(2*omega),np.cos(2*omega)))
    if sham:
        a=np.roll(a,7,axis=0)
    a-=a.mean(axis=0)
    u,w,_=np.linalg.svd(a,full_matrices=False)
    return u if w[-1]>1.e-8 else None


def projector(t,mode):
    n=len(t)
    p=np.eye(n)-1./n
    if mode=='R':
        return p
    assert mode in ('C','V')
    q=basis(t,mode=='V')
    return None if q is None else p-q@q.T


def agreement(tracks):
    t=tracks[0][0]
    return all(len(s)==len(t) and np.all(abs(t-s)<=1120*DEN) for s,_ in tracks[1:])


def pool(tracks,mode):
    assert len(tracks)==6
    if len(tracks[0][0])<10 or not agreement(tracks):
        return None
    pairs=[]
    for k in (0,2,4):
        pair=tracks[k:k+2]
        if not agreement(pair):
            return None
        mats=[]
        for t,g in pair:
            p=projector(t,mode)
            if p is None:
                return None
            m=unit(p@g@p)
            if m is None:
                return None
            mats.append(m)
        h=unit(sum(mats)/2)
        if h is None:
            return None
        pairs.append(h)
    return unit(sum(pairs)/3)


def split(g):
    if g is None:
        return np.empty(0,np.int8)
    n=len(g)
    vals,u=np.linalg.eigh(.5*(g+g.T))
    if vals[-1]-vals[-2]<=1.e-8 or vals[-1]**2<.5*(vals@vals):
        return np.empty(0,np.int8)
    v=u[:,-1]
    order=np.argsort(v)
    gaps=np.diff(v[order])
    j=int(np.argmax(gaps))
    span=np.ptp(v)
    if (span<=1.e-10 or (gaps>=gaps[j]-1.e-10).sum()!=1 or gaps[j]<.4*span
            or 5*min(j+1,n-j-1)<n):
        return np.empty(0,np.int8)
    sign=np.ones(n,np.int8)
    sign[order[:j+1]]=-1
    return sign*sign[0]


def output(data):
    values=[]
    count=[]
    ready=[]
    calls=[]
    for group in data['groups']:
        sides=[matrices(data,i) for i in group.ravel()]
        for a in ARMS:
            tracks=[side[a] for side in sides]
            count.append([len(t) for t,g in tracks])
            ready.append([agreement(tracks[k:k+2]) for k in (0,2,4)]+[agreement(tracks)])
            for mode in MODES:
                g=pool(tracks,mode)
                values.append(g.ravel() if g is not None else np.empty(0))
                calls.append(split(g))
    counts=np.array(count,np.int64).reshape(384,7,3,2)
    availability=np.array(ready,np.int8).reshape(384,7,4)
    ptr=np.r_[0,np.cumsum([len(x) for x in values])]
    cuts=np.r_[0,np.cumsum([len(x) for x in calls])]
    assert len(ptr)==len(cuts)==8065
    flat=np.concatenate(values)
    assert np.isfinite(flat).all()
    return dict(counts=counts,ready=availability,ptr=ptr,g=flat,groups=data['groups'],
                cuts=cuts,calls=np.concatenate(calls))


def slot(save,i,j,k):
    pos=21*i+3*j+k
    b,e=save['ptr'][pos:pos+2]
    u,v=save['cuts'][pos:pos+2]
    sign=save['calls'][u:v]
    if b==e:
        assert len(sign)==0
        return None,sign
    n=int(save['counts'][i,j,0,0])
    assert len(sign) in (0,n)
    return save['g'][b:e].reshape(n,n),sign


def main(check):
    begin=time.process_time()
    saved=output(load())
    if check:
        assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
        with np.load(PRED,allow_pickle=False) as locked:
            assert set(locked.files)==set(saved)
            for k,v in saved.items():
                if k=='g':
                    np.testing.assert_allclose(v,locked[k],atol=1.e-9,rtol=0)
                else:
                    assert np.array_equal(v,locked[k])
    else:
        with PRED.open('xb') as f:
            np.savez_compressed(f,**saved)
        with LOCK.open('x') as f:
            json.dump(dict(seal=sha(SEAL),predictions=sha(PRED)),f,indent=2)
    print('PASS 8064 anonymous readouts',sha(LOCK),'CPU',round(time.process_time()-begin,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions and optional --check only')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
