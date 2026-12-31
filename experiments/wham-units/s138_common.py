"""S138 archive and code guards. Compact runs only use locked vectors."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s136_fit import P as ROOT,read,sha as digest,dump as encode,save as output,table as tab
CODE=['s138-plan.md']+['s138_'+n+'.py' for n in
    ('common','source','preflight','collect','lock','raw','blind','score','verify','examples')]
US=1411200


def pins(full=False):
    assert digest('s136_fit.py')=='fb667a76162e5479a6b0341de2ff996dab808b261117b57996a57aa74947941a'
    if full:
        from s137_preflight import manifest
        assert digest('s137-ledger.json')=='73a1cd56a20b2e58e73be4a2b77da0c945f32bfeab976d21fa3e13eca5ec2795'
        assert digest('s137-preflight.json')=='83be9b10f6369d42c44b0ce64bc98b0cbf872c42f4deba056620674ff592a237'
        assert manifest()['scripts']==read('s137-lock.json')['code']
    return {n:digest(n) for n in CODE}


def index():
    return np.random.default_rng([261231138,8,91]).permutation(608).reshape(8,19,2,2)


def groups(ids,d,r):
    perm=np.random.default_rng([261231138,d,100*r+8]).permutation(3)
    return ids[d,:18,:,r].reshape(3,6,2)[perm]


def support(a,b,center):
    lo,hi=center-512,center+512
    assert a.shape==b.shape and 0<=lo<hi<=len(a)
    assert a[:lo].tobytes()==b[:lo].tobytes() and a[hi:].tobytes()==b[hi:].tobytes()
    assert a[lo:hi].tobytes()!=b[lo:hi].tobytes()
