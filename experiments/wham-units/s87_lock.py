"""S87 blind lock. This module never opens simulator metadata or raw labels."""
from pathlib import Path
import sys,time,json,hashlib
import numpy as np
from scipy.spatial.distance import pdist,squareform
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
SEAL=ROOT/'s86-seal.json'
PRIOR=ROOT/'s86-ledger.json'
LOCK=ROOT/'s87-lock.json'
DATA=ROOT/'s87-scores.npz'
SCRIPTS=['s87-plan.md','s87_lock.py','s87_score.py','s87_verify.py','s87_examples.py']
ARMS='HDJKUBT'
CUES='WA'
PAIRS=('Pair','Cross','Scramble','Shift')
SOLO=('Single','OneBinary','OneBurst')
SCALE=10**8
OFF=~np.eye(30,dtype=bool)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check_archive():
    assert sha(PRIOR)=='92c5a2c0a42afc1538064373eeb0396e9b2221a96654cd036214163dfc361ee9'
    assert sha(SEAL)==json.loads(PRIOR.read_text())['seal']
    chunks=json.loads(SEAL.read_text())['files']
    assert set(chunks)=={f's86-chunk-{d:02d}.npz' for d in range(24)}
    assert all(sha(ROOT/n)==h for n,h in chunks.items())


def manifest():
    return dict(seal=sha(SEAL),prior=sha(PRIOR),scores=sha(DATA),scripts={n:sha(ROOT/n) for n in SCRIPTS})


def verify_lock():
    check_archive()
    assert manifest()==json.loads(LOCK.read_text())


def layout():
    return np.random.default_rng([26122986,24,91]).permutation(384).reshape(24,4,2,2)


def quant(y):
    assert np.isfinite(y).all() and np.max(np.abs(y))<=1.00000001
    return np.rint(y*SCALE).astype(np.int64)


def distances(x):
    assert x.ndim==2 and len(x)==30 and np.isfinite(x).all()
    return squareform(pdist(x,'euclidean'))


def pair(a,b):
    m=max(a.max(),b.max())
    edge=np.abs(a-b)/(m if m else 1.)
    row=np.median(edge[OFF].reshape(30,29),axis=1)
    return quant(row),quant(edge)


def single(a):
    x=np.square(a)
    return quant(-x.sum(axis=1)/(29*(x.max() if x.max() else 1.)))


def specs():
    for tag in PAIRS+SOLO:
        for arm in ARMS+(CUES if tag in PAIRS else ''):
            yield tag,arm


def generate():
    idx=layout()
    store={s+'_'+a:np.zeros((24,2 if s=='Shift' else 4,30),np.int64) for s,a in specs()}
    store['edges']=np.zeros((24,7,4,30,30),np.int64)
    for d in range(24):
        with np.load(ROOT/f's86-chunk-{d:02d}.npz',allow_pickle=False) as z:
            assert len(z.files)==16*17
            for r in (0,1):
                table={}
                for c,k in np.ndindex(3,2):
                    pre=str(idx[d,c,k,r])+'_'
                    table[c,k]={a:distances(z[pre+'x'+a]) for a in ARMS}
                    for a,t in [('W','wh'),('A','ac')]:
                        y=z[pre+t]
                        assert y.dtype==np.int64 and y.shape==(30,) and np.all(np.diff(y)>0)
                        table[c,k][a]=y
                for k in (0,1):
                    view=2*k+r
                    for a in ARMS:
                        for c,tag in enumerate(SOLO):
                            store[tag+'_'+a][d,view]=single(table[c,k][a])
                    groups=[('Pair',0,k,1,k),('Cross',0,k,1,1-k),('Scramble',2,k,1,k)]
                    if not k:
                        groups.append(('Shift',1,0,1,1))
                    for tag,c,j,b,l in groups:
                        for a in ARMS+CUES:
                            x,y=table[c,j][a],table[b,l][a]
                            if a in CUES:
                                score=np.abs(x-y)
                            else:
                                score,e=pair(x,y)
                                if tag=='Pair':
                                    store['edges'][d,ARMS.index(a),view]=e
                            store[tag+'_'+a][d,view]=score
    assert len(store)==58
    return store


def main(check):
    start=time.process_time()
    check_archive()
    if not check:
        assert not LOCK.exists() and not DATA.exists()
    store=generate()
    if check:
        with np.load(DATA,allow_pickle=False) as z:
            assert set(z.files)==set(store) and all(np.array_equal(z[k],v) for k,v in store.items())
    else:
        with DATA.open('xb') as f:
            np.savez_compressed(f,**store)
        with LOCK.open('x',encoding='utf8',newline='') as f:
            json.dump(manifest(),f,indent=2)
    verify_lock()
    print('PASS 57 score arrays and 672 edge matrices',sha(LOCK),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
