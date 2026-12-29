"""S81. Anonymous local choices from all available distances before scoring."""
from functools import lru_cache
from pathlib import Path
from itertools import combinations
import time,json,sys
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s81_predict import sha,code,SEAL,PRED,LOCK
DEC=ROOT/'s81-local.npz'
BIND=ROOT/'s81-bound.json'


@lru_cache(maxsize=32)
def triples(n):
    return np.array(list(combinations(range(n),3)),np.int32).reshape(-1,3)


def choose(g):
    n=len(g)
    assert g.shape==(n,n) and np.isfinite(g).all()
    diag=np.diag(g)
    distance=diag[:,None]+diag[None,:]-g-g.T
    assert distance.min()>=-1.e-10
    t=triples(n)
    sides=distance[t[:,[1,0,0]],t[:,[2,2,1]]]
    order=np.argsort(sides,axis=1)
    gap=np.take_along_axis(sides,order[:,1:],axis=1)
    return np.where(gap[:,1]-gap[:,0]>1.e-10,t[np.arange(len(t)),order[:,2]],-1).astype(np.int32)


def choices(z):
    p=z['ptr']
    flat=z['g']
    assert p.shape==(8065,) and p[0]==0 and p[-1]==len(flat) and np.all(np.diff(p)>=0)
    out=[]
    for b,e in zip(p[:-1],p[1:]):
        n=int(np.sqrt(e-b))
        assert n*n==e-b
        out.append(choose(flat[b:e].reshape(n,n)) if b<e else np.empty(0,np.int32))
    return dict(ptr=np.r_[0,np.cumsum([len(t) for t in out])],values=np.concatenate(out))


def binding():
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    scripts=json.loads(SEAL.read_text())['scripts']
    assert all(code(ROOT/k)==h for k,h in scripts.items())
    return dict(projection=sha(LOCK),local=sha(DEC))


def verify_lock():
    assert json.loads(BIND.read_text())==binding()


def main(check):
    start=time.process_time()
    if check:
        verify_lock()
    else:
        assert not any(p.exists() for p in (DEC,BIND,ROOT/'s81-records.csv',ROOT/'s81-ledger.json'))
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    with np.load(PRED,allow_pickle=False) as z:
        result=choices(z)
    if check:
        with np.load(DEC,allow_pickle=False) as z:
            assert set(result)==set(z.files)
            assert all(np.array_equal(v,z[k]) for k,v in result.items())
    else:
        with DEC.open('xb') as f:
            np.savez_compressed(f,**result)
        with BIND.open('x') as f:
            json.dump(binding(),f,indent=2)
    verify_lock()
    print('PASS 8064 anonymous local slots',sha(BIND),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions and optional --check only')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
