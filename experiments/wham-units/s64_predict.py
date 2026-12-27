"""S64. Decisions on individual anonymous recordings."""
import sys,time,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s64_source import sha,code,ARMS,DEN
from s61_predict import vectors,infer,part

BANK=ROOT/'s64-bank.npz'
SEAL=ROOT/'s64-seal.json'
PRED=ROOT/'s64-predictions.json'
LOCK=ROOT/'s64-locked.json'


def load():
    seal=json.loads(SEAL.read_text())
    assert all(code(ROOT/name)==h for name,h in seal['scripts'].items())
    assert sha(BANK)==seal['bank']
    with np.load(BANK,allow_pickle=False) as f:
        data={k:f[k] for k in f.files}
    assert data['ticks'].shape==data['tracks'].shape==(1152,459)
    for k in ('times','H','D','native','B','J','K'):
        p=data[k+'_ptr']
        assert p.shape==(1153,) and p[0]==0 and p[-1]==len(data[k]) and np.all(np.diff(p)>=0)
    return data


def matrices(data,i):
    arms=vectors(data,i)
    t=arms['B'][0]
    for a in ('J','K'):
        arms[a]=(t,part(data,a,i).reshape(len(t),len(t)))
    return arms


def main(check):
    start=time.process_time()
    data=load()
    predictions=[]
    for i in range(1152):
        arms=matrices(data,i)
        predictions.extend(infer(i,a,*arms[a]) for a in ARMS)
    assert len(predictions)==6912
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
    print('PASS 6912 anonymous decisions',sha(LOCK),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
