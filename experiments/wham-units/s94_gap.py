"""S94 portable blind decision rule. No target definitions or model imports."""
from pathlib import Path
import json
import hashlib
import sys
import numpy as np
from threadpoolctl import threadpool_limits

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'s94-events.npz'
LOCK=ROOT/'s94-lock.json'
ARMS='HDJKUT'
MODES=('Pooled','Base','Shift')
TICK=16*88200
FILES=('s94-plan.md','s94_source.py','s94_preflight.py','s94_collect.py',
       's94_lock.py','s94_gap.py','s94_score.py','s94_examples.py')


def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        while b:=f.read(1<<20):
            h.update(b)
    return h.hexdigest()


def read(name):
    return json.loads((ROOT/name).read_bytes())


def save(p,b,check):
    if check:
        assert p.read_bytes()==b,p.name
    else:
        with p.open('xb') as f:
            f.write(b)


def encode(v):
    return (json.dumps(v,allow_nan=False,indent=1)+'\n').encode()


def indices():
    return np.random.default_rng([26123194,24,91]).permutation(384).reshape(24,4,2,2)


def center(x):
    z=x.astype(float)-x.mean(axis=0)
    norm=np.linalg.norm(z)
    return z/norm if norm else None


def view(rows,mode):
    want=(0,1) if mode==0 else (mode-1,)
    if any(len(rows[i][0])<10 for i in want):
        return None
    if mode==0:
        a,b=(z[0] for z in rows)
        if len(a)!=len(b) or abs(a-b).max()>70*TICK:
            return None
    parts=[center(rows[i][1]) for i in want]
    if any(x is None for x in parts):
        return None
    return center((parts[0]+parts[1])/2) if mode==0 else parts[0]


def direction(a,b,reverse):
    if a is None:
        return 0,0,None
    s,u=np.linalg.eigh(a@a.T)
    if s[-1]-s[-2]<=1.e-10*s[-1]:
        return 0,0,None
    v=a.T@u[:,-1]/np.sqrt(s[-1])
    x=a@v
    t=np.sort(x)
    span=t[-1]-t[0]
    k=np.arange(1,len(x))
    valid=(np.diff(t)>=.4*span)&(5*k>=len(x))&(5*k<=4*len(x))
    positions=k[valid]
    if len(positions)!=1 or b is None:
        return len(positions),0,None
    split=positions[0]
    cut=(t[split-1]+t[split])/2
    y=b@v
    if min(np.sum(y<cut),np.sum(y>cut))*5<len(y) or np.min(abs(y-cut))<.1*span:
        return 1,0,None
    z=np.r_[y,x] if reverse else np.r_[x,y]
    labels=z>cut
    return 1,1,(labels^labels[0]).astype(int).tolist()


def decision(a,b):
    f=direction(a,b,False)
    g=direction(b,a,True)
    labels=[f[2],g[2]]
    agree=0
    if f[1] and g[1]:
        x,y=map(np.asarray,labels)
        agree=int(max(np.sum(x==y),np.sum(x!=y)))
    call=int(bool(agree) and 10*agree>=9*len(labels[0]))
    return dict(usable=int(a is not None and b is not None),candidates=[f[0],g[0]],
                transfer=[f[1],g[1]],agree=agree,call=call,labels=labels)


def detect():
    idx=indices()
    out=[]
    with np.load(DATA,allow_pickle=False) as z:
        assert len(z.files)==384*8
        for d,c in np.ndindex(24,4):
            for a in ARMS:
                rows=[]
                for r in range(2):
                    record=[]
                    for i in idx[d,c,:,r]:
                        t=z[str(i)+('_wh' if a in 'HD' else '_ac')]
                        x=z[str(i)+'_'+a]
                        assert t.ndim==1 and x.ndim==2 and len(t)==len(x)
                        assert np.isfinite(x).all() and np.all(np.diff(t)>0)
                        record.append((t,x))
                    rows.append(record)
                for m in range(3):
                    out.append(decision(*[view(rec,m) for rec in rows]))
    assert len(out)==1728
    return out


def binding():
    h=sha(ROOT/'s94-preflight.json')
    assert h==read('s94-seal.json')['preflight']
    assert {n:sha(ROOT/n) for n in FILES}==read('s94-preflight.json')['scripts']
    return dict(seal=sha(ROOT/'s94-seal.json'),preflight=h,events=sha(DATA),
                decisions=sha(ROOT/'s94-blind.json'))


def freeze(check):
    save(ROOT/'s94-blind.json',encode(detect()),check)
    save(LOCK,encode(binding()),check)
    print('PASS S94 blind lock 1728 decisions',sha(LOCK))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]!=['--check']:
        raise ValueError('Use --check for portable replay')
    with threadpool_limits(1):
        freeze(True)
