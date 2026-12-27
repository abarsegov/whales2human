"""S70. Anonymous within-recording similarities before any correspondence."""
import sys,time,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s70_source import sha,code,ARMS,DEN
from s61_predict import vectors,part,center

BANK=ROOT/'s70-bank.npz'
SEAL=ROOT/'s70-seal.json'
PRED=ROOT/'s70-predictions.npz'
LOCK=ROOT/'s70-locked.json'


def load():
    seal=json.loads(SEAL.read_text())
    assert all(code(ROOT/name)==h for name,h in seal['scripts'].items())
    assert sha(BANK)==seal['bank']
    with np.load(BANK,allow_pickle=False) as f:
        data={k:f[k] for k in f.files}
    assert data['ticks'].shape==data['tracks'].shape==(1920,459)
    for k in ('times','H','D','native','B','J','K','U'):
        p=data[k+'_ptr']
        assert p.shape==(1921,) and p[0]==0 and p[-1]==len(data[k]) and np.all(np.diff(p)>=0)
    assert data['bundles'].shape==(240,4,2)
    assert np.array_equal(np.sort(data['bundles'].ravel()),np.arange(1920))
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


def pool(tracks,pairs):
    t=tracks[0][0]
    if any(len(u)!=len(t) or np.any(abs(u-t)>1120*DEN) for u,g in tracks[1:]):
        return 0,None
    if any(x is None for x in pairs):
        return 1,None
    return 1,unit(np.mean(pairs,axis=0))


def output(data):
    values=[]
    count=[]
    ready=[]
    for bundle in data['bundles']:
        tracks=[[matrices(data,i) for i in ids] for ids in bundle]
        for a in ARMS:
            pairs=[[(t[a]) for t in pair] for pair in tracks]
            count.append([[len(t) for t,g in pair] for pair in pairs])
            result=[combine(pair) for pair in pairs]
            members=(0,2,3)
            result.append(pool([u for j in members for u in pairs[j]],[result[j][1] if result[j][0] else None for j in members]))
            ready.append([int(ok) for ok,g in result])
            values.extend(g.ravel() if g is not None else np.empty(0) for ok,g in result)
    counts=np.array(count,np.int64).reshape(240,7,4,2)
    availability=np.array(ready,np.int8).reshape(240,7,5)
    ptr=np.r_[0,np.cumsum([len(x) for x in values])]
    assert len(ptr)==8401
    flat=np.concatenate(values)
    assert np.isfinite(flat).all()
    return dict(counts=counts,ready=availability,ptr=ptr,g=flat,bundles=data['bundles'])


def matrix(save,i,j,k):
    pos=(7*i+j)*5+k
    b,e=save['ptr'][pos:pos+2]
    if b==e:
        return None
    n=int(save['counts'][i,j,k if k<4 else 0,0])
    return save['g'][b:e].reshape(n,n)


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
    print('PASS 1680 anonymous readouts',sha(LOCK),'CPU',round(time.process_time()-begin,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions and optional --check only')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
