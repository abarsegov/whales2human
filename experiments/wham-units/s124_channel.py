"""S124 fixed corruption channels and likelihoods on matched path quadruples."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s119_core import f
from s120_core import weight,count

SEED=261231124
R=1024
N=48
K=30
BATCH=16
DEN=1<<N
CUTS=np.array([125,250,1000])
ARMS='EMFBAU'
TESTS=['GS','GI','joint','SS']
LABELS=['missing_pair','wrong_pair','missing_positive','wrong_positive','missing_outer_high','wrong_outer_high']


def strata(y):
    return np.searchsorted(CUTS,abs(y),side='left')


def statistic(v,y):
    a=v==0
    b=v==-1
    def adj(x):
        return (x[:,:,:-1]&x[:,:,1:]).sum((1,2))
    def at(x,mask):
        return (x&mask).sum((1,2))
    return np.column_stack([adj(a),adj(b),at(a,y>0),at(b,y>0),at(a,abs(y)>3000),at(b,abs(y)>3000)])


def permutations(v,y,reps=8191):
    assert y.shape==v.shape and v.ndim==2 and set(np.unique(v))<=set([-1,0,1])
    g=np.random.default_rng([SEED,2000])
    bins=[np.flatnonzero(strata(y)==j) for j in range(4)]
    src=v.ravel().astype(np.int8)
    dest=np.empty((reps+1,src.size),np.int8)
    dest[0]=src
    for row in dest[1:]:
        for places in bins:
            row[places]=src[g.permutation(places)]
    return statistic(dest.reshape(reps+1,*v.shape),y)


def detect(table):
    rows=[]
    for j,name in enumerate(LABELS):
        z=table[:,j]
        upper=int((z>=z[0]).sum())
        lower=int((z<=z[0]).sum())
        p=upper/len(z) if j<2 else min(1.,2*min(lower,upper)/len(z))
        rows.append(dict(stat=name,observed=int(z[0]),mean=z[1:].mean(),upper=upper,lower=lower,
                         p=p,reject=int(p<=.01/6)))
    return rows


def rates(y,answers,records):
    cal=np.zeros((2,4,2))
    rows=[]
    for i,name in enumerate(['all','U']):
        for b,limit in enumerate([125,250,1000,5000]):
            v=answers[name][strata(y)==b]
            ok,err,miss=(int((v==j).sum()) for j in [1,-1,0])
            row,=[r for r in records if r['arm']==name and r['scope']=='bin' and int(r['hi_us'])==limit]
            assert [len(v),ok,err,miss]==[int(row[k]) for k in ('total','correct','wrong','unanswered')]
            e=miss/len(v)
            h=min(.5,err/(ok+err))
            cal[i,b]=e,h
            rows.append(dict(source=name,hi_us=limit,total=len(v),correct=ok,wrong=err,missing=miss,
                             erase=e,flip=h))
    return cal,rows


def forward(r,edges):
    # r has time last. Constants common to the two laws cancel on each path.
    assert r.shape[-1]==edges.shape[-1]+1
    z=np.zeros(r.shape[:-1])
    result=np.zeros_like(z)
    for j in range(r.shape[-1]):
        x=r[...,j]
        d=z*x
        result+=np.log1p(d)
        if j<edges.shape[-1]:
            z=edges[...,j]*(x+z)/(1+d)
    return result


def marginal(r,edges):
    return np.log1p(edges*r[...,:-1]*r[...,1:]).sum(-1)


def fixed_scores(r,edges):
    # Measurement axis E, M, F, B, U. Path axis G, S, I, S-prime.
    g=forward(r,np.full_like(edges,-.8))
    s=forward(r,edges)
    g=np.insert(g,4,marginal(r[3],np.full_like(edges,-.8)),axis=0)
    s=np.insert(s,4,marginal(r[3],edges),axis=0)
    delta=g-s
    return np.stack([delta[:,0]-delta[:,1],g[:,0]-g[:,2],delta[:,1]-delta[:,3]],axis=1)


def sample(i,cal):
    draws=np.stack([[np.random.default_rng([SEED,j,k]).random((N,K)) for j in range(i,i+BATCH)]
                    for k in range(13)]).reshape(13,-1,K)
    m=draws[0]
    assert 0<m.min() and m.max()<1
    t=f(m)
    edge=-.8*t[:,:-1]*t[:,1:]
    assert edge.min()>-1 and edge.max()<0
    q=np.full((4,*m.shape),.5)
    q[0,:,1:]=.9
    q[1,:,1:]=q[3,:,1:]=.5-.5*edge
    a=np.cumprod(np.where(draws[1:5]<q,-1.,1.),axis=-1)
    e,h=cal[:,strata(m*5000),:].transpose(3,0,1,2)
    keep=draws[5:9]>=e[0]
    flipped=a*np.where(draws[9:13]<h[0],-1.,1.)*(1.-2*h[0])
    acoustic=a*(draws[5:9]>=e[1])*np.where(draws[9:13]<h[1],-1.,1.)*(1.-2*h[1])
    r=np.stack([a,a*keep,flipped,flipped*keep,acoustic])
    blind=a*np.where(draws[9:13]<.5,-1.,1.)*(1-2*.5)
    assert not np.any(fixed_scores(np.broadcast_to(blind,r.shape),edge))
    return fixed_scores(r,edge).reshape(6,3,BATCH,N).transpose(2,0,1,3)


def experiments(cal):
    dif=np.concatenate([sample(i,cal) for i in range(0,R,BATCH)])
    assert np.isfinite(dif).all() and dif.shape==(R,6,3,N)
    q=weight(dif)
    assert np.abs(q).max()<=16
    tails=np.array([count(v) for v in q.reshape(-1,N)]).reshape(R,6,3)
    assert tails.min()>=0 and tails.max()<=DEN
    return dif,tails
