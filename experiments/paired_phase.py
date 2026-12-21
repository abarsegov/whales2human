"""Frozen at paired-phase-plan.md, only prior-start information at issue."""
from bisect import bisect_left,bisect_right
from collections import Counter,defaultdict
from hashlib import sha256
from math import exp,log,log1p
from pathlib import Path
import random
import runpy
import sys

import numpy as np
from scipy.optimize import minimize

K = 32
DATE = "2015-03-31"


def sample(folder,*paths):
    f = folder/"first_coda_end.py"
    if sha256(f.read_bytes()).hexdigest()!="655a4f38c7a6339a05c913995dc43e0b74db88f34006a8653d36b9f9e2811602":
        raise ValueError(f)
    cu,oc,ivs,_,ctx = runpy.run_path(str(f))["cohort"](*paths,return_ctx=True)
    U = oc.U
    assert U%4==0 and len(ivs)==1246
    rows,calls,ends = [],{},{}
    for tag,c in ctx.items():
        others = sorted(r["start"] for r in c["group"] if r["focal"]==0)
        ends[tag] = others
        for k,(_,_,group) in enumerate(c["clusters"]):
            wear = sorted([r for r in group if r["focal"]==1],
                          key=lambda r:(r["start"],r["line"]))
            for j,r in enumerate(wear):
                calls[tag,k,r["line"]] = (r,[v["start"] for v in wear[:j]])
    for v in ivs:
        tag = v["tag"]
        w,past = calls[tag,v["cl"],v["line"]]
        T,E,L = w["start"],v["E"],v["L"]
        assert w["complete"] and w["end"]==E and T<E
        left,right = max(E-T,U//2),min(E+L-T,8*U)
        if left>=right:
            continue
        other = ends[tag]
        def pair(t):
            assert t+U//2<=T+left
            vals = other[bisect_left(other,t-U//2):bisect_right(other,t+U//2)]
            assert vals==[s for s in other if abs(s-t)<=U//2]
            return vals
        a = pair(T)
        run = bool(past and pair(past[-1]))
        n = bisect_left(other,T-U//2)-bisect_left(other,T-10*U)
        assert n==sum(T-10*U<=x<T-U//2 for x in other)
        gaps = [T-past[-1] if past else 0,past[-1]-past[-2] if len(past)>1 else 0]
        assert min(gaps)>=0
        x = [(E-T)/U,log(w["n"]),log1p(n),len(a)>1,
             min((abs(z-T) for z in a),default=0)/(U//2),
             *[log1p(g/U) for g in gaps],len(past)>0,len(past)>1,run,run and bool(a)]
        ev = bool(v["event"] and E+L-T<=8*U)
        if ev:
            nxt = calls[tag,v["cl"],v["target"]][0]
            assert nxt["start"]-T==right
        r = dict(day=v["date"],src=v["cohort"],tag=tag,line=v["line"],T=T,
                 l=2*left,r=2*right,hit=ev,pair=bool(a),m=len(a),x=x,
                 dt=a[0]-T if len(a)==1 else 0,prev=run)
        rows.append(r)
    print("roster",len(rows),"dropped",len(ivs)-len(rows),"by source and through split",
          dict(Counter((w["src"],w["day"]<=DATE) for w in rows)))
    return rows,2*U,cu["jack"]


def index(t,V):
    return min(K-1,max(0,(t-1)//(V//4)))


def lengths(w,V,h):
    # V ticks per second, and dt (raw source ticks) is half the signed lag.
    lo,hi = w["l"]-h,w["r"]-h
    q = V//4
    borders = [lo]+[max(lo,min(j*q,hi)) for j in range(1,K)]+[hi]
    time = [b-a for a,b in zip(borders,borders[1:])]
    assert sum(time)==w["r"]-w["l"] and min(time)>=0
    event = index(hi,V)
    assert time[event]>0
    return time,event


def fit(rows,V,plain=False):
    p = K if plain else 2*K
    x = np.array([w["x"] for w in rows],float)
    if plain:
        x = x[:,[0,1,2,5,6,7,8]]
    z = np.array([w["pair"] for w in rows],float)[:,None]
    data = [lengths(w,V,0) for w in rows]
    duration = np.array([[u/V for u in seconds] for seconds,_ in data])
    events = np.eye(K)[[event for _,event in data]]*np.array([w["hit"] for w in rows])[:,None]
    def fg(theta):
        a = theta[:K]+(0 if plain else z*theta[K:p])+(x@theta[p:])[:,None]
        integral = duration*np.exp(a)
        val = integral.sum()-(events*a).sum()+.5*theta@theta
        d = integral-events
        g = theta.copy()
        g[:K] += d.sum(0)
        if not plain:
            g[K:p] += (z*d).sum(0)
        g[p:] += x.T@d.sum(1)
        for j in range(0,p,K):
            delta = np.diff(theta[j:j+K])
            val += 2*delta@delta
            g[j:j+K-1] -= 4*delta
            g[j+1:j+K] += 4*delta
        return val,g
    start = np.zeros(p+x.shape[1])
    point = np.linspace(-.1,.1,len(start))
    direction = np.cos(np.arange(len(start)))
    fd = (fg(point+1e-6*direction)[0]-fg(point-1e-6*direction)[0])/2e-6
    np.testing.assert_allclose(fd,fg(point)[1]@direction,atol=1e-5,rtol=1e-7)
    best = minimize(fg,start,method="BFGS",jac=True,options={"gtol":1e-7}).x
    grad = max(abs(fg(best)[1]))
    assert grad<1e-5
    print("training",len(rows),"events",sum(w["hit"] for w in rows),
          "plain",plain,"max gradient",round(grad,9))
    def predict(w):
        feats = np.array(w["x"],float)
        if plain:
            feats = feats[[0,1,2,5,6,7,8]]
        return best[:K]+(0 if plain or not w["pair"] else best[K:p])+feats@best[p:]
    return predict


def score(w,V,h,rates):
    ticks,k = lengths(w,V,h)
    val = (rates[k] if w["hit"] else 0.)-sum((a/V)*exp(b) for a,b in zip(ticks,rates))
    return val,k


def independent(w,V,h,rates):
    split = [w["l"]]+[t for j in range(1,K)
             if w["l"]<(t:=j*(V//4)+h)<w["r"]]+[w["r"]]
    area = 0.
    for a,b in zip(split,split[1:]):
        j = sum(a+b>2*(h+e*V//4) for e in range(1,K))
        area += exp(rates[j])*((b-a)/V)
    k = sum(w["r"]>h+e*V//4 for e in range(1,K))
    return (rates[k] if w["hit"] else 0.)-area

def run(*paths):
    data,V,jack = sample(*paths)
    train = [w for w in data if w["day"]<=DATE]
    test = sorted([w for w in data if w["day"]>DATE and w["m"]==1],
                  key=lambda w:(w["tag"],w["T"],w["line"]))
    assert all(w["src"]=="S19A" for w in train)
    print("single pairs",len(test),"events",sum(w["hit"] for w in test))
    if not test:
        print("insufficient support")
        return
    for j in range(1,K):
        assert index(j*V//4,V)==j-1 and index(j*V//4+1,V)==j
    primary = fit(train,V)
    minus = fit([w for w in train if w["day"]!="2015-03-02"],V)
    plain = fit(train,V,plain=True)
    effects,changes,tags = [],[],defaultdict(list)
    for i,w in enumerate(test):
        lag = w["dt"]
        effects.append([])
        tags[w["tag"]].append(i)
        for f in [primary,minus,plain]:
            rates = f(w)
            scores,bins = [],[]
            for h in [0,lag,-lag,2*lag]:
                s,k = score(w,V,h,rates)
                assert abs(s-independent(w,V,h,rates))<1e-10
                scores.append(s)
                bins.append(k)
            if f is primary:
                effects[-1].extend([a-scores[0] for a in scores[1:]])
                changes.append(w["hit"] and bins[0]!=bins[1])
            else:
                effects[-1].append(scores[1]-scores[0])
    effects = np.array(effects)
    days = np.array([w["day"] for w in test])
    hits = np.array([w["hit"] for w in test])
    src = np.array([w["src"] for w in test])
    delta = np.array([2*w["dt"]/V for w in test])
    allrows = np.ones(len(test),bool)
    def avg(mask):
        return np.mean([effects[mask&(days==d)].mean(0) for d in np.unique(days[mask])],axis=0)
    def show(label,mask):
        if not mask.any():
            print(label,"empty")
            return np.full(5,np.nan)
        result = avg(mask)
        print(label,"n events changed dates",sum(mask),sum(hits&mask),sum(mask&changes),
              len(np.unique(days[mask])),result.round(7))
        return result
    print("date-equal gains in nats vs respective baseline: midpoint reflected full noMarch2 noPairModel")
    main = show("pooled",allrows)
    sources = [src==s for s in ["S19A","S04"]]
    bysource = [show(s,m) for s,m in zip(["S19A","S04"],sources)]
    dates = np.unique(days)
    for d in dates:
        show(d,days==d)
    runmask = np.array([w["prev"] for w in test])
    guard = np.array([w["l"]-2*w["dt"]>=V//4 for w in test])
    for name,mask in [("other first",delta<0),("wearer first",delta>0),("tie",delta==0),
                      ("previous paired",runmask),("previous not paired",~runmask),("guard",guard)]:
        show(name,mask)
    if len(dates)<2:
        print("insufficient dates")
        return
    leave = [avg(days!=d)[0] for d in dates]
    print("omission range",min(leave),max(leave),"date jack",jack(leave,main[0]))
    # Precompute each possible within-tag cyclic shift. Fixed per-row weights
    # make the sum across tags identical to the mean of the date means.
    weights = np.array([1/(len(dates)*sum(days==d)) for d in days])
    tables = {}
    for tag,ii in sorted(tags.items()):
        n = len(ii)
        buf = np.zeros(n)
        for pos,i in enumerate(ii):
            w = test[i]
            rates = primary(w)
            base = score(w,V,0,rates)[0]
            for j in range(n):
                h = test[ii[(pos-j)%n]]["dt"]
                buf[j] += weights[i]*(score(w,V,h,rates)[0]-base)
        tables[tag] = buf
    assert abs(sum(v[0] for v in tables.values())-main[0])<1e-10
    rng = random.Random(1027)
    controls = np.array([sum(v[rng.randrange(len(v))] for v in tables.values()) for _ in range(999)])
    wins = sum(main[0]>controls+1e-12)
    print("beats",wins,"/999 control 5,50,95",np.percentile(controls,[5,50,95]).round(7))
    for i in [np.argmin(effects[:,0]),np.argmax(effects[:,0])]:
        w = test[i]
        print("example",w["tag"],w["line"],"delta",delta[i],"event",w["hit"],
              "stop age",w["r"]/V,"change",effects[i,0])
    support = all(sum(m)>=30 and sum(hits&m)>=20 for m in sources) and len(dates)>=5
    ok = (main[0]>=.005 and min(r[0] for r in bysource)>0 and min(leave)>0
          and main[0]>main[1] and wins>=.95*999)
    print("support",support,"rule",ok,"verdict",
          "insufficient" if not support else "survives" if ok else "retire")


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
