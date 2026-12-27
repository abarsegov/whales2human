"""S65. One, Near and Half on anonymous triples."""
import sys,time,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s65_source import sha,code,ARMS,DEN,MODES
from s61_predict import vectors,part,axis,decide,center

BANK=ROOT/'s65-bank.npz'
SEAL=ROOT/'s65-seal.json'
PRED=ROOT/'s65-predictions.json'
LOCK=ROOT/'s65-locked.json'


def load():
    seal=json.loads(SEAL.read_text())
    assert all(code(ROOT/name)==h for name,h in seal['scripts'].items())
    assert sha(BANK)==seal['bank']
    with np.load(BANK,allow_pickle=False) as f:
        data={k:f[k] for k in f.files}
    assert data['ticks'].shape==data['tracks'].shape==(1728,459)
    for k in ('times','H','D','native','B','J','K'):
        p=data[k+'_ptr']
        assert p.shape==(1729,) and p[0]==0 and p[-1]==len(data[k]) and np.all(np.diff(p)>=0)
    assert data['triples'].shape==(576,3)
    assert np.array_equal(np.sort(data['triples'].ravel()),np.arange(1728))
    return data


def matrices(data,i):
    arms=vectors(data,i)
    t=arms['B'][0]
    for a in ('J','K'):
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


def infer(triple,arm,mode,views):
    positions=((0,),(0,1),(0,2))[MODES.index(mode)]
    tracks=[views[j][arm] for j in positions]
    ready,g=combine(tracks)
    x=np.zeros(len(tracks[0][0])) if g is None else axis(g)
    call,labels=decide(x)
    return dict(base=triple[0],rows=[triple[i] for i in positions],arm=arm,mode=mode,
                ready=ready,valid=int(g is not None),call=call,labels=labels,axis=x.tolist())


def main(check):
    start=time.process_time()
    data=load()
    predictions=[]
    for triple in data['triples'].tolist():
        views=[matrices(data,i) for i in triple]
        predictions.extend(infer(triple,a,m,views) for a in ARMS for m in MODES)
    assert len(predictions)==10368
    if check:
        assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
        previous=json.loads(PRED.read_text())
        assert len(predictions)==len(previous)
        for p,q in zip(predictions,previous):
            np.testing.assert_allclose(p.pop('axis'),q.pop('axis'),rtol=1e-7,atol=1e-9)
            assert p==q
    else:
        with PRED.open('x') as f:
            json.dump(predictions,f,separators=(',',':'),allow_nan=False)
        with LOCK.open('x') as f:
            json.dump(dict(seal=sha(SEAL),predictions=sha(PRED)),f,indent=2)
    print('PASS 10368 anonymous decisions',sha(LOCK),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
