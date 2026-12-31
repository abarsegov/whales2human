"""S112 immutable input set. No training targets are needed to fit."""
from pathlib import Path
import hashlib,json,csv,io
import numpy as np
ROOT=Path(__file__).resolve().parent
CACHE='e1a4398ca00cfb1a7931196d6d8b03ee85cb448764037736ffbf51b33045c906'
WIDTH=dict(H=1280,D=32,U=4,T=1)
ARMS='HBDUT'
TICK=1411200
CODE=['s112-plan.md','s112_common.py','s112_lock.py','s112_score.py','s112_examples.py']
BIG=['s102-events.npz','s99-events.npz','s107-cache.npz']

def digest(n):
    g=hashlib.sha256()
    with (ROOT/n).open('rb') as f:
        while b:=f.read(2**20):
            g.update(b)
    return g.hexdigest()


def read(n):
    return json.loads((ROOT/n).read_bytes())


def encode(x):
    return (json.dumps(x,indent=1,allow_nan=False)+'\n').encode()


def tab(rows):
    o=io.StringIO()
    w=csv.DictWriter(o,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return o.getvalue().encode()


def output(name,buf,check):
    if check:
        assert (ROOT/name).read_bytes()==buf,name
    else:
        with (ROOT/name).open('xb') as fp:
            fp.write(buf)



def index(b):
    k=4 if b==102 else 2
    return np.random.default_rng([int('261231'+str(b)),24,91]).permutation(240*k).reshape(24,5,k,2)


def sources(large):
    assert digest('s107-cache.json')==CACHE
    meta=read('s107-cache.json')
    files=meta['files']
    assert read('s102-stop.json')['registered_result']=='STOP'
    refs={'s102-stop.json':files['s102-stop.json'],'s107-cache.json':CACHE}
    bulk={'s107-cache.npz':meta['cache']}
    seen=[set(),set()]
    for b,k in [(102,4),(99,2)]:
        pre=f's{b}-preflight.json'
        truth=f's{b}-truth.json'
        ev=f's{b}-events.npz'
        refs[pre],refs[truth]=files[pre],files[truth]
        bulk[ev]=files[ev]
        checks=read(pre)
        assert len(checks['pairs'])==240*k and len(checks['engineering'])==3
        for pair in checks['pairs']+checks['engineering']:
            assert len(pair)==2
            for j,fp in enumerate(pair):
                assert fp not in seen[j]
                seen[j].add(fp)
    assert all(digest(n)==v for n,v in refs.items())
    if large:
        assert all(digest(n)==v for n,v in bulk.items())
    return {**refs,**{name:digest(name) for name in CODE}},bulk
