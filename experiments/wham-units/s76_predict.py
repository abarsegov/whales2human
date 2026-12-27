"""S76. Anonymous within-recording similarities before any correspondence."""
import sys,time,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s76_source import sha,code,ARMS,DEN
from s61_predict import part
from s61_features import hidden

BANK=ROOT/'s76-bank.npz'
SEAL=ROOT/'s76-seal.json'
PRED=ROOT/'s76-predictions.npz'
LOCK=ROOT/'s76-locked.json'


def load():
    seal=json.loads(SEAL.read_text())
    assert all(code(ROOT/name)==h for name,h in seal['scripts'].items())
    assert sha(BANK)==seal['bank']
    with np.load(BANK,allow_pickle=False) as f:
        data={k:f[k] for k in f.files}
    assert data['ticks'].shape==data['tracks'].shape==(3456,459)
    assert data['latent'].shape==(3456,459,32) and data['latent'].dtype==np.float32
    for k in ('times','H','D','native','B','J','K','U','fH','fD','fJ','fK','fU'):
        p=data[k+'_ptr']
        assert p.shape==(3457,) and p[0]==0 and p[-1]==len(data[k]) and np.all(np.diff(p)>=0)
    assert data['groups'].shape==(288,3,4)
    assert np.array_equal(np.sort(data['groups'].ravel()),np.arange(3456))
    return data


MODES=('K4','V4')


def matrices(data,i):
    t=part(data,'times',i)
    bt=part(data,'native',i)
    assert hidden(data['tracks'][i],data['ticks'][i])==t.tolist()
    gaps=np.diff(t)/DEN
    prev=np.r_[gaps[0],gaps] if len(gaps) else np.zeros(len(t))
    arms={'T':(t,prev[:,None]),'B':(bt,part(data,'B',i)[:,None])}
    for a in ('H','D','J','K','U'):
        times=t if a in ('H','D') else bt
        v=part(data,'f'+a,i)
        assert len(times) or not len(v)
        x=v.reshape(len(times),-1) if len(times) else np.empty((0,0))
        g=part(data,a,i).reshape(len(times),len(times))
        np.testing.assert_allclose(x@x.T,g,atol=1.e-8,rtol=1.e-9)
        arms[a]=(times,x)
    return arms


def unit(g):
    norm=np.linalg.norm(g)
    return None if norm<=1.e-10 else g/norm


def agreement(tracks):
    t=tracks[0][0]
    return all(len(x)==len(t) and np.all(abs(x-t)<=1120*DEN) for x,_ in tracks)


def quartet(features):
    assert len(features)==4 and len(features[0])>=10
    grams=[]
    vectors=[]
    for x in features:
        f=x-np.mean(x,axis=0,keepdims=True)
        g=f@f.T
        n=np.linalg.norm(g)
        if n<=1.e-10:
            return None,None,-3.
        vectors.append(f/np.sqrt(n))
        grams.append(g/n)
    mean=sum(vectors)/4
    energy=np.sum(mean**2)/np.mean([np.sum(x**2) for x in vectors])
    assert np.isfinite(energy) and 0.<=energy<=1.+1.e-10
    return unit(sum(grams)/4),unit(mean@mean.T),float(energy)


def combine(tracks):
    assert len(tracks)==12
    blocks=[tracks[i:i+4] for i in range(0,12,4)]
    ok=[int(agreement(b)) for b in blocks]+[int(agreement(tracks))]
    if not min(ok) or len(tracks[0][0])<10:
        return ok,[-3.]*3,[None,None]
    raw=[quartet([x for t,x in part]) for part in blocks]
    values=[]
    for j in (0,1):
        current=[row[j] for row in raw]
        values.append(None if any(g is None for g in current) else unit(sum(current)/3))
    return ok,[row[2] for row in raw],values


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


def gap_fraction(g):
    if g is None:
        return -3.
    w,u=np.linalg.eigh(.5*(g+g.T))
    span=np.ptp(u[:,-1])
    if w[-1]-w[-2]<=1.e-8 or span<=1.e-10:
        return -3.
    return float(max(np.diff(np.sort(u[:,-1])))/span)


def output(data):
    values=[]
    count=[]
    ready=[]
    calls=[]
    gaps=[]
    energy=[]
    for group in data['groups']:
        sides=[matrices(data,i) for i in group.ravel()]
        for a in ARMS:
            tracks=[side[a] for side in sides]
            count.append([len(t) for t,g in tracks])
            flags,fractions,gs=combine(tracks)
            ready.append(flags)
            energy.append(fractions)
            for g in gs:
                values.append(g.ravel() if g is not None else np.empty(0))
                calls.append(split(g))
                gaps.append(gap_fraction(g))
    counts=np.array(count,np.int64).reshape(288,7,3,4)
    availability=np.array(ready,np.int8).reshape(288,7,4)
    ptr=np.r_[0,np.cumsum([len(x) for x in values])]
    cuts=np.r_[0,np.cumsum([len(x) for x in calls])]
    assert len(ptr)==len(cuts)==4033
    flat=np.concatenate(values)
    assert np.isfinite(flat).all()
    return dict(gaps=np.asarray(gaps),energy=np.asarray(energy).reshape(288,7,3),counts=counts,ready=availability,ptr=ptr,g=flat,groups=data['groups'],
                cuts=cuts,calls=np.concatenate(calls))


def slot(save,i,j,k):
    pos=14*i+2*j+k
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
                if k in ('g','energy','gaps'):
                    np.testing.assert_allclose(v,locked[k],atol=1.e-9,rtol=0)
                else:
                    assert np.array_equal(v,locked[k])
    else:
        with PRED.open('xb') as f:
            np.savez_compressed(f,**saved)
        with LOCK.open('x') as f:
            json.dump(dict(seal=sha(SEAL),predictions=sha(PRED)),f,indent=2)
    print('PASS 4032 anonymous readouts',sha(LOCK),'CPU',round(time.process_time()-begin,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions and optional --check only')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
