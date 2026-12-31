"""S105 optimal discrimination on fresh, stationary synthetic delay paths."""
import csv,hashlib,io,json,math,sys,time
from pathlib import Path
import numpy as np
from scipy.special import expit,roots_legendre
from scipy.stats import binom
from threadpoolctl import threadpool_limits

ROOT=Path(__file__).resolve().parent
N=65536
BATCH=512
SEED=261231105
MARGIN=1.e-7
SIZE=(1,4,16,48)
CHANNELS='ERFZB'
LAW='GS'
SOURCES=('s105-plan.md','s105_oracle.py','s105_examples.py')
FILES=('s105-scores.npy','s105-results.csv','s105-null.csv','s105-model.json')
LIMIT=90*60


def fingerprint(names):
    return {n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names}


def emit(path,raw,check):
    if check:
        assert (ROOT/path).read_bytes()==raw,path
    else:
        with (ROOT/path).open('xb') as out:
            out.write(raw)


def encode(x):
    return (json.dumps(x,indent=1,allow_nan=False)+'\n').encode()


def tab(rows):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return s.getvalue().encode()


def parameters():
    z,w=roots_legendre(160)
    u=(z+1)/2
    t=np.tanh(40*u)
    a,b=np.linalg.solve([[w@t/2,.5],[(w*u)@t/2,1./3]],[1.,.5])
    assert 1<a<100/93 and b<0 and a*np.tanh(40)+b>0 and .8*a*a<1
    assert max(abs(np.array([w@(a*t+b*u),(w*u)@(a*t+b*u)])-[2,1]))<1.e-12
    return float(a),float(b)


A,B=parameters()
EDGES=dict(R=np.r_[-1.,(np.arange(-80,80)+.5)/80,1.],
           F=np.array([-1.,-.025,0.,.025,1.]),
           Z=np.array([-1.,-.025,.025,1.]),B=np.array([-1.,0.,1.]))


def smooth(x):
    return A*np.tanh(40*x)+B*x


def prepare(c):
    # Compute bin first and second moments for both hypotheses.
    edges=EDGES[c]
    left,right=edges[:-1],edges[1:]
    m=(np.abs(right)-np.abs(left))/(right-left)
    m=np.clip(m,-1,1)
    z,w=roots_legendre(160)
    vals=smooth((right+left)[:,None]/2+(right-left)[:,None]*z/2)
    g=np.stack([m,np.ones_like(m)])
    s=np.stack([vals@w/2,(vals**2)@w/2])
    both=np.stack([g,s])
    # Make symmetry exact at zero and in reflected bins.
    both[:,0]=(both[:,0]-both[:,0,::-1])/2
    both[:,1]=(both[:,1]+both[:,1,::-1])/2
    assert np.all(both[:,1]+1.e-13>=both[:,0]**2)
    assert np.all(.8*(both[:,1]-both[:,0]**2)/(1-.8*A*abs(both[:,0]))**2<.91)
    return both


MOM={c:prepare(c) for c in EDGES}


def observe(x,c):
    pos=x>=0
    outer=np.abs(x)>.025
    if c=='R':
        return 80+(np.copysign(np.floor(80*np.abs(x)+.5),x)).astype(np.int16)
    if c=='B':
        return pos.astype(np.int8)
    if c=='F':
        return np.where(pos,2+outer,1-outer)
    if c=='Z':
        return np.where(outer,2*pos,1)
    raise KeyError(c)


def logprob(c,idx,law):
    m,q=MOM[c][law]
    h=m[idx[0]]
    ll=np.zeros_like(h)
    for j in idx[1:]:
        a=m[j]
        denom=1-.8*h*a
        ll+=np.log(denom)
        h=(a-.8*q[j]*h)/denom
    return ll


def llr(x,c):
    if c=='E':
        v=smooth(x)
        return np.sum(np.where(x[1:]*x[:-1]<0,math.log(1.8),math.log(.2))-
                      np.log1p(-.8*v[1:]*v[:-1]),axis=0)
    idx=observe(x,c)
    return logprob(c,idx,0)-logprob(c,idx,1)


