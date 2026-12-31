"""S141 input pins, measurement layout and shared checks."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s140_common import P,BASE,WIDTH,MS,sha,read,dump,save,array,table,checked
from s140_verify import validate
from s140_fit import features,stored_params

CODE=['s141-plan.md']+['s141_'+n+'.py' for n in ('common','extract','raw','fit','score','verify','examples')]
METHODS='HD'
SHAPE=BASE+(3,6)
TOL=1.e-7


def source():
    ledger='s140-ledger.json'
    assert sha(ledger)=='83c939f02c507dd6ce49f6d3f1291bebb60109c905acc16f4d94c43037e03199'
    ids=checked()
    old=validate()
    locks=read('s140-cell-lock.json')
    other=read(ledger)
    names=[ledger,'s140-cell-lock.json','s140-cells.npz','s140-lock.json',
           's140-predictions.npy','s140-scales.npz']+list(other['outputs'])
    return {**locks['inputs'],**locks['code'],**{n:sha(n) for n in names}},ids,old[:2]


def pin():
    return {n:sha(n) for n in CODE}


def sealed():
    files,ids,old=source()
    lock=read('s141-cell-lock.json')
    assert lock['inputs']==files and lock['code']==pin()
    assert lock['chunks']==read('s140-cell-lock.json')['chunks']
    assert lock['cells']==sha('s141-cells.npz')
    return ids,old


def block(prior,cross,index):
    """Columns z00, z01, z10, z11, X1 resampled to 0, X0 resampled to 1."""
    a=prior[index]
    b=cross[index]
    return np.stack((a[...,0,:,:],b[...,0,:],b[...,1,:],a[...,1,:,:],b[...,2,:],b[...,3,:]),axis=-2)


def standardized(prior,cross,index,m,scale):
    return features(block(prior,cross,index),stored_params(m,scale))


def locked():
    _,old=sealed()
    mark=read('s141-lock.json')
    assert mark['cells']==sha('s141-cell-lock.json') and mark['methods']==METHODS
    assert mark['predictions']==sha('s141-predictions.npy')
    p=np.load(P/'s141-predictions.npy',allow_pickle=False)
    assert p.shape==(2,*SHAPE) and np.isfinite(p).all()
    assert np.max(abs(p[...,[0,3]]-old.swapaxes(-1,-2)))<=TOL
    return p
