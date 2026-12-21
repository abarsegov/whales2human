"""Retrospective prediction of detected activity after a neighbor's foraging transition."""
from collections import Counter
from dataclasses import dataclass,replace
from math import cos,log1p,radians
from pathlib import Path
import random
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from adeon_tracks import EXPECTED,instrument

RIDGE = .01


@dataclass(frozen=True)
class Case:
    date: str
    site: str
    time: float
    a: int
    b: int
    accel: int
    sep: float
    features: tuple
    n: int
    cone: int


def direction(block):
    mean = block[-5:,1:4].mean(axis=0)
    return mean/np.linalg.norm(mean)


def number(ts,lo,hi):
    left,right = ts.searchsorted([lo,hi],side="right")
    n = int(right-left)
    assert n==sum(lo<s<=hi for s in ts)
    return n


def select(ad,sp,points,duration):
    ids = sorted(set(points[:,-1].astype(int)) - {-1})
    tracks = [points[points[:,-1]==i,:4] for i in ids]
    assert ids==list(range(len(tracks)))
    cues = sorted((t,i,kind) for i,tr in enumerate(tracks)
                  for t,kind in ad.extract_forage_cues(tr[:,0],duration))
    seen = {}
    for t,a,kind in cues:
        if not 32<=t<=duration-15:
            continue
        tr = tracks[a]
        before = tr[(tr[:,0]>=t-20)&(tr[:,0]<=t)]
        if len(before)<2:
            continue
        ua = direction(before)
        for b,track in enumerate(tracks):
            if a==b or t-seen.get(b,-1e9)<30:
                continue
            ts = track[:,0]
            hist = track[(ts>=t-30)&(ts<=t)]
            if len(hist)<10 or hist[-1,0]-hist[0,0]<19.5 or t-hist[-1,0]>2.5:
                continue
            ub = direction(hist)
            sep = ad.ang_dist_deg(ua,ub)
            if sep<15:
                continue
            seen[b] = t
            counts = tuple(log1p(number(ts,t-j,t-j+10)) for j in (30,20,10))
            x = counts+(t-hist[-1,0],float(np.median(np.diff(hist[:,0]))),sep,t/duration,int(sp.site=="SAV"))
            n = number(ts,t+3,t+13)
            future = points[(points[:,0]>t+3)&(points[:,0]<=t+13)]
            cone = int(np.sum(future[:,1:4]@ub>=cos(radians(6.5))))
            assert cone==sum(ad.ang_dist_deg(v,ub)<=6.5 for v in future[:,1:4])
            assert kind in ("A_ACCEL","A_PAUSE")
            yield Case(sp.date_utc,sp.site,t,a,b,int(kind=="A_ACCEL"),sep,x,n,cone)


def cases_from(source,cache):
    ad,hashes = instrument(source)
    cases = []
    with np.load(cache,allow_pickle=False) as pack:
        for sp in ad.HOLDOUT_MANIFEST:
            rows = pack[sp.filename]
            duration,digest = pack[sp.filename+"_meta"]
            assert digest==hashes[sp.filename] and len(rows)==EXPECTED[sp.filename][1]
            assert np.isfinite(rows).all() and np.all(np.diff(rows[:,0])>=0)
            cases.extend(select(ad,sp,rows,float(duration)))
    return sorted(cases,key=lambda v:(v.date,v.time,v.a,v.b))


def fit(X,y,dates,test,verify=False):
    keys,n,count = np.unique(dates,return_inverse=True,return_counts=True)
    w = 1./(len(keys)*count[n])
    assert abs(w.sum()-1)<1e-10
    centre = w@X
    sd = np.sqrt(w@((X-centre)**2))
    active = sd>1.e-12
    inv = np.divide(1,sd,out=np.zeros_like(sd),where=active)
    z = (X-centre)*inv
    mean = w@y
    W = z.T*w
    b = np.linalg.solve(W@z+np.eye(X.shape[1])*RIDGE,W@(y-mean))
    pred = mean+((test-centre)*inv)@b
    if verify:
        # Solve a second system including an explicit, unpenalized intercept.
        x = np.column_stack([np.ones(len(z)),z])
        penalty = np.diag([0.]+[np.sqrt(RIDGE)]*len(b))
        a = np.vstack((x*np.sqrt(w[:,None]),penalty))
        v = np.r_[y*np.sqrt(w),np.zeros(len(b)+1)]
        coef = np.linalg.lstsq(a,v,rcond=None)[0]
        independent = np.column_stack([np.ones(len(test)),(test-centre)*inv])@coef
        assert np.allclose(pred,independent,rtol=0,atol=1e-9)
    return pred,b*inv


def arrays(rows,cone=False):
    return (np.array([r.features+(r.accel,) for r in rows],dtype=float),
            np.array([log1p(r.cone if cone else r.n) for r in rows]),
            np.array([r.date for r in rows]),np.array([r.site for r in rows]))


def loss(X,y,d,te,verify=False):
    yhat,_ = fit(X[~te],y[~te],d[~te],X[te],verify)
    return (y[te]-yhat)**2


