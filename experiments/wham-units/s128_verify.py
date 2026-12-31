"""S128 independent regeneration using integral moments and unnormalized messages."""
from pathlib import Path
from itertools import product
from math import comb, log1p, exp
import sys,time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import betainc
from threadpoolctl import threadpool_limits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import s112_verify as check
from s119_verify import fun
from s127_verify import sources,count as direct

PRIOR='f9895544a464c8f2d2ebbbf05b00602ce5091797ff48c1f919378a058f6aefe5'
ARCH='JABQDWFZE'
METHODS='QDWFZEN'
N=1024
BAD=0.
MASK=np.array(list(product((0,1),repeat=12)),dtype=np.int64)
EDGES=[[.025,.05,.2,.6],[.2,.4,.6,.8]]


def close(x,y):
    global BAD
    assert np.shape(x)==np.shape(y)
    e=float(np.max(np.abs(np.asarray(x)-y)))
    assert e<=1e-8,e
    BAD=max(e,BAD)


def ints(x):
    return np.trunc(x*10**8+np.copysign(.5,x)).astype(np.int64)


def read(k):
    return np.load(P/('s128-'+k+'.npy'),allow_pickle=False)


def rows(k):
    return iter(check.get('s128-'+k+'.csv'))


def basis(edges):
    ab=[0.]+edges+[1.]
    p=[]
    tab=[]
    for s in [-1.,1.]:
        for a,b in zip(ab,ab[1:]):
            p.append((b-a)/2)
            m,v=[quad(lambda x:fun(s*x)**k,a,b,epsabs=1e-14)[0]/(b-a) for k in (1,2)]
            tab.append([s,1.,m,v])
    return np.array(p),np.array(tab)


def classify(x,edges):
    return np.digitize(abs(x),edges,right=True)+5*(x>=0)


def message(data):
    m=data[...,::2]
    q=data[...,1::2]
    a=np.ones(m.shape[:-2]+(2,))
    b=np.zeros_like(a)
    for i in range(30):
        x=m[...,i,:]
        a,b=a-.8*b*x,a*x-.8*b*q[...,i,:]
    assert (a>0).all()
    return np.log(a[...,0])-np.log(a[...,1])


def inferred(labels,base,p):
    n=np.bincount(labels.ravel(),minlength=10)
    assert n.sum()==720
    # For each observed code add an extra weighted true row to the shared half counts.
    w=p/(2*n+10)
    factors=w*2*n
    return (w@base+factors[:,None]*base)/(w.sum()+factors[:,None])


def archive():
    ledger=check.read('s128-ledger.json')
    assert ledger['prior']==PRIOR==check.sha('s127-ledger.json')
    assert len(ledger['code'])==4 and len(ledger['outputs'])==8
    assert all(check.sha(k)==v for k,v in {**ledger['code'],**ledger['outputs']}.items())
    obs,x=sources()
    books=[basis(e) for e in EDGES]
    q,w=[classify(x,e) for e in EDGES]
    p,z=books[0]
    v,u=books[1]
    result=np.zeros((len(ARCH),24))
    for i in [0,1]:
        tr=np.arange(12)+12*i
        te=np.arange(12)+12*(1-i)
        hist=np.full((10,4,3),.5)
        for s,m,k in zip(q[tr,3].ravel(),obs[2,tr,3].ravel(),obs[1,tr,3].ravel()):
            hist[s,m,k]+=1
        hist/=hist.sum((1,2),keepdims=True)
        observed=np.zeros((3,12,4,2,30,4))
        for ix in np.ndindex(12,4,2,30):
            at=(te[ix[0]],*ix[1:])
            l=int(obs[(2,*at)])
            h=int(obs[(1,*at)])
            code=int(q[at])
            sign=np.arange(10)//5==code//5
            mag=np.arange(10)%5==code%5
            likelihoods=[hist[:,l,h],hist[:,l,:].sum(1)*sign,hist[:,:,h].sum(1)*mag]
            for method,t in enumerate(likelihoods):
                observed[(method,*ix)]=np.average(z,weights=p*t,axis=0)
        exact=x[te]
        inputs=[*observed,z[q[te]],inferred(q[tr,3],z,p)[q[te]],u[w[te]],inferred(w[tr,3],u,v)[w[te]],
                basis([])[1][(exact>0).astype(int)],
                np.stack([np.sign(exact),np.ones_like(exact),fun(exact),fun(exact)**2],axis=-1)]
        score=message(np.array(inputs))
        val=(score[:,:,0]-score[:,:,2]).sum(-1)
        result[:,te]=val
    data=read('observed')
    close(result,data)
    assert np.array_equal(ints(result),ints(data))
    r=rows('archive')
    for tag,d in zip(ARCH,result):
        a,b=d[:12].sum(),d[12:].sum()
        tail=direct(ints(d))
        good=tail*40<=2**24 and int(ints(d).sum())>0 and min(a,b)>0
        check.verify(next(r),method=tag,first=a,second=b,total=d.sum(),wins=int((d>0).sum()),
                     losses=int((d<0).sum()),tail=tail,p=tail/2**24,
                     logloss=sum(log1p(exp(-x)) for x in d)/24,passed=int(good))
    assert next(r,None) is None
    l=np.log(1+np.exp(-result)).mean(1)
    gap=check.read('s128-loss.json')
    close([gap[n] for n in ['J_to_A','J_to_B','J_to_Q','interaction']],
          np.array([l[1]-l[0],l[2]-l[0],l[3]-l[0],l[0]+l[3]-l[2]-l[1]]))
    return books


