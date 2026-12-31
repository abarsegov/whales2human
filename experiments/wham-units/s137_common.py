"""S137 archive and code guards. Compact runs only use locked vectors."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s136_fit import P as ROOT,read,sha as digest,dump as encode,save as output,table as tab
CODE=['s137-plan.md']+['s137_'+n+'.py' for n in
    ('common','source','preflight','collect','lock','raw','match','score','verify','examples')]
US=1411200


def pins(full=False):
    assert digest('s136-ledger.json')=='3fd327ea1e65a4f9c3b8b6d60a7c3a46b4f7aae3628963c4104979dea9af29d1'
    assert digest('s136-lock.json')==read('s136-ledger.json')['lock']
    base=read('s136-lock.json')
    assert digest('s136_fit.py')==base['code']['s136_fit.py']
    assert digest('s136-matrices.npy')==base['matrices']
    assert all(digest(k)==v for k,v in base['inputs'].items())
    if full:
        from s135_preflight import manifest
        assert manifest()['scripts']==read('s135-lock.json')['code']
    return {n:digest(n) for n in CODE}


def index():
    return np.random.default_rng([261231137,24,91]).permutation(288).reshape(36,2,2,2)


def support(a,b,center):
    lo,hi=center-512,center+512
    assert a.shape==b.shape and 0<=lo<hi<=len(a)
    assert a[:lo].tobytes()==b[:lo].tobytes() and a[hi:].tobytes()==b[hi:].tobytes()
    assert a[lo:hi].tobytes()!=b[lo:hi].tobytes()