def evaluate(rows,label=None,cone=False,verify=False):
    X,y,d,site = arrays(rows,cone)
    dates = np.unique(d)
    if len(dates)<2:
        if label:
            print("insufficient",label,len(rows),len(dates))
        return None
    _,coefs = fit(X,y,d,X,verify)
    out,by_site,parts = {},{},{}
    for date in dates:
        mask = d==date
        e0 = loss(X[:,:-1],y,d,mask,verify)
        e1 = loss(X,y,d,mask,verify)
        m0 = float(e0.mean())
        m1 = float(e1.mean())
        g = site[mask][0]
        if label=="primary":
            for z in (0,1):
                m = X[mask,-1]==z
                if m.any():
                    vals = y[mask][m]
                    row = (int(m.sum()),int(sum(vals==0)),float(np.expm1(vals).mean()),
                           float(e0[m].mean()),float(e1[m].mean()))
                    for key in [(str(g),z),("pooled",z)]:
                        parts.setdefault(key,[]).append(row)
        out[date] = (m0,m1,m0-m1)
        by_site.setdefault(str(g),[]).append(m0-m1)
        if label=="primary":
            print("date",date,g,int(sum(mask)),int(X[mask,-1].sum()),int(sum(y[mask]==0)),*out[date])
    base,full,gain = map(float,np.mean(list(out.values()),axis=0))
    site_gains = {k:float(np.mean(v)) for k,v in by_site.items()}
    npos = sum(g>0 for _,_,g in out.values())
    for key,values in sorted(parts.items()):
        chunks = np.asarray(values)
        n,zero = map(int,chunks[:,:2].sum(axis=0))
        count,m0,m1 = chunks[:,2:].mean(axis=0)
        print("by_cue",*key,len(chunks),n,zero,count,m0,m1,m0-m1)
    if label:
        print("metrics",label,len(rows),len(out),base,full,gain,float(coefs[-1]),npos,site_gains,flush=True)
    return gain,float(coefs[-1]),site_gains,npos,base


def controls(rows):
    X,y,d,site = arrays(rows)
    for g in sorted(set(site)):
        te = site==g
        if not any(~te):
            print("site_transfer",g,"insufficient")
            continue
        diff = loss(X[:,:-1],y,d,te,True)-loss(X,y,d,te,True)
        transfer = np.mean([diff[d[te]==day].mean() for day in np.unique(d[te])])
        print("site_transfer",g,int(sum(te)),float(transfer))
    evaluate(rows,"cone",cone=True,verify=True)
    evaluate([r for r in rows if r.sep>=25],"wide",verify=True)
    evaluate([r for r in rows if r.date!="2019-05-01"],"omit_may1",verify=True)
    dropped = {}
    for day in sorted(set(d)):
        result = evaluate([v for v in rows if v.date!=day])
        if result is not None:
            dropped[day] = result[0]
    if dropped:
        print("dropping",len(dropped),min((v,k) for k,v in dropped.items()),
              max((v,k) for k,v in dropped.items()),sum(v>0 for v in dropped.values()))
    return len(dropped)==len(set(d)) and min(dropped.values())>0


def rotations(rows,observed):
    X,y,d,site = arrays(rows)
    masks = [d==k for k in np.unique(d)]
    means = [loss(X[:,:-1],y,d,m).mean() for m in masks]
    rng = random.Random(10602026)
    draws = []
    for i in range(999):
        Z = X.copy()
        for m in masks:
            labels = X[m,-1]
            Z[m,-1] = np.roll(labels,rng.randrange(len(labels)))
        g = np.mean([a-loss(Z,y,d,m).mean() for a,m in zip(means,masks)])
        draws.append(float(g))
    p = (1+sum(g>=observed for g in draws))/1000
    print("rotations",len(draws),np.percentile(draws,[2.5,50,97.5]),p,flush=True)
    return p


def test():
    rows = [Case(str(i),"BLE" if i%2 else "SAV",k,1,2,k%2,30,(k%3,i%2,1),1+7*(k%2),0)
            for i in range(14) for k in range(12)]
    gain,beta,*_ = evaluate(rows,verify=True)
    zero = evaluate([replace(r,n=0) for r in rows],verify=True)
    assert gain>0 and beta>0 and zero[0]==zero[1]==0
    print("planted",gain,beta,zero[0],flush=True)


def run(source,cache):
    test()
    rows = cases_from(source,cache)
    counts = Counter(r.accel for r in rows)
    dates = sorted({r.date for r in rows})
    both = [k for k in dates if len({r.accel for r in rows if r.date==k})==2]
    sites = Counter(s for k,s in {(r.date,r.site) for r in rows})
    support = (len(rows)>=100 and min(counts[1],counts[0])>=20 and len(dates)>=10 and
               len(both)>=6 and min(sites["BLE"],sites["SAV"])>=3)
    print("coverage",len(rows),dict(counts),len(dates),len(both),dict(sites),support)
    for a in (0,1):
        v = [r.n for r in rows if r.accel==a]
        print("outcome",a,len(v),v.count(0),np.mean(v) if v else None)
    primary = evaluate(rows,"primary",verify=True)
    if primary is None:
        print("verdict","insufficient")
        return
    gain,beta,site,pos,base = primary
    stable = controls(rows)
    p = rotations(rows,gain)
    passed = beta>0 and gain>0 and min(site.values())>0 and 2*pos>len(dates) and stable and p<=.05
    print("verdict",("pass" if passed else "fail") if support else "insufficient")


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
