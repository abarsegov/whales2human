"""S38. Transfer one locked partition to a common acoustic continuation."""
import sys
import json
import math
from functools import lru_cache
from hashlib import sha256
from threadpoolctl import threadpool_limits
import time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s38_propose import ARMS,VIEWS,WINDOWS,spans,LOCK,TRACKS,PROP,PROPOSED,conditional,read,save,code,sha
import s38_source as src
DEN=88200
STEP=1536*16000
CASES=src.CASES
SEAL=ROOT/'s38-seal.json'


def table(label):
    return ROOT/('s38-'+label+'.csv')


def recover():
    proposal=json.loads(PROPOSED.read_text())
    lock=json.loads(LOCK.read_text())
    stamp=json.loads(SEAL.read_text())
    ref=ROOT/'s38-ref.json'
    assert sha(PROP)==proposal['proposals'] and sha(LOCK)==proposal['lock']
    assert proposal['counter']==code('s34_propose.py')=='d73ceca4f4d8de6b7b9d8b48051fb6fdc3bd466e75d00ab4ba68d683f1a3c624'
    assert proposal['code']==code('s38_propose.py') and lock['script']==code('s38_select.py')
    assert sha(TRACKS)==lock['predictions'] and sha(SEAL)==lock['seal'] and sha(ref)==stamp['ref']
    assert code('s38_source.py')==json.loads(ref.read_text())['source']
    return stamp['entries'],proposal['cpu']+lock['cpu']


POS=CASES[:4]
NULL=CASES[4:]


