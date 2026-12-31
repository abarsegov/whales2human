"""Source identity and the previously frozen direct S142 distance audit."""
from pathlib import Path
import sys
import numpy as np
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from s142_graph import locked,sha,dump,read,table,save,METHODS
from s142_audit import main as verify_source

CODE=['s143-plan.md','s143-ordinal.md']+['s143_'+n+'.py' for n in ('source','rank','audit','score','verify','examples')]
L=243600
S=840
N=30
INDEX=np.where(~np.eye(N,dtype=bool))
PANELS=['BB','BI','IB','II','Y']
CLOCKS=['A0F0','A0F30','A30F0','A30F30','A0A30','F0F30']


def original():
    name='s142-ledger.json'
    assert sha(name)=='adb3d43feca2290ea95ce024154205c020e726c02f5ec40fe0c898ff4dbcc418'
    ledger=read(name)
    assert sha('s142-lock.json')==ledger['lock']
    lock=read('s142-lock.json')
    pins={**lock['inputs'],**lock['code'],**ledger['outputs'],name:sha(name),
          's142-lock.json':ledger['lock'],'s142-graphs.npz':lock['graphs'],'s142-support.csv':lock['support']}
    assert len(pins)==28 and all(sha(n)==v for n,v in pins.items())
    d,_=locked()
    assert lock['methods']==METHODS=='HDUTCQ'
    return d,pins


def code():
    return {n:sha(n) for n in CODE}


def sealed():
    d,pins=original()
    lock=read('s143-lock.json')
    assert lock['inputs']==pins and lock['code']==code() and sha('s143-ranks.npz')==lock['ranks']
    with np.load(P/'s143-ranks.npz',allow_pickle=False) as z:
        x,a,t,r=(z[n] for n in ('rank','adjusted','time','dimension'))
    assert d.shape==x.shape==a.shape==t.shape and r.shape==x.shape[1:-2]
    assert np.isfinite(t).all()
    return d,x.astype(np.int64),a.astype(np.int64),t,r


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        original()
        verify_source()
    print('PASS S143 all 28 pinned S142 files and direct measurement audit')
