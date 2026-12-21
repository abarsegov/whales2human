"""Can the last individual click beat coda onsets? See scheduled-click-plan.md."""
from bisect import bisect_left
from collections import Counter
from math import log1p
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.special import expit
from scipy.optimize import minimize

prior = runpy.run_path(str(Path(__file__).with_name("forward_forecast.py")))


def band(sequence,E,t,U):
    i = bisect_left(sequence,t)-1
    if i<0 or sequence[i]<=E:
        return 0
    tau = t-sequence[i]
    assert 0<tau<=8*U
    return 1+sum(tau>x for x in (U//4,2*U,4*U))


def counts(seq,E,t,U):
    h = min(E,t)
    return bisect_left(seq,h)-bisect_left(seq,h-60*U)


def check():
    assert [band([8,9],8,t,4) for t in (9,10,11,17,18,25,26)]==[0,1,2,2,3,3,4]
    for t in [7,10,20,28]:
        for f in [band,counts]:
            assert f([1,8,9],8,t,4)==f(sorted([1,8,9,t,t+2,t+3]),8,t,4)


def table(oc,ivs,tags,ctx,guard):
    history = prior["history"](ctx,ivs,oc.U)
    clocks = {}
    for name,g in ctx.items():
        rows = [v for v in g["group"] if v["focal"]==0]
        clocks[name] = (sorted(v["start"] for v in rows),
                        sorted(t for v in rows for t in v["clicks"]))
    output,meta = [],[]
    U = oc.U
    audit = Counter()
    for i,v in enumerate(ivs):
        E,L = v["E"],v["L"]
        gap,duration = history[i]
        own = oc.count_in(tags[v["tag"]].own,E-60*U,E)
        starts,pulses = clocks[v["tag"]]
        event = v["event"]
        if event and L<=U//4:
            audit["before"] += 1
        if event and L>33*U//4:
            audit["after"] += 1
        n_event = n_unknown = 0
        for k in range(16):
            issue = (2*k+1)*U//4
            if issue>=L:
                break
            t = E+issue-guard
            a = band(starts,E,t,U)
            b = band(pulses,E,t,U)
            assert (not a) or (b and b<=a)
            y = int(event and L<=issue+U//2)
            unknown = int(not event and L<=issue+U//2)
            n_event += y
            n_unknown += unknown
            base = [log1p(gap or 0.),int(gap is None),log1p(duration),log1p(own),
                    log1p(counts(starts,E,t,U))]
            X = [int(j==k) for j in range(1,16)]+base
            X += [int(code==j) for code in (a,b) for j in range(1,5)]
            output.append(X)
            meta.append((i,v["date"],v["cohort"],y,unknown,a!=b))
        assert n_unknown<=1
        assert n_event==int(event and U//4<L<=33*U//4)
        audit["within"] += n_event
    assert sum(audit.values())==1193
    print("starts",dict(audit))
    return np.asarray(output),list(map(np.asarray,zip(*meta)))


def fit(X,y,T):
    mu,sd = X.mean(axis=0),X.std(axis=0)
    ok = sd>1e-9
    def design(x):
        return np.column_stack((np.ones(len(x)),(x[:,ok]-mu[ok])/sd[ok]))
    A,B = design(X),design(T)
    lam = np.ones(A.shape[1])
    lam[0] = 0.
    def loss(b):
        eta = A@b
        f = np.logaddexp(0,eta).sum()-eta@y+.5*((b*b)@lam)
        return f,A.T@(expit(eta)-y)+lam*b
    beta = np.zeros(len(lam))
    for _ in range(60):
        f,g = loss(beta)
        if abs(g).max()<1e-7:
            break
        p = expit(A@beta)
        H = A.T@((p*(1-p))[:,None]*A)+np.diag(lam)
        step = np.linalg.solve(H,g)
        scale = 1.
        while loss(beta-scale*step)[0]>f+1e-9:
            scale /= 2
            assert scale>1e-8
        beta -= scale*step
    assert abs(loss(beta)[1]).max()<1e-6
    pred = expit(B@beta)
    alternate = minimize(loss,np.zeros_like(beta),jac=True,method="BFGS",options={"gtol":1e-7})
    assert abs(alternate.jac).max()<5e-5
    np.testing.assert_allclose(pred,expit(B@alternate.x),atol=1e-6,rtol=0)
    return pred


def score(cu,x,meta):
    pause,date,source,y,unknown,diff = meta
    known = unknown==0
    print("ticks, pauses, unknown, different",len(x),len(set(pause)),unknown.sum(),diff.sum())
    assert len(set(pause[~known]))==unknown.sum()
    def predict(held):
        train = ~held&known
        assert set(date[train]).isdisjoint(date[held])
        assert set(pause[train]).isdisjoint(pause[held])
        return np.stack([fit(x[train,:p],y[train],x[held,:p]) for p in [20,24,28]],axis=1)
    def totals(who,pred,z,miss):
        loss = (pred-z[:,None])**2
        gains = loss[:,[1,0,0]]-loss[:,[2,1,2]]
        other = gains-2*(pred[:,[1,0,0]]-pred[:,[2,1,2]])*miss[:,None]
        alt = (pred-(z+miss)[:,None])**2
        np.testing.assert_allclose(other,alt[:,[1,0,0]]-alt[:,[2,1,2]],atol=1e-12)
        lower,upper = np.minimum(gains,other),np.maximum(gains,other)
        print(who,len(z),"loss H O C",*loss.mean(axis=0).round(8),
              "gain C/O O/H C/H",*gains.mean(axis=0).round(8),
              "C/O limits",round(lower[:,0].mean(),8),round(upper[:,0].mean(),8))
        return np.column_stack([gains[:,0],lower[:,0],upper[:,0]])
    p = np.zeros((len(y),3))
    days = sorted(set(date))
    for d in days:
        p[date==d] = predict(date==d)
    assert np.all((p>0)&(p<1))
    z = totals("pooled",p,y,unknown)
    day = np.stack([z[date==d].mean(axis=0) for d in days])
    leave = [z[date!=d,1].mean() for d in days]
    lo,hi = cu["jack"](leave,z[:,1].mean())
    print("equal date observed min max",*day.mean(axis=0).round(8),
          "positive",int((day[:,0]>0).sum()),len(days),
          "pooled lower jackknife",round(lo,8),round(hi,8))
    passed = z[:,1].mean()>0 and day[:,1].mean()>0
    for s in ["S19A","S04"]:
        mask = source==s
        q = totals(s,p[mask],y[mask],unknown[mask])
        passed &= q[:,1].mean()>0
    q = totals("transfer",predict(mask),y[mask],unknown[mask])
    passed &= q[:,1].mean()>0
    print("pass",bool(passed),"stable",bool(passed and lo>0))


if __name__=="__main__":
    check()
    cu,oc,ivs,tags,ctx = prior["fp"]["load"](*map(Path,sys.argv[1:]),return_ctx=True)
    for guard in [oc.U//2,0]:
        print("input guard",guard/oc.U)
        score(cu,*table(oc,ivs,tags,ctx,guard))