CHOICES=[(k,a,q) for k in (2,3,4) for a in range(k) for q in (-1,1)]
CONT=table('continuation')
FORE=table('forecasts')
FLOCK=ROOT/'s38-forecast-lock.json'
PHASES=192
angle=2*np.pi*np.arange(PHASES)/PHASES
kernel=np.exp(-.5*(((angle-2*np.pi/3+np.pi)%(2*np.pi)-np.pi)/.14)**2)
FILTER=kernel/kernel.sum()
EMIT=np.where(np.arange(PHASES)<PHASES//2,.99,.01)


def encode(z):
    return ' '.join(map(str,z))


def ints(s):
    return tuple(map(int,s.split()))


def detect(x):
    centers=np.arange(160000-3*256,320000+3*256,256)
    segments=x[centers[:,None]+np.arange(-256,256)]
    power=np.abs(np.fft.rfft(segments))**2
    lo=power[:,64:152].sum(1)
    hi=power[:,152:241].sum(1)
    energy=lo+hi
    windows=np.lib.stride_tricks.sliding_window_view(energy,7)
    take=np.flatnonzero((windows[:,3]>=20)&(np.argmax(windows,1)==3))+3
    t=centers[take]
    s=np.where(lo[take]>=hi[take],1,-1)
    assert np.all((t>=160000)&(t<320000)) and np.all(np.diff(t)>=1024)
    assert np.all(t[t>=192000]-1024>=176000)
    return t,s


def continuations(entries):
    lookup={(r['draw'],r['case'],r['view']):r for r in entries}
    out=[]
    for d in range(24):
        signals,fp,err=src.render(d)
        for c in CASES:
            for i,receiver in enumerate(('A','B')):
                x=signals[c][i]
                r=lookup[d,c,receiver]
                assert r['full']==sha256(x[:176000].tobytes()).hexdigest() and r['matched']==fp
                assert err==r['energy']
                t,s=detect(x)
                out.append(dict(draw=d,case=c,receiver=receiver,samples=encode(t),signs=encode(s),
                                wave=sha256(x.tobytes()).hexdigest()))
    assert len(out)==480
    save(CONT,out)
    return {(r['draw'],r['case'],r['receiver']):r for r in out}


@lru_cache(maxsize=1024)
def circular(signs):
    # Store P(+ | strictly earlier observations) before applying this mark.
    prior=np.full(PHASES,1/PHASES)
    p=[]
    for mark in signs:
        p.append(float(prior@EMIT))
        posterior=prior*(EMIT if mark==1 else 1-EMIT)
        full=np.convolve(posterior/posterior.sum(),FILTER)
        prior=full[:PHASES].copy()
        prior[:-1]+=full[PHASES:]
        assert prior.min()>=0 and abs(prior.sum()-1)<1e-12
    return np.asarray(p)


def predict(signs,L):
    x=np.asarray(signs,dtype=int)
    n=len(x)
    p=np.full((21,n),.5)
    for h,(k,a,q) in enumerate(CHOICES):
        closing=np.arange(k-1,n)
        closing=closing[(closing+L-a)%k==k-1]
        previous=x[closing[:,None]-np.arange(1,k)].prod(1)
        p[h,closing]=.5+.4*q*previous
    p[19,1:]=.5+.3*x[:-1]
    p[20]=circular(signs)
    assert np.isfinite(p).all() and np.all((p>0)&(p<1))
    return p


def forecast(signs,bridge,L,k,a,q):
    assert 0<=bridge<=len(signs) and set(signs)<={-1,1}
    p=predict(signs,L)
    earned=np.log(np.where(np.asarray(signs)[None,:]>0,p,1-p))[:,bridge:].sum(1)
    n=len(signs)-bridge
    vals=dict(N=n,scores=encode(earned),margin='',vs_fair='',vs_wave='',vs_shift='',vs_partition='',transfer=0)
    if k:
        index=CHOICES.index((k,a,q))
        advantage=earned[index]-earned
        advantage[index]=np.inf
        other=np.array([w==k and o!=a for w,o,_ in CHOICES])
        margin=float(min(advantage))
        vals.update(margin=margin,vs_fair=advantage[18],vs_wave=advantage[20],
                    vs_shift=min(advantage[:18][other]),vs_partition=min(advantage[:18]),
                    transfer=int(n>=48 and margin>=math.log(100)))
    return vals


def toy():
    x=(1,1,-1)*30
    for j in (0,1,4,29,83):
        y=x[:j]+tuple(-v for v in x[j:])
        assert np.array_equal(predict(x,7)[:,:j+1],predict(y,7)[:,:j+1])
    assert forecast((),0,0,0,0,0)['transfer']==0
    for a in range(3):
        spin=forecast(x,3,0,3,a,-1)
        assert abs(spin['vs_shift'])<1e-10 and spin['transfer']==0
    r=np.random.default_rng(370001)
    y=r.choice([-1,1],90)
    y[2::3]=y[0::3]*y[1::3]
    assert forecast(tuple(y),3,0,3,0,1)['transfer']==1
    assert forecast(tuple(y),3,0,3,0,-1)['transfer']==0
    print('PASS causal predictors, empty list, rotation, + and reversed signs',flush=True)


def main():
    start=time.process_time()
    entries,cpu=recover()
    assert not any(p.exists() for p in (FLOCK,CONT,FORE))
    candidates=read(PROP)
    assert len(candidates)==3840
    prior=sha(PROPOSED)
    target=continuations(entries)
    rows=[]
    for r in candidates:
        d,c,v=int(r['draw']),r['case'],r['view']
        rec='A' if v in ('A','E') else 'B'
        t=target[d,c,rec]
        signs=ints(t['signs'])
        bridge=sum(x<192000 for x in ints(t['samples']))
        pred=forecast(signs,bridge,*[int(r[x]) for x in ('L','k','a','q')])
        rows.append(dict(**r,receiver=rec,bridge=bridge,**pred))
    assert sha(PROPOSED)==prior
    save(FORE,rows)
    with FLOCK.open('x') as f:
        json.dump(dict(proposal_lock=prior,target=sha(CONT),forecasts=sha(FORE),
                       code=code('s38_forecast.py'),cpu=cpu+time.process_time()-start),f,indent=2)
    print('Locked 3840 blind forecasts',sha(FLOCK))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1):
        toy()
        if sys.argv[1:]!=['toy']:
            assert not sys.argv[1:]
            main()
