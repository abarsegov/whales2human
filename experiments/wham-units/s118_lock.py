"""Anonymous S118 lag summary. No assignment or delay values enter this pass."""
import sys,time,io
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,ARMS,read,digest,output,encode

PRIOR='d38c87a6f18b20ad321fe51ba50b316098768ba37d188e8f83db6267740fe64f'
PIN='1e5344ff0edbebf98228d1acca691b117099a914007e9f251d5899d967c2addf'
SOURCES={'s99_common.py':'1db5cafe8b6c73bc0fabb8a6f3b460d8b64aa3f606b97b8635079a3003df31eb',
         's99_source.py':'1cd4ca30e831de6cdcfeb9c2a48b011a63d0d4bfe392ce0d8f200d32350a5e57'}
CODE=('s118-plan.md','s118_lock.py','s118_score.py','s118_examples.py')


def pins():
    assert digest('s117-ledger.json')==PRIOR and digest('s112-lock.json')==PIN
    prior=read('s117-ledger.json')
    lock=read('s112-lock.json')
    assert digest('s112-blind.npz')==lock['projections']
    assert digest('s99-truth.json')==lock['files']['s99-truth.json']
    for n,h in {**SOURCES,**prior['code'],**lock['files']}.items():
        assert digest(n)==h,n
    assert digest('s117-gates.json')==prior['outputs']['s117-gates.json']
    assert digest('s117-summary.csv')==prior['outputs']['s117-summary.csv']
    return dict(prior=PRIOR,inputs=PIN,source=SOURCES,code={n:digest(n) for n in CODE})


def lag(scores):
    n=scores.shape[-1]
    r=rankdata(scores,method='average',axis=-1)-(n+1)/2
    scale=(r*r).sum(-1)
    assert n>=2 and np.isfinite(r).all() and scale.min()>0
    return (n*(r[...,:-1]*r[...,1:]).sum(-1)/scale+1)/(n-1)


def main(check):
    start=time.process_time()
    log=pins()
    with np.load(ROOT/'s112-blind.npz',allow_pickle=False) as p:
        keep=p['keep99']
        assert keep.shape==(480,) and keep.sum()==384
        assert ARMS=='HBDUT'
        values=np.zeros((5,len(keep)))
        for k,a in enumerate(ARMS):
            raw=p[a]
            assert raw.shape==(480,30) and np.isfinite(raw).all() and (raw[~keep]==0).all()
            values[k,keep]=lag(raw[keep])
    buf=io.BytesIO()
    np.save(buf,values,allow_pickle=False)
    output('s118-lag.npy',buf.getvalue(),check)
    log.update(lag=digest('s118-lag.npy'),eligible=int(keep.sum()))
    output('s118-lock.json',encode(log),check)
    print('PASS S118 anonymous lag lock',digest('s118-lock.json'),'CPU',round(time.process_time()-start,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    main('--check' in sys.argv)
