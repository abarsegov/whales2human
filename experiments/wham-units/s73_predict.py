"""S73. Anonymous within-recording similarities before any correspondence."""
import sys,time,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s73_source import sha,code,ARMS,DEN
from s61_predict import vectors,part,center

BANK=ROOT/'s73-bank.npz'
SEAL=ROOT/'s73-seal.json'
PRED=ROOT/'s73-predictions.npz'
LOCK=ROOT/'s73-locked.json'


def load():
    seal=json.loads(SEAL.read_text())
    assert all(code(ROOT/name)==h for name,h in seal['scripts'].items())
    assert sha(BANK)==seal['bank']
    with np.load(BANK,allow_pickle=False) as f:
        data={k:f[k] for k in f.files}
    assert data['ticks'].shape==data['tracks'].shape==(3456,459)
    assert data['latent'].shape==(3456,459,32) and data['latent'].dtype==np.float32
    for k in ('times','H','D','native','B','J','K','U'):
        p=data[k+'_ptr']
        assert p.shape==(3457,) and p[0]==0 and p[-1]==len(data[k]) and np.all(np.diff(p)>=0)
    assert data['groups'].shape==(576,3,2)
    assert np.array_equal(np.sort(data['groups'].ravel()),np.arange(3456))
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


def combine(tracks):
    t=tracks[0][0]
    if any(len(u)!=len(t) or np.any(abs(u-t)>1120*DEN) for u,g in tracks[1:]):
        return 0,None
    if len(t)<10:
        return 1,None
    g=[unit(center(x)) for _,x in tracks]
    if any(x is None for x in g):
        return 1,None
    return 1,unit(sum(g)/len(g))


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


def combine_cycle(tracks):
    decisions=[combine(tracks[k:k+2]) for k in (0,2,4)]
    ok=all(len(t)==len(tracks[0][0]) and np.all(abs(t-tracks[0][0])<=1120*DEN) for t,g in tracks)
    gs=[g for _,g in decisions]
    pooled=unit(sum(gs)/3) if ok and all(g is not None for g in gs) else None
    return decisions+[(int(ok),pooled)]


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
            for j,(ok,g) in enumerate(combine_cycle(tracks)):
                ready.append(ok)
                values.append(g.ravel() if g is not None else np.empty(0))
                calls.append(split(g) if j in (0,3) else np.empty(0,np.int8))
    counts=np.array(count,np.int64).reshape(576,7,3,2)
    availability=np.array(ready,np.int8).reshape(576,7,4)
    ptr=np.r_[0,np.cumsum([len(x) for x in values])]
    cuts=np.r_[0,np.cumsum([len(x) for x in calls])]
    assert len(ptr)==len(cuts)==16129
    flat=np.concatenate(values)
    assert np.isfinite(flat).all()
    return dict(counts=counts,ready=availability,ptr=ptr,g=flat,groups=data['groups'],
                cuts=cuts,calls=np.concatenate(calls))


def slot(save,i,j,k):
    pos=28*i+4*j+k
    b,e=save['ptr'][pos:pos+2]
    u,v=save['cuts'][pos:pos+2]
    sign=save['calls'][u:v]
    if b==e:
        assert len(sign)==0
        return None,sign
    n=int(save['counts'][i,j,k%3,0])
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
    print('PASS 16128 anonymous readouts',sha(LOCK),'CPU',round(time.process_time()-begin,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions and optional --check only')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
