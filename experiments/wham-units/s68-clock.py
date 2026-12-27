"""S68 exploratory clock audit after outcome inspection. No changed predictions."""
from pathlib import Path
import sys,time,json,csv
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s68_predict import sha,LOCK,PRED,SEAL
from s68_source import ARMS,MODES


def design(samples,hop):
    # One frame of the encoder is 768 codec samples. The paired crop is
    # displaced by about half that frame. Include the fundamental and octave.
    t=np.array(samples)/16000
    phase=2*np.pi*44100*t/hop
    x=np.stack([f(k*phase) for k in (1,2) for f in (np.cos,np.sin)],axis=1)
    x-=x.mean(axis=0)
    assert np.linalg.matrix_rank(x)==4
    return x,np.linalg.qr(x)[0]


def fraction(b,model):
    x,u=model
    y=np.array(b,dtype=float)
    assert y.shape==(30,) and np.all(np.abs(y)==1)
    y-=y.mean()
    y/=np.linalg.norm(y)
    value=np.sum((u.T@y)**2)
    coef=np.linalg.lstsq(x,y,rcond=None)[0]
    assert abs(value-(1-np.linalg.norm(y-x@coef)**2))<1.e-10
    return float(value)


def summarize(groups):
    # All four views, including rejected proposals. No conditional filtering on acceptance.
    complete=[np.median(arr,axis=0) for arr in groups if len(arr)==4]
    if not complete:
        return dict(complete=0)
    v=np.array(complete)
    return dict(complete=len(v),grid=float(np.median(v[:,0])),sham=float(np.median(v[:,1])),
                median_difference=float(np.median(v[:,0]-v[:,1])),grid_higher=int(np.sum(v[:,0]>v[:,1])))


def main(check):
    start=time.process_time()
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    ledger=json.loads((ROOT/'s68-ledger.json').read_text())
    assert sha(LOCK)==ledger['lock']
    truth_path=ROOT/'s68-truth.json'
    assert sha(truth_path)==json.loads(SEAL.read_text())['truth']
    truth=json.loads(truth_path.read_text())
    records_path=ROOT/'s68-records.csv'
    assert sha(records_path)==ledger['files'][records_path.name]
    with records_path.open(newline='') as f:
        complete={(int(t['base']),t['arm'],t['mode']) for t in csv.DictReader(f) if t['complete']=='1'}
    source={t['draw']:t for t in truth if t['case']=='X'}
    assert len(source)==24
    grid={d:[design(t['samples'],hop) for hop in (768,800)] for d,t in source.items()}
    def evaluate(d,labels):
        return [fraction(labels,g) for g in grid[d]]
    raw=[evaluate(d,t['labels']) for d,t in source.items()]
    result=dict(planted_random_signs=dict(zip(('grid','sham'),map(float,np.median(raw,axis=0)))))
    sets={(a,m,c):[[] for _ in range(24)] for a in ARMS for m in MODES for c in ('Ref','X','Flat')}
    for p in json.loads(PRED.read_text())['rows']:
        b,a,m=p['base'],p['arm'],p['mode']
        t=truth[b]
        key=(a,m,t['case'])
        if key in sets and (b,a,m) in complete and len(p['labels'])==30:
            d=t['draw']
            assert t['samples']==source[d]['samples']
            sets[key][d].append(evaluate(d,p['labels']))
    for a in ARMS:
        result[a]={m:{c:summarize(sets[a,m,c]) for c in ('Ref','X','Flat')} for m in MODES}
    path=ROOT/'s68-clock.json'
    if check:
        assert json.loads(path.read_text())==result
    else:
        with path.open('x') as f:
            json.dump(result,f,indent=2,allow_nan=False)
    print('PASS S68 exploratory clock accounting',sha(path),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Require assertions with optional --check')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
