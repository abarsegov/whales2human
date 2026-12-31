"""S102 separate ideal-observer calibration simulation. No measured inputs."""
from pathlib import Path
import json,hashlib,sys,math
import numpy as np
from scipy.integrate import quad
from scipy.stats import beta,binom
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
KEYS='PVMR'
N=16384
NS=128


def constants():
    q=quad(lambda x:1-np.tanh(40*x),0,1,epsabs=1e-14)[0]
    r=quad(lambda x:x*(1-np.tanh(40*x)),0,1,epsabs=1e-14)[0]
    a=1/(1-4*q+6*r)
    b=a*(-6*q+12*r)
    assert .8*a*a<1 and -1<b<0 and a*np.tanh(40)+b>0
    return a,b


def reference(law,a,b):
    t=1/40
    h=t if law==0 else a*math.log(math.cosh(1))/40+b*t*t/2
    p=t*(2-t)/2-.4*h*(2-h)
    return float(binom.cdf(5,720,p))


def sample(law,block,a,b):
    g=np.random.default_rng([261231102,305,law,block])
    u=g.random((NS,48,30))
    first=np.where(g.random((NS,48))>=.5,1,-1)
    m=1. if law==0 else a*np.tanh(40*u)+b*u
    p=.9 if law==0 else .5+.4*m[:,:,:-1]*m[:,:,1:]
    steps=np.where(g.random((NS,48,29))<p,-1,1)
    signs=np.concatenate((first[:,:,None],steps),axis=2).cumprod(2)
    return u*signs


def counts(x):
    def decisions(z):
        l=z[:,:,::2]
        r=z[:,:,1::2]
        both=np.sign(l)==np.sign(r)
        return (both & (np.minimum(abs(l),abs(r))<=.025)).sum(axis=(1,2))
    def endpoints(ax):
        lo=x.min(ax,keepdims=True)
        hi=x.max(ax,keepdims=True)
        assert np.all(hi>lo)
        return 2*((x-lo)/(hi-lo))-1
    z=x/abs(x).max(2,keepdims=True)
    return np.stack([decisions(u) for u in (x,z,endpoints((1,2)),endpoints(2))],axis=1)


def estimate(t):
    k=int(t.sum())
    assert t.size==N
    p=.01/16
    left=float(beta.ppf(p,k,N-k+1)) if k else 0.
    right=float(beta.isf(p,k+1,N-k)) if k<N else 1.
    return dict(n=k,rate=k/N,lo=left,hi=right)


def describe(arr,law,a,b):
    assert arr.shape==(N,4) and arr.min()>=0 and arr.max()<=720
    call=arr<=5
    result={}
    for j,name in enumerate(KEYS):
        s=estimate(call[:,j])
        result[name]=dict(**s,lost=int(np.sum(call[:,0]&~call[:,j])),
                          gained=int(np.sum(~call[:,0]&call[:,j])))
    prob=reference(law,a,b)
    assert abs(result['P']['rate']-prob)<=.02
    return dict(group=result,reference=prob,sha256=hashlib.sha256(arr.astype('<u2').tobytes()).hexdigest())


def main(check):
    a,b=constants()
    out={}
    blocks=[]
    for law,name in enumerate('GS'):
        data=[]
        for j in range(128):
            arr=counts(sample(law,j,a,b))
            data.append(arr)
            blocks.append([name,j,*map(int,(arr<=5).sum(0))])
        out[name]=describe(np.vstack(data),law,a,b)
    decisions={}
    for v in KEYS:
        g,s=[out[n]['group'][v] for n in 'GS']
        ok=g['lo']>=.80 and s['hi']<=.05
        no=g['hi']<.80 or s['lo']>.05
        decisions[v]='qualify' if ok else 'ruled out' if no else 'unresolved'
    assert decisions['P']=='qualify'
    out['decisions']=decisions
    out['inputs']={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
                   for n in ('s102-calibration-plan.md','s102_calibration.py')}
    out['blocks']=blocks
    raw=(json.dumps(out,indent=1,allow_nan=False)+'\n').encode()
    path=ROOT/'s102-calibration.json'
    if check:
        assert path.read_bytes()==raw
    else:
        with path.open('xb') as f:
            f.write(raw)
    print('PASS S102 calibration',hashlib.sha256(raw).hexdigest())


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise RuntimeError('Use assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
