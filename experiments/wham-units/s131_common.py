"""Frozen S131 bookkeeping. No generator variables are used to fit projections."""
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s112_common import output,digest,tab,read,encode
INPUT='1942a0f4d09d8fd8ac3e35186eb948fa7004959db5dc81149f9228592da019eb'
CODE=['s131-plan.md','s131-inputs.json']+['s131_'+n+'.py' for n in
       ('common','source','preflight','collect','lock','score','examples','raw','verify')]
COMPACT=['s112_common.py','s112_verify.py','s112-lock.json','s112-blind.npz','s121-raw.npy',
         's122-raw.npy','s122-axes.npy','s122-fit.json','s130_lock.py','s130_score.py',
         's130_verify.py','s130_examples.py','s130-gates.json','s130-ledger.json','s130-lock.json']
US=1411200
PRED=['H','V','U','D','T']


def pins(full=False):
    assert digest('s131-inputs.json')==INPUT
    frozen=read('s131-inputs.json')
    assert len(frozen)==42 and len(set(CODE))==11
    for n in (frozen if full else COMPACT):
        assert digest(n)==frozen[n],n
    assert read('s130-gates.json')['ranges'][-1]['primary']=='passed'
    return {n:digest(n) for n in CODE}


def index():
    return np.random.default_rng([261231131,24,91]).permutation(288).reshape(24,3,2,2)


def eligible(seq):
    if len(seq)!=4 or len(seq[0])<10 or len(set(map(len,seq)))!=1:
        return False
    return bool(np.max(np.ptp(np.stack(seq),axis=0))<=70*US)


def calibration():
    with np.load(ROOT/'s112-blind.npz',allow_pickle=False) as p:
        keep=p['keep102']
    a=np.load(ROOT/'s122-raw.npy',allow_pickle=False)
    b=np.load(ROOT/'s121-raw.npy',allow_pickle=False)
    arrays=[a[0],a[1],b[3],a[5],b[4]]
    train=[np.sort(q[:960][keep].ravel()) for q in arrays]
    assert all(len(q)==23040 and np.isfinite(q).all() for q in train)
    return train


def ranks(raw):
    train=calibration()
    out=np.zeros(raw.shape,np.int32)
    for j,x in enumerate(train):
        ok=np.isfinite(raw[j])
        v=raw[j][ok]
        out[j,ok]=np.searchsorted(x,v)+np.searchsorted(x,v,side='right')-len(x)
    return out
