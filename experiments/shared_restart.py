"""One schedule-mixture simulation, specified in shared-restart-plan.md."""
from hashlib import sha256
from math import exp, log
from pathlib import Path
import random
import runpy
import sys
from types import SimpleNamespace

import numpy as np
from scipy.optimize import minimize,root

EARLY,LATE = .791865,1.259970
PROFILE = np.array([.991965,1.083315,1.545984,1.736509])
GRID = [0.,.10,.25,.50,1.]
BANDS = [250,2000,4000,8000]
HALVES = list(range(500,8001,500))


def inputs(p929,p465):
    pins = {
        p929/"catch_up.py":"033ea4791ce1ed2bfedecbc108af9efe35aedd06d3c68dfc9449fad567188667",
        p929/"catch_up_rivals.py":"02692bc60130e29f8f9e609c01008146720729010a32a2a76f8da87340729e6e",
        p465/"own_cycle.py":"d73c77da9378a46945499b3e4249a9c9f0ff28e1b477ae43cbd198c5f4b0cf47"
    }
    for f,h in pins.items():
        if sha256(f.read_bytes()).hexdigest()!=h:
            raise ValueError(f.name)
    rw = runpy.run_path(str(p929/"catch_up_rivals.py"))
    oc = SimpleNamespace(**runpy.run_path(str(p465/"own_cycle.py")))
    cu = rw["cu"]
    assert cu.NBIN==16 and oc.LAM==1
    assert list(cu.edges(oc))==[n*oc.U//1000 for n in BANDS]
    return oc,cu,rw


def calendar(seed,tags=4,bouts=60):
    rng = random.Random(seed)
    def gap():
        return 1000+round(rng.expovariate(1/3000))
    schedule = []
    for k in range(tags):
        t = 10000
        for b in range(bouts):
            for j in range(8):
                g = gap()
                schedule.append((k,j,t,g))
                t += 750+g
            t += 40000
    # Pre-generate independent alternatives after the whole wearer history.
    return [(k,j,t,g,gap(),rng.random(),rng.random(),rng.randint(2000,4000))
            for k,j,t,g in schedule]


def world(oc,table,p):
    dates,rows = {},[]
    ms = oc.U//1000
    for k,j,t,g,independent,act,share,lag in table:
        tag = f"syn{k}"
        dates[tag] = f"2020-01-{k+1:02d}"
        rows.append(oc.make_row(len(rows)+1,tag,4,["0.25"]*3,t*ms,1,dates[tag]))
        if j==7 or act>=.8:
            continue
        delay = (g if share<p else independent)-lag
        if delay>0:
            start = t+750+delay-400
            rows.append(oc.make_row(len(rows)+1,tag,3,["0.2"]*2,start*ms,0,dates[tag]))
    assert [r["start"] for r in rows if r["focal"]==1]==[r[2]*ms for r in table]
    return rows,dates


def cov(E,t,other,own):
    def rank(times,at):
        return np.searchsorted(times,at,side="right")
    end = rank(other,t)
    last = np.r_[-10**10,other][end]
    tau = np.where(last>E,t-last,9000)
    old = rank(other,t-2000)
    zb = rank(other,np.minimum(t,E))>old
    a = old-rank(other,t-60000)
    w = rank(own,t)-rank(own,t-60000)
    started = rank(other,t+400)
    running = started>end
    recent = started>rank(other,t-600)
    return tau,np.column_stack([zb,np.log1p(a),np.log1p(w),running,recent])


def ledger(oc,cu,rows,dates,check=False):
    ivs,_,ctx = oc.build(rows,dates,set(),censor_flags=True)
    own = {tag:sorted(r["end"] for r in g["group"] if r["focal"]==1)
           for tag,g in ctx.items()}
    tags = cu.tags_from(oc,ctx,own)
    unit = oc.U//1000
    def ms(v):
        assert all(t%unit==0 for t in v)
        return np.array([t//unit for t in v],dtype=np.int64)
    length,event,taus,values = [],[],[],[]
    for tag,T in sorted(tags.items()):
        group = [v for v in ivs if v["tag"]==tag]
        assert all(e-s==400*unit for s,e in zip(T.starts,T.ends))
        ends = ms([r["E"] for r in group])
        L = ms([r["L"] for r in group])
        cases = np.where([r["event"] for r in group])[0]
        ii,jj = np.where(L[cases,None]<=L[None,:])
        index = cases[ii]
        at = ends[jj]+L[index]
        size = np.bincount(ii)
        assert len(size)==len(cases)
        length.extend(size)
        event.extend((np.where(index==jj)[0]+sum(len(x) for x in taus)).tolist())
        tau,Z = cov(ends[jj],at,ms(T.ends),ms(own[tag]))
        taus.append(tau)
        values.append(Z)
    tau,x = np.concatenate(taus),np.vstack(values)
    size,pos = np.array(length),np.array(event)
    assert size.sum()==len(tau) and len(pos)==len(size)
    assert np.all(np.repeat(np.arange(len(size)),size)[pos]==np.arange(len(size)))
    if check:
        # On small data compare every risk row before fitting.
        rs = oc.risk_sets(ivs)
        for profile,edges in [(False,BANDS),(True,HALVES)]:
            D = cu.design(ivs,rs,tags,profile=profile)
            assert [len(a) for _,a,j in D]==list(size)
            assert [j for _,a,j in D]==list(pos-np.cumsum(size)+size)
            raw = np.array([r for _,a,j in D for r in a])
            band = np.searchsorted(edges,tau)
            hot = (band[:,None]==np.arange(len(edges)))
            np.testing.assert_allclose(raw,np.column_stack([hot,x]),atol=1e-12,rtol=0)
            C = cu.comp(oc,D,tuple(range(len(edges)+5)))
            b = oc.fit_w(C)
            result = fit((tau,x,size,pos),edges,check=C)
            np.testing.assert_allclose(result["beta"],b,atol=5e-6,rtol=0)
            O,E = cu.expected(C,b,tuple(range(len(edges))))
            np.testing.assert_allclose(result["O"],O)
            np.testing.assert_allclose(result["E"],E,atol=.0001)
    return tau,x,size,pos


def fit(data,edges,check=None):
    tau,x,size,pos = data
    count = len(edges)
    z = np.searchsorted(edges,tau)
    idx = np.repeat(np.arange(len(size)),size)
    cuts = np.cumsum(size)-size
    hit = np.bincount(z[pos],minlength=count+1)[:count]
    observed = np.r_[hit,x[pos].sum(axis=0)]
    def sums(v):
        return np.bincount(z,weights=v,minlength=count+1)[:count]
    def prediction(b):
        eta = x@b[count:]+np.r_[b[:count],0.][z]
        weights = np.exp(eta)
        den = np.add.reduceat(weights,cuts)
        return den,weights/den[idx]
    def loss(b):
        den,prob = prediction(b)
        # Total negative partial log likelihood plus unit ridge.
        nll = np.log(den).sum()-observed@b+.5*(b@b)
        score = np.r_[sums(prob),x.T@prob]-observed+b
        return nll,score
    if check is not None:
        # Independent sum over the upstream compressed rows from cu.comp.
        for q in (np.zeros(len(observed)),np.linspace(-.6,.4,len(observed))):
            ref = .5*(q@q)
            grad = q.copy()
            for _,rows,multiplicity,event in check:
                weights = [n*exp(sum(t*v for t,v in zip(q,xr)))
                           for xr,n in zip(rows,multiplicity)]
                den = sum(weights)
                ref += log(den)-sum(t*v for t,v in zip(q,event))
                for j,col in enumerate(zip(*rows)):
                    grad[j] += sum(a*w for a,w in zip(col,weights))/den-event[j]
            val,g = loss(q)
            np.testing.assert_allclose(val,ref,atol=1e-9,rtol=0)
            np.testing.assert_allclose(g,grad,atol=1e-9,rtol=0)
    b = minimize(loss,np.zeros(len(observed)),jac=True,method="BFGS",
                 options={"gtol":1e-6}).x
    if max(abs(loss(b)[1]))>1e-5:
        b = root(lambda p:loss(p)[1],b).x
    assert max(abs(loss(b)[1]))<1e-5
    _,q = prediction(np.r_[np.zeros(count),b[count:]])
    expected = sums(q)
    gap = expected[1]-hit[1]
    C = (hit[2]-expected[2])/gap if gap>0 else np.nan
    return dict(beta=b,hr=np.exp(b[:count]),O=hit,E=expected,C=C,n=len(pos))


def tests(oc,cu,rw):
    for value in [0,1,249,250,251,499,500,501,1999,2000,2001,4000,4001,8000,8001]:
        for profile,edges,band in [(False,BANDS,cu.band_of),(True,HALVES,cu.bin_of)]:
            v = band(oc,value*oc.U//1000)
            assert np.searchsorted(edges,value)==(len(edges) if v is None else v)
    small = calendar(1002,tags=2,bouts=6)
    ledger(oc,cu,*world(oc,small,.5),check=True)
    data = ledger(oc,cu,*rw["world"](oc,"foresight",1))
    ref = fit(data,BANDS)
    assert ref["n"]==1680
    np.testing.assert_array_equal(np.round(ref["hr"],3),[.337,.017,4.208,1.])
    assert round(ref["C"],3)==1.234
    print("upstream seed 1",ref["n"],ref["hr"].round(5),round(ref["C"],6),
          "risk sets, covariates and solvers checked",flush=True)


def calibration(oc,cu):
    runs = [calendar(seed) for seed in range(2001,2009)]
    curve = []
    for p in GRID:
        fits = [fit(ledger(oc,cu,*world(oc,table,p)),BANDS) for table in runs]
        hr = np.exp(np.mean([np.log(r["hr"]) for r in fits],axis=0))
        curve.append(log(hr[1]))
        print("calibration",p,"geometric mean HR",hr.round(7),flush=True)
    target = log(EARLY)
    assert curve[0]>=target>=curve[-1]
    for j,(a,b) in enumerate(zip(curve,curve[1:])):
        if a>=target>=b:
            return GRID[j]+(GRID[j+1]-GRID[j])*(a-target)/(a-b)
    raise ValueError("no bracket")


def summary(name,v):
    x = np.asarray(v)
    g = np.exp(np.mean(np.log(x),axis=0))
    print(name,"geometric",g.round(6),"min",x.min(axis=0).round(6),"max",x.max(axis=0).round(6))
    return g


def run(*paths):
    oc,cu,rw = inputs(*paths)
    tests(oc,cu,rw)
    p = calibration(oc,cu)
    print("locked shared probability",p,flush=True)
    hrs,profiles,ratios,shares = [],[],[],[]
    for seed in range(3001,3017):
        data = ledger(oc,cu,*world(oc,calendar(seed),p))
        a = fit(data,BANDS)
        h = fit(data,HALVES)["hr"][4:8]
        hrs.append(a["hr"])
        profiles.append(h)
        ratios.append(a["C"])
        shares.append(a["O"]/a["n"])
        print("validation",seed,"n",a["n"],"HR",a["hr"].round(5),
              "C",round(a["C"],5),"profile",h.round(5),flush=True)
    g = summary("bands",hrs)
    gh = summary("2-4 profile",profiles)
    def close(h,r):
        return np.abs(np.log(h/r))<=log(1.1)
    targets = np.array([EARLY,LATE])
    c = np.asarray(ratios)
    support = c>=.5
    print("C undefined",sum(~np.isfinite(c)),"C median",np.nanmedian(c),"C>=.5",sum(support))
    print("event fractions",np.mean(shares,axis=0).round(6),"#929",(np.array([38,121,287,64])/1193).round(6))
    joint = (close(np.asarray(hrs)[:,1:3],targets)).all(axis=1)&support
    print("joint runs",sum(joint),"of",len(c))
    print("coarse match",bool(close(g[1:3],targets).all() and sum(support)>=12),
          "profile match",bool(close(gh,PROFILE).all()))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
