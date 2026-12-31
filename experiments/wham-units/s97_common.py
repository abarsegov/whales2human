"""Shared integrity checks, anonymous event indexing and serializers for S97."""
import hashlib
import csv
import io
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
TICK=16*88200
DIM={'H':1280,'D':32,'J':1280,'K':32,'T':1,'X':1280,'U':4,'L':1}
ARMS='HDJKTX'
COND='GRFN'
CODE=['s97-plan.md']+['s97_'+v+'.py' for v in ('common','fit','source','native','preflight','collect','lock','score','examples')]


def sha(path):
    with path.open('rb') as f:
        g=hashlib.sha256()
        while block:=f.read(1048576):
            g.update(block)
        return g.hexdigest()


def h(n):
    return sha(ROOT/n)


def load(n):
    return json.loads((ROOT/n).read_bytes())


def ident(files):
    return {n:h(n) for n in files}


def encode(v):
    return (json.dumps(v,allow_nan=False,indent=1)+'\n').encode()


def put(n,raw,check=False):
    path=ROOT/n
    if check:
        assert path.read_bytes()==raw,n
    else:
        with path.open('xb') as f:
            f.write(raw)


def tab(rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return f.getvalue().encode()


def index(seed=26123197):
    return np.random.default_rng([seed,24,91]).permutation(384).reshape(24,4,2,2)


def matched(*times):
    return len(times[0])>=10 and all(len(y)==len(times[0]) for y in times) and bool(np.all(np.ptp(np.stack(times),axis=0)<=70*TICK))


def apply(q,x):
    # q stores intercept, selected half-spacing (or zero), then placement weights.
    return q[0]+np.einsum('jk,jnk->n',q[2:].reshape(len(x),-1),x)


def models():
    f=load('s97-fit.json')
    assert f['code']==ident(CODE) and f['maps']==h('s97-maps.npz')
    with np.load(ROOT/'s97-maps.npz',allow_pickle=False) as z:
        return {k:z[k] for k in z.files}


def native():
    models()
    a=load('s97-native.json')
    assert a['fit']==h('s97-fit.json') and a['bank']==h('s97-acoustic.npz')
    return a