def sample(law,batch):
    rng=np.random.Generator(np.random.PCG64([SEED,law,batch]))
    n=BATCH*SIZE[-1]
    u=rng.random((30,n))
    assert np.all(u>0)
    first=np.where(rng.random(n)<.5,1.,-1.)
    p=.1
    if law==1:
        m=smooth(u)
        p=.5-.4*m[1:]*m[:-1]
        assert p.min()>0 and p.max()<1
    step=np.where(rng.random((29,n))<p,1.,-1.)
    u[0]*=first
    u[1:]*=first*np.cumprod(step,axis=0)
    return u


def generate(start):
    out=np.empty((2,len(CHANNELS),len(SIZE),N))
    for i in range(N//BATCH):
        for law in range(2):
            x=sample(law,i)
            for j,c in enumerate(CHANNELS):
                scores=llr(x,c).reshape(BATCH,-1)
                cum=scores.cumsum(axis=1)
                out[law,j,:,i*BATCH:(i+1)*BATCH]=cum[:,np.array(SIZE)-1].T
        assert time.process_time()-start<LIMIT
    assert np.isfinite(out).all()
    return out


def radius(n):
    return math.sqrt(math.log(20000)/(2*n))


def detection(g,s,e,margin=MARGIN):
    # With k=floor(n*alpha), > cutoff accepts at most k and >= accepts at least k+1.
    v=np.sort(s)[::-1]
    lo=v[math.floor(len(v)*(.05-e))]
    hi=v[math.floor(len(v)*(.05+e))]
    lower=max(0.,float(np.mean(g>lo+2*margin))-e)
    upper=min(1.,float(np.mean(g>=hi-2*margin))+e)
    assert 0<=lower<=upper<=1
    return lower,upper


def label(lo,hi):
    return 'achievable' if lo>=.8 else ('excluded' if hi<.8 else 'unresolved')


def null(x):
    a,b=x[::2],x[1::2]
    return float(np.mean((a>b)+.5*(a==b)))


def analyze(out):
    data=[]
    tests=[]
    e=radius(N)
    for j,c in enumerate(CHANNELS):
        for i,n in enumerate(SIZE):
            g,s=out[:,j,i]
            row=dict(channel=c,paths=n)
            dp=.5*(expit(abs(g)).mean()+expit(abs(s)).mean())
            pp=expit(abs(g-s)).mean()
            for k,p in [('single',dp),('pair',pp)]:
                low=max(.5,p-e-MARGIN)
                high=min(1.,p+e+MARGIN)
                row.update({k:p,k+'_lo':low,k+'_hi':high,k+'_80':label(low,high)})
            l,h=detection(g,s,e)
            row.update(power_lo=l,power_hi=h,power_80=label(l,h))
            for k in ['pair_lo','pair','pair_hi']:
                row['wins18_'+k]=binom.sf(17,24,row[k]) if n==1 else None
            data.append(row)
            if n==1:
                for name,x in zip(LAW,(g,s)):
                    p=null(x)
                    eps=radius(N//2)
                    ok=abs(p-.5)<=eps
                    tests.append(dict(channel=c,law=name,n=N//2,accuracy=p,radius=eps,passed=int(ok)))
    return data,tests


def main(check=False):
    start=time.process_time()
    before=fingerprint(SOURCES)
    if not check:
        emit('s105-start.json',encode(before),False)
    out=generate(start)
    rows,nulls=analyze(out)
    emit('s105-null.csv',tab(nulls),check)
    assert all(t['passed'] for t in nulls)
    buf=io.BytesIO()
    np.save(buf,out,allow_pickle=False)
    emit(FILES[0],buf.getvalue(),check)
    emit(FILES[1],tab(rows),check)
    model=dict(A=A,B=B,N=N,seed=SEED,batch=BATCH,channels=CHANNELS,paths=SIZE,
               radius=radius(N),moments={c:q.tolist() for c,q in MOM.items()})
    emit(FILES[3],encode(model),check)
    assert before==fingerprint(SOURCES)
    ledger=dict(sources=before,outputs=fingerprint(FILES))
    emit('s105-ledger.json',encode(ledger),check)
    elapsed=time.process_time()-start
    assert elapsed<LIMIT
    print('PASS S105 simulation',fingerprint(['s105-ledger.json'])['s105-ledger.json'],'CPU',round(elapsed,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
