"""Measure sensitivity of the frozen forecast to shifted log-count targets."""
from dataclasses import replace
from math import sqrt
from pathlib import Path
import random
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import adeon_rate as rate

FACTORS = np.array([0.,.1,.25,.5,1.])


def indices(d,seed,reps):
    groups = [np.flatnonzero(d==k) for k in np.unique(d)]
    rng = random.Random(seed)
    idx = np.empty((reps,len(d)),int)
    for r in range(reps):
        for ix in groups:
            idx[r,ix] = np.roll(ix,rng.randrange(len(ix)))
    return idx


def basis(x,d,test):
    keys,n,count = np.unique(d,return_inverse=True,return_counts=True)
    w = 1./(len(keys)*count[n])
    mu = w@x
    sd = np.sqrt(w@((x-mu)**2))
    inv = np.divide(1,sd,out=np.zeros_like(sd),where=sd>1e-12)
    z = np.column_stack([np.ones(len(d)),(x-mu)*inv])
    ze = np.column_stack([np.ones(len(test)),(test-mu)*inv])
    proj = np.linalg.solve((z.T*w)@z+np.diag([0.]+[rate.RIDGE]*x.shape[1]),z.T*w)
    return z,ze,w,proj


def fold(x,d,labels,y,tr,te):
    """Separate the fixed baseline using the Schur complement for the cue."""
    z,ze,w,p = basis(x[tr],d[tr],x[te])
    v = labels[:,tr]
    mu = v@w
    std = np.sqrt(np.maximum(0.,mu*(1-mu)))
    std[np.min(v,axis=1)==np.max(v,axis=1)] = 0
    inv = np.divide(1.,std,out=np.zeros_like(std),where=std>1e-12)
    v = (v-mu[:,None])*inv[:,None]
    vtest = (labels[:,te]-mu[:,None])*inv[:,None]
    a = v@p.T
    denom = rate.RIDGE+np.sum((v*w)*(v-a@z.T),axis=1)
    assert np.min(denom)>0
    b = y[:,tr]@p.T
    numer = np.sum((v*w)*(y[:,tr]-b@z.T),axis=1)
    coefficient = numer/denom
    residual = y[:,te]-b@ze.T
    alt = residual-(vtest-a@ze.T)*coefficient[:,None]
    return np.mean(residual**2-alt**2,axis=1),coefficient*inv


def prepare(x,d,labels,y):
    return np.column_stack([fold(x,d,labels,y,d!=day,d==day)[0] for day in np.unique(d)])


def verify(rows,x,d,labels,y,offsets):
    small = prepare(x,d,labels[:1],y[:1])[0]
    fake = [replace(r,accel=int(v)) for r,v in zip(rows,labels[0])]
    g = rate.evaluate(fake,verify=True)[0]
    assert abs(small.mean()-g)<1e-10
    p = rate.rotations(fake,g)
    shuffled = labels[0,offsets]
    values = prepare(x,d,shuffled,y[:1]).mean(axis=1)
    assert (1+sum(values>=small.mean()))/1000==p
    print("direct verification",g,small.mean(),p)
    # Check each imposed response size on one held-out fold.
    tr,te = d!=np.unique(d)[0],d==np.unique(d)[0]
    for f in FACTORS:
        outcome = y[0]+np.log1p(f)*labels[0]
        raw = np.column_stack([x,labels[0]])
        base = rate.loss(x,outcome,d,te,True)
        full = rate.loss(raw,outcome,d,te,True)
        test,_ = fold(x,d,labels[:1],outcome[None,:],tr,te)
        assert abs((base-full).mean()-test[0])<1e-10


def wilson(k,n):
    z = 1.96
    phat = k/n
    mid = phat+z*z/(2*n)
    half = z*sqrt(phat*(1-phat)/n+z*z/(4*n*n))
    return ((mid-half)/(1+z*z/n),(mid+half)/(1+z*z/n))


def run(source,cache):
    rows = rate.cases_from(source,cache)
    X,y,d,site = rate.arrays(rows)
    days = np.unique(d)
    if len(days)<3:
        print("insufficient for complete date deletion",len(days))
        return
    sites = np.array([site[d==k][0] for k in days])
    x = X[:,:-1]
    offsets = indices(d,10602026,999)
    v = X[indices(d,10642026,200),-1]
    responses = np.broadcast_to(y,v.shape)
    verify(rows,x,d,v,responses,offsets)
    mixed = sum(len(set(X[d==k,-1]))==2 for k in days)
    coverage = len(rows)>=100 and min(sum(X[:,-1]),sum(1-X[:,-1]))>=20 and len(days)>=10 and mixed>=6
    coverage &= min(sum(sites=="BLE"),sum(sites=="SAV"))>=3
    print("support",coverage,len(days),len(rows))
    passes = []
    for f in FACTORS:
        Y = responses+np.log1p(f)*v
        delta = prepare(x,d,v,Y)
        gain = delta.mean(axis=1)
        all_rows = np.ones(len(d),bool)
        _,coef = fold(x,d,v,Y,all_rows,all_rows)
        gate = (gain>0)&(coef>0)&(np.sum(delta>0,axis=1)*2>len(days))
        for s in sorted(set(sites)):
            gate &= delta[:,sites==s].mean(axis=1)>0
        stable = gate.copy()
        for key in days:
            sel = d!=key
            sub = prepare(x[sel],d[sel],v[:,sel],Y[:,sel])
            stable &= sub.mean(axis=1)>0
        ok = stable.copy()
        for j in np.flatnonzero(stable):
            control = prepare(x,d,v[j,offsets],Y[j:j+1]).mean(axis=1)
            ok[j] = (1+sum(control>=gain[j]))/1000<=.05
        n = int(ok.sum())
        print("sensitivity",f,len(Y),int((gain>0).sum()),int(gate.sum()),int(stable.sum()),
              n,"all",n if coverage else 0,"interval",wilson(n,len(Y)),flush=True)
        if coverage and n>=.8*len(Y):
            passes.append(f)
    print("first at 80 percent",passes[0] if passes else None)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