def sample(i,books):
    def gen(k,n):
        return np.random.Generator(np.random.PCG64((261231128,i,k))).random(n)
    m=gen(0,1440).reshape(48,30)
    ps=.5+.4*fun(m[:,:29])*fun(m[:,1:])
    signals=[]
    for k,prob in enumerate([.9,ps,ps],1):
        c=gen(k,1440).reshape(m.shape)
        flips=np.column_stack([c[:,0]<.5,c[:,1:]<prob])
        signals.append(m*np.where(np.cumsum(flips,axis=1)%2,-1.,1.))
    x=np.array(signals).reshape(3,24,2,30)
    data=[]
    cal=[2*gen(j,720)-1 for j in [4,5]]
    for boundaries,(w,t) in zip(EDGES,books):
        z=classify(x,boundaries)
        exact=t[z]
        if not data:
            assert not np.any(message(.5*(t[:5]+t[5:])[z[0]%5]))
        fitted=[]
        for j,a in enumerate(cal):
            table=inferred(classify(a,boundaries),t,w)
            fitted.append(table[z[:,12*j:12*(j+1)]])
        data.extend([exact,np.concatenate(fitted,axis=1)])
    data.append(SIGN[(x>0).astype(int)])
    data.append(np.stack([np.sign(x),np.ones_like(x),fun(x),fun(x)**2],axis=-1))
    values=message(np.array(data)).sum(-1)
    return np.vstack((values[:,0]-values[:,1],values[0,1]-values[0,2]))


SIGN=basis([])[1]



def subset(v):
    # Inverting a subset increases the sum iff its original subtotal was negative.
    a=MASK@v[:12]
    b=np.sort(MASK@v[12:])
    return int(np.searchsorted(b,-a,side='right').sum())


def survival(n,p):
    return betainc(n,N+1-n,p) if n else 1.


def audit(books):
    fresh=np.array([sample(i,books) for i in range(N)])
    saved=read('draws')
    assert fresh.shape==(N,7,24)
    close(fresh,saved)
    v=ints(fresh)
    assert np.array_equal(v,ints(saved))
    count=np.array([subset(row) for row in v.reshape(-1,24)]).reshape(N,7)
    assert np.array_equal(read('counts'),count)
    raw=(40*count<=2**24)&(v.sum(-1)>0)
    a=fresh[:,:,:12].sum(-1)>0
    b=fresh[:,:,12:].sum(-1)>0
    hit=raw&a&b
    r=rows('simulation')
    enough={}
    for j,name in enumerate(METHODS):
        k=int(hit[:,j].sum())
        low=brentq(lambda t:survival(k,t)-1/1400,0.,1.) if k else 0.
        high=brentq(lambda t:survival(k+1,t)-(1-1/1400),0.,1.) if k<N else 1.
        loss=sum(log1p(exp(-x)) for x in fresh[:,j].flat)/(24*N)
        check.verify(next(r),method=name,repeats=N,ungated=int(raw[:,j].sum()),
                     first_positive=int(a[:,j].sum()),second_positive=int(b[:,j].sum()),
                     success=k,rate=k/N,low=low,high=high,logloss=loss)
        if name=='N':
            null_p=survival(k,.025)
        else:
            enough[name]=bool(low>=.80)
    assert next(r,None) is None
    r=rows('pairs')
    for x,y in ['QW','QD','WF','QZ']:
        diff=hit[:,METHODS.index(x)].astype(int)-hit[:,METHODS.index(y)]
        gain=int((diff==1).sum())
        loss=int((diff==-1).sum())
        n=gain+loss
        numerator=min(2**n,2*sum(comb(n,j) for j in range(min(gain,loss)+1)))
        p=numerator/2**n
        data=next(r)
        check.verify(data,first=x,second=y,gain=gain,loss=loss,delta=(gain-loss)/N,
                     p=p,passed=int(p<=.0025))
        if p:
            close(float(data['p'])/p,1.)
    assert next(r,None) is None
    gates=check.read('s128-gates.json')
    close(gates.pop('null_p'),null_p)
    good=bool(enough['E'] and null_p>=.01)
    assert gates==dict(folded_zero=True,controls=good,adequate={k:v and good for k,v in enough.items()},
                       wham_claim=False,unit_claim=False)


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=1:
        raise ValueError('Enable assertions')
    start=time.process_time()
    with threadpool_limits(1):
        audit(archive())
    eps=max(BAD,check.MAXERR)
    assert eps<=1.e-8,eps
    print('PASS S128 independent',N*7,'tails, max error',eps,'CPU',round(time.process_time()-start,2))
