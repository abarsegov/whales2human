"""Shared S107 archive checks and origin-free anonymous identifiers."""
import hashlib,csv,io,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
TICK=1411200
ARMS=('H','B','M','P','V','D','E','U','T')
K={102:(0,64,128,192),99:(0,3)}
COND='GCSIN'
CODE=['s107-plan.md','s107_common.py','s107_extract.py','s107_lock.py','s107_score.py','s107_examples.py']
OLD=[f's{b}-{n}' for b in K for n in ('ledger.json','lock.json','seal.json','events.npz','truth.json','preflight.json')]
OLD+=['s102-stop.json','s106-ledger.json','s106-lock.json','s106-blind.npz']
PINS={102:'77b62db8b1ab045461d180a0d10a5e892617c0b3ae0115346b90a5c4383d58d2',
      99:'013cc34c95140f16c8f21ca0d7babe10476faa5e4602033145ba8ed441caec1d'}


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


def index(b):
    n=len(K[b])
    rng=np.random.default_rng([int('261231'+str(b)),24,91])
    return rng.permutation(240*n).reshape(24,5,n,2)


def anonymous(b):
    idx=index(b)
    return [sorted(map(tuple,idx[:,:,:,r].reshape(-1,len(K[b])).tolist())) for r in (0,1)]


def sources():
    refs=ident(OLD+CODE)
    assert refs['s102-stop.json']=='bba58ea54ae189cbe6545bc123a1e838f41ae35d82f2b314c80d54b5470130e5'
    assert load('s102-stop.json')['registered_result']=='STOP'
    assert refs['s106-ledger.json']=='0dbce4d7aada7bf8e5685b51ea0568077d56b26f5054f3ffeeafe872543e94ee'
    assert refs['s106-lock.json']==load('s106-ledger.json')['lock']
    assert refs['s106-blind.npz']==load('s106-lock.json')['predictions']
    seen=[set(),set()]
    for b in K:
        t=f's{b}-'
        assert refs[t+'ledger.json']==PINS[b]
        ledger,lock,seal,pre=[load(t+n+'.json') for n in ('ledger','lock','seal','preflight')]
        assert refs[t+'lock.json']==ledger['lock']
        assert refs[t+'seal.json']==lock['seal']
        assert refs[t+'events.npz']==lock['events']
        assert refs[t+'truth.json']==ledger['truth']==seal['truth']
        assert refs[t+'preflight.json']==lock['preflight']==seal['preflight']
        assert len(pre['pairs'])==240*len(K[b]) and len(pre['engineering'])==3
        for pair in pre['pairs']+pre['engineering']:
            assert len(pair)==2
            for which,fp in enumerate(pair):
                assert fp not in seen[which]
                seen[which].add(fp)
    return refs


def supported(stamps):
    n=len(stamps[0])
    assert all(x.ndim==1 and x.dtype==np.int64 and (np.diff(x)>0).all() for x in stamps)
    return n>=10 and all(len(x)==n for x in stamps) and np.ptp(stamps,axis=0).max()<=70*TICK


def inputs():
    refs=sources()
    meta=load('s107-cache.json')
    assert meta['files']==refs
    extra=ident(['s107-cache.json','s107-cache.npz'])
    assert extra['s107-cache.npz']==meta['cache']
    return {**refs,**extra}
