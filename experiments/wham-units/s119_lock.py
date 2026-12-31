"""S119 anonymous lock, using only masked event series."""
from pathlib import Path
import sys,time,io
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,ARMS,read,digest,output,encode
from s119_core import affine
CODE=['s119-plan.md','s119_core.py','s119_lock.py','s119_score.py','s119_examples.py']
PRE='89b9c8799a090d262d90a150921477bc161f3ce0c17498d96152d23e3c3f4524'


def pack(data):
    buf=io.BytesIO()
    np.save(buf,data,allow_pickle=False)
    return buf.getvalue()


def check_pins():
    assert digest('s118-ledger.json')==PRE
    spec=read('s118-ledger.json')
    assert spec['lock']==digest('s118-lock.json')
    stamp=read('s118-lock.json')
    for n,h in {**stamp['source'],**stamp['code']}.items():
        assert digest(n)==h
    assert stamp['inputs']==digest('s112-lock.json')
    old=read('s112-lock.json')
    assert old['projections']==digest('s112-blind.npz')
    for n,h in old['files'].items():
        assert digest(n)==h
    return dict(prior=PRE,projections=old['projections'],code={n:digest(n) for n in CODE})


def main(check):
    start=time.process_time()
    log=check_pins()
    with np.load(ROOT/'s112-blind.npz',allow_pickle=False) as p:
        keep=p['keep99']
        assert ARMS=='HBDUT' and keep.sum()==384 and keep.shape==(480,)
        scores=np.zeros((5,480,2,2))
        for i,a in enumerate(ARMS):
            x=p[a]
            assert x.shape==(480,30) and (x[~keep]==0).all() and np.isfinite(x).all()
            for j,k in enumerate([16,32]):
                scores[i,keep,j]=affine(x[keep],k)
    output('s119-blind.npy',pack(scores),check)
    log.update(scores=digest('s119-blind.npy'),eligible=int(keep.sum()))
    output('s119-lock.json',encode(log),check)
    print('PASS S119 anonymous lock',digest('s119-lock.json'),'CPU',round(time.process_time()-start,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
