"""S83. Anonymous choices for every archived V4 slot before reading metadata."""
from pathlib import Path
import hashlib,sys,json,itertools,time
from functools import lru_cache
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
PRED=ROOT/'s80-predictions.npz'
OLD=ROOT/'s82-local80.npz'
NEW=ROOT/'s83-anonymous.npz'
LOCK=ROOT/'s83-lock.json'
FILES=('s83_lock.py','s83_score.py','s83_verify.py','s83_examples.py','s83-plan.md')
PINS={'s80-locked.json':'16c4901ae091f535af4119ee79c2db7b115cdff7779db2072093886193baba33',
      's80-ledger.json':'f3a03a3ea13970d9f8ab18c3e7613938d1557593b0b082f8126c30f67a1db28f',
      's82-bound.json':'c30e4dd6f1ad9fecd64764617d97b7d53a36945d7ca8c24ee06150605bcfa81e',
      's82-geometry-ledger.json':'e60c2642764802885eb7cb386413fd0506a88bc5f36241419501c5b5da05a66b',
      's80_source.py':'51ef75e806556eea926d500ff01d1562ee13e3fe3bcaf7c8501e556f8784e5da'}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(name):
    return json.loads((ROOT/name).read_text(encoding='utf8'))


def prior():
    assert all(sha(ROOT/n)==h for n,h in PINS.items())
    lock=read('s80-locked.json')
    assert sha(PRED)==lock['predictions'] and sha(ROOT/'s80-seal.json')==lock['seal']
    assert read('s80-ledger.json')['lock']==PINS['s80-locked.json']
    assert read('s82-geometry-ledger.json')['bound']==PINS['s82-bound.json']
    panel=read('s82-bound.json')['panel']['80']
    assert panel['answers']==sha(OLD) and panel['archive']==PINS['s80-locked.json']


@lru_cache(None)
def tri(n):
    return np.array(list(itertools.combinations(range(n),3)),np.int32).reshape(-1,3)


def answers(g,u):
    n=len(g)
    t=tri(n)
    assert g.shape==(n,n) and len(u) in (0,n)
    assert np.isfinite(g).all() and np.isfinite(u).all() and n<128
    a,b=t[:,[1,0,0]],t[:,[2,2,1]]
    d=g[a,a]+g[b,b]-g[a,b]-g[b,a]
    idx=d.argsort(axis=1)
    y=np.take_along_axis(d,idx,axis=1)
    elem=np.take_along_axis(t,idx,axis=1)
    near=np.where(y[:,1]-y[:,0]>1e-10,elem[:,0],-1)
    full=np.where(y[:,2]-y[:,1]>1e-10,elem[:,2],-1)
    line=np.full(len(t),-1)
    if len(u):
        order=np.argsort(u[t],axis=1)
        x=np.take_along_axis(u[t],order,axis=1)
        line=np.where(np.diff(x,axis=1).min(axis=1)>1e-10,t[np.arange(len(t)),order[:,1]],-1)
    return np.stack([full,line,near]).astype(np.int8)


def make():
    with np.load(PRED,allow_pickle=False) as z,np.load(OLD,allow_pickle=False) as w:
        g,p,groups=z['g'],z['ptr'],z['groups']
        cp,u,r,v=w['cp'],w['coord'],w['ptr'],w['values']
        assert np.array_equal(cp,z['candidate_ptr'])
        np.testing.assert_allclose(u,z['coord'],rtol=0,atol=1e-10)
    assert groups.shape==(576,3,4) and np.array_equal(np.sort(groups.ravel()),np.arange(6912))
    for buf,ptr in ((g,p),(u,cp),(v,r)):
        assert len(ptr)==8065 and ptr[0]==0 and ptr[-1]==len(buf) and np.all(np.diff(ptr)>=0)
    out=[]
    sizes=[]
    for h in range(1,8064,2):
        a,b=p[h:h+2]
        n=int(np.sqrt(b-a))
        y=answers(g[a:b].reshape(n,n),u[cp[h]:cp[h+1]])
        assert np.array_equal(y[0],v[r[h]:r[h+1]])
        out.append(y)
        sizes.append(n)
    return dict(groups=groups,n=np.array(sizes),ptr=np.r_[0,np.cumsum([y.shape[1] for y in out])],answers=np.concatenate(out,axis=1))


def manifest():
    return dict(previous=PINS,files={n:sha(ROOT/n) for n in FILES},anonymous=sha(NEW))


def bound():
    prior()
    assert read(LOCK.name)==manifest()


def main(check):
    start=time.process_time()
    prior()
    if check:
        bound()
    else:
        assert not any(p.exists() for p in (NEW,LOCK,ROOT/'s83-rows.csv',ROOT/'s83-ledger.json'))
    y=make()
    if check:
        with np.load(NEW,allow_pickle=False) as z:
            assert set(y)==set(z.files) and all(np.array_equal(x,z[k]) for k,x in y.items())
    else:
        with NEW.open('xb') as f:
            np.savez_compressed(f,**y)
        with LOCK.open('x',encoding='utf8',newline='') as f:
            json.dump(manifest(),f,indent=2)
    bound()
    print('PASS 4032 V4 slots',sha(LOCK),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions and optional --check only')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
