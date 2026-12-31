"""Shared integrity checks, anonymous event indexing and serializers for S102."""
import hashlib
import csv
import io
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
TICK=16*88200
ARMS='HDJKUT'
COND='GCSIN'
CODE=['s102-plan.md']+['s102_'+v+'.py' for v in ('common','source','preflight','collect','lock','score','examples','checks','guard')]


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


def index(seed=261231102):
    return np.random.default_rng([seed,24,91]).permutation(960).reshape(24,5,4,2)


def matched(*times):
    return len(times[0])>=10 and all(len(y)==len(times[0]) for y in times) and bool(np.all(np.ptp(np.stack(times),axis=0)<=70*TICK))
