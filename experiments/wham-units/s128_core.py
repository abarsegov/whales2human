"""S128. Physical-coordinate substitutions and matched tests, no new embeddings."""
from pathlib import Path
import csv,sys
import numpy as np
from scipy.special import roots_legendre
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT
from s119_core import f
from s127_lock import physical,classes,basis,forward,halves,LIMIT
from s127_score import differences,integer,swaps

ARCH='JABQDWFZE'
SIM='QDWFZEN'
REPS=1024
BATCH=16
DEN=1<<24
WIDTH=np.array([0.,.2,.4,.6,.8,1.])


def uniform_basis():
    r,w=roots_legendre(128)
    x=WIDTH[:-1,None]+.1*(r+1.)
    val=f(x)
    avg=val@(w/2)
    square=(val**2)@(w/2)
    assert abs(avg.mean()-1)<1e-12 and abs(np.mean((val*x)@(w/2))-.5)<1e-12
    return np.full(10,.1),np.column_stack([np.repeat([-1.,1.],5),np.ones(10),
                         np.r_[-avg,avg],np.tile(square,2)])


def code(x,limit):
    return np.searchsorted(limit[1:],abs(x),side='left')+5*(x>0)


def identity_estimate(freq,prior,mom):
    # freq has ten signed physical bins along the last axis.
    matrix=(np.eye(10)*freq[...,None]+.5)/(freq[...,None]+5)
    return posterior(matrix,prior,mom)


def posterior(matrix,prior,mom):
    joint=np.swapaxes(matrix,-2,-1)*prior
    norm=joint.sum(-1,keepdims=True)
    assert (norm>0).all() and np.max(abs(matrix.sum(-1)-1))<1.e-12
    return (joint@mom)/norm


def substitutions(t,prior,mom):
    assert t.shape==(10,12)
    m=t.reshape(10,4,3)
    sub_sign=(np.eye(2)[np.arange(10)//5,:,None]*m.sum(2)[:,None,:]).reshape(10,8)
    sub_range=(np.eye(5)[np.arange(10)%5,:,None]*m.sum(1)[:,None,:]).reshape(10,15)
    return tuple(posterior(a,prior,mom) for a in (t,sub_sign,sub_range))


def bysign(x,q):
    s=np.sign(x)
    return np.stack([s,np.ones_like(s),s,np.full_like(s,q)],axis=-1)


def exact(x):
    g=f(x)
    return np.stack([np.sign(x),np.ones_like(x),g,g**2],axis=-1)


def archive():
    x=physical()
    c=classes(x)
    w=code(x,WIDTH)
    p,g=basis()
    u,r=uniform_basis()
    j=np.load(ROOT/'s127-codes.npy',allow_pickle=False)[0].astype(int)
    t=np.full((2,10,12),np.nan)
    with (ROOT/'s127-emissions.csv').open() as fp:
        for row in csv.DictReader(fp):
            if row['method']=='J':
                t[int(row['split']),int(row['physical']),int(row['code'])]=float(row['emission'])
    assert np.isfinite(t).all()
    bank=np.empty((9,*x.shape,4))
    bank[3]=g[c]
    bank[5]=r[w]
    bank[7]=bysign(x,p@g[:,3])
    bank[8]=exact(x)
    for i in range(2):
        tr,te=halves(i)
        keep,sign,bins=substitutions(t[i],p,g)
        bank[0,te]=keep[j[te]]
        bank[1,te]=sign[(c[te]//5)*4+j[te]//3]
        bank[2,te]=bins[(c[te]%5)*3+j[te]%3]
        for k,b,prior,mom in [(4,c,p,g),(6,w,u,r)]:
            freq=np.bincount(b[tr,3].ravel(),minlength=10)
            assert freq.sum()==720
            bank[k,te]=identity_estimate(freq,prior,mom)[b[te]]
    assert np.max(abs(bank[0]-np.load(ROOT/'s127-moments.npy',allow_pickle=False)[0]))<1.e-12
    scores=forward(bank)
    assert np.max(abs(scores[0]-np.load(ROOT/'s127-paths.npy',allow_pickle=False)[0]))<1.e-10
    result=differences(scores)[:,0]
    with (ROOT/'s127-draws.csv').open() as fp:
        for row in csv.DictReader(fp):
            if row['method'] in 'JQE':
                z=result[ARCH.index(row['method']),int(row['draw'])]
                assert abs(float(row['gs'])-z)<1.e-10 and int(row['gs_integer'])==integer(z)
    return result


def fresh(i):
    def stream(k,size):
        return np.stack([np.random.default_rng([261231128,j,k]).random(size) for j in range(i,i+BATCH)])
    shape=(24,2,30)
    mag=stream(0,shape)
    v=f(mag)
    sm=.5+.4*v[...,:-1]*v[...,1:]
    assert sm.min()>.5 and sm.max()<1.
    x=[]
    for k in [1,2,3]:
        a=stream(k,shape)
        bits=np.where(a<.5,-1,1)
        bits[...,1:]=np.where(a[...,1:]<(.9 if k==1 else sm),-1,1)
        x.append(np.cumprod(bits,axis=-1)*mag)
    x=np.stack(x,axis=1)
    cal=np.stack([2*stream(k,720)-1 for k in [4,5]],axis=1)
    assert np.all(abs(x)==mag[:,None]) and abs(x).min()>0 and abs(cal).min()>0
    return x,cal


def partial_score(m):
    y=forward(m)
    return (y[...,0]-y[...,1]).sum(-1)


def contrasts(v,a=0,b=1):
    return v[:,a]-v[:,b]


def generate():
    out=np.empty((REPS,len(SIM),24))
    p,g=basis()
    settings=[(LIMIT,p,g),(WIDTH,*uniform_basis())]
    for i in range(0,REPS,BATCH):
        x,cal=fresh(i)
        batch=out[i:i+BATCH]
        for offset,(limits,prior,mom) in enumerate(settings):
            cls=code(x,limits)
            ideal=partial_score(mom[cls])
            batch[:,offset*2]=contrasts(ideal)
            if offset==0:
                batch[:,6]=contrasts(ideal,1,2)
                folded=.5*(mom[:5]+mom[5:])
                assert not np.any(partial_score(folded[cls%5]))
            train=code(cal,limits)
            freq=np.stack([(train==b).sum(-1) for b in range(10)],axis=-1)
            table=identity_estimate(freq,prior,mom)
            vals=table[np.arange(BATCH)[:,None,None,None,None],
                       (np.arange(24)//12)[None,None,:,None,None],cls[:,:2]]
            batch[:,offset*2+1]=contrasts(partial_score(vals))
        batch[:,4]=contrasts(partial_score(bysign(x[:,:2],p@g[:,3])))
        batch[:,5]=contrasts(partial_score(exact(x[:,:2])))
    assert np.isfinite(out).all()
    return out


def evaluate(values):
    v=integer(values)
    counts=np.array([swaps(row) for row in v.reshape(-1,24)]).reshape(v.shape[:-1])
    hit=(counts*40<=DEN)&(v.sum(-1)>0)
    a=values[...,:12].sum(-1)>0
    b=values[...,12:].sum(-1)>0
    return counts,hit,a,b,hit&a&b
