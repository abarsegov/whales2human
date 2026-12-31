"""Shared integrity checks, anonymous event indexing and serializers for S100."""
import hashlib
import csv
import io
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
TICK=16*88200
ARMS='HDJKUT'
COND='BMWARN'
CODE=['s100-plan.md']+['s100_'+v+'.py' for v in ('common','source','preflight','collect','lock','score','examples')]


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


def index(seed=261231100):
    return np.random.default_rng([seed,24,91]).permutation(576).reshape(24,6,2,2)


def matched(*times):
    return len(times[0])>=10 and all(len(y)==len(times[0]) for y in times) and bool(np.all(np.ptp(np.stack(times),axis=0)<=70*TICK))

OLD=['s99-ledger.json','s99-lock.json','s99-blind.npz']


def directions():
    assert h(OLD[0])=='013cc34c95140f16c8f21ca0d7babe10476faa5e4602033145ba8ed441caec1d'
    assert h(OLD[1])==load(OLD[0])['lock'] and h(OLD[2])==load(OLD[1])['predictions']
    with np.load(ROOT/OLD[2],allow_pickle=False) as bank:
        vectors={a:bank[a] for a in ARMS}
    for a,v in vectors.items():
        assert v.shape==(2,dict(H=1280,D=32,J=1280,K=32,U=4,T=1)[a])
        assert np.allclose(np.linalg.norm(v,axis=1),1.)
    return vectors
