"""At a fixed time after B, does duration order predict a return by A?"""
from collections import Counter
import importlib.util
from math import log1p
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

spec = importlib.util.spec_from_file_location("rank",Path(__file__).with_name("role_rank.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
PRIMARY = set("106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 115b 133b 134a".split())
NS = 10**9


def issue(seq,i,delay):
    a,b = seq[i:i+2]
    if not (a.valid and b.valid and a.role!=b.role and a.size==b.size and a.t<b.t):
        return None
    deadline = b.t+delay
    if i and seq[i-1].t==a.t:
        return None
    if max(a.t+a.length,b.t+b.length)>deadline:
        return None
    if i+2<len(seq) and seq[i+2].t<=deadline:
        return None
    earlier = seq[:i]
    def gap(t):
        return log1p(min(t/NS,30))
    def person(x):
        prior = [j for j,z in enumerate(earlier) if z.role==x.role]
        old = [earlier[j].length for j in prior if earlier[j].valid and
               earlier[j].size==x.size and earlier[j].t+earlier[j].length<=a.t]
        return (gap(x.t-earlier[prior[-1]].t) if prior else log1p(30),
                int(not prior),old[-1]/NS if old else 0,int(not old),prior[-1] if prior else None)
    pa,ma,oa,na,_ = person(a)
    pb,mb,ob,nb,j = person(b)
    recent = [v.role for v in earlier[-8:]]
    ca,cb = recent.count(a.role),recent.count(b.role)
    follower = float(j is not None and seq[j+1].role==a.role)
    history = (gap(b.t-a.t),pa,pb,ma,mb,pa-pb,a.length/NS,a.size+1,
               int(a.role=="1"),int(b.role=="1"),ca,cb,len(recent)-ca-cb,
               follower,oa,na,ob,nb)  # mb also denotes no earlier B
    return history+(b.length/NS,m.sign(a.length-b.length))


def panel(name,seqs,ms,skip=False):
    stats = Counter()
    censor = Counter()
    rows = []
    for seq in seqs:
        next_i = 0
        for i in range(len(seq)-1):
            if skip and i<next_i:
                continue
            x = issue(seq,i,ms*1000000)
            until = seq[i+1].t+ms*1000000
            assert issue([r for r in seq if r.t<=until],i,ms*1000000)==x
            if x is None:
                continue
            stats["issued"]+=1
            next_i=i+3
            if i+2==len(seq):
                reason = "end"
            elif i+3<len(seq) and seq[i+3].t==seq[i+2].t:
                reason = "simultaneous"
            elif not seq[i+2].role:
                reason = "unlabelled"
            else:
                reason = None
            if reason:
                stats[reason]+=1
                censor[x[-1]]+=1
                continue
            y = int(seq[i+2].role==seq[i].role)
            stats["scored"]+=1
            stats["A next"]+=y
            rows.append((seq[i].file[:5],x,y))
    print(name,dict(sorted(stats.items())),"missing by rank",dict(sorted(censor.items())))
    if not rows:
        return None
    day,x,y = zip(*rows)
    return np.array(day),np.array(x,float),np.array(y,float)


def fit(train,y,test,check):
    center,scale = train.mean(axis=0),train.std(axis=0)
    scale[np.ptp(train,axis=0)==0] = 1.
    def prep(x):
        return np.column_stack([np.ones(len(x)),(x-center)/scale])
    X,U = prep(train),prep(test)
    def val(b):
        z = X@b
        return np.sum(np.logaddexp(0,z)-y*z)+b@b/2
    def grad(b):
        return X.T@(expit(X@b)-y)+b
    def hess(b):
        p = expit(X@b)
        return X.T@(X*(p*(1-p))[:,None])+np.eye(len(b))
    guess = np.zeros(X.shape[1])
    sol = minimize(val,guess,method="trust-exact",jac=grad,hess=hess,options={"gtol":1e-9})
    assert np.linalg.norm(grad(sol.x),np.inf)<1e-5
    p = expit(U@sol.x)
    if check:
        alt = minimize(val,guess,method="L-BFGS-B",jac=grad,options={"ftol":1e-14,"gtol":1e-10,"maxiter":1000})
        assert np.max(abs(p-expit(U@alt.x)))<1e-5
    return p


def predict(train,y,test,check):
    h = list(range(train.shape[1]-2))
    return np.column_stack([fit(train[:,k],y,test[:,k],check) for k in
                            (h,h+[-1],h+[-2],h+[-2,-1])])

def numbers(values):
    return " ".join("%.7f"%v for v in values)


def evaluate(group,train=None,primary=False):
    if group is None:
        print("No usable targets")
        return
    d,X,y = group
    dates = sorted(set(d))
    if train is None and len(dates)<2:
        print("Insufficient dates")
        return
    if train is not None:
        pred = predict(train[1],train[2],X,True)
    else:
        pred = np.full((len(y),4),np.nan)
        for day in dates:
            k = d==day
            pred[k] = predict(X[~k],y[~k],X[k],primary)
    loss = (y[:,None]-pred)**2
    assert np.isfinite(loss).all()
    L = np.vstack([loss[d==day].mean(axis=0) for day in dates])
    print("dates",len(dates),"mean history, +rank, +B duration, +both",numbers(L.mean(axis=0)))
    for k in (0,2):
        gain = L[:,k]-L[:,k+1]
        n,positive = len(gain),int(sum(gain>0))
        lo = min(np.delete(gain,j).mean() for j in range(n)) if n>1 else float("-inf")
        if train is not None:
            supported = n>=2 and len(y)>=20 and min(y.sum(),len(y)-y.sum())>=5
            passed = positive==n
        else:
            supported = n>=6 and len(y)>=100 and min(y.sum(),len(y)-y.sum())>=20
            passed = gain.mean()>=.002 and positive>n/2 and lo>0
        print("gain vs",("history" if k==0 else "duration"),numbers([gain.mean()]),
              "wins",positive,"omission min",numbers([lo]) if n>1 else None,
              "support",bool(supported),"passes" if supported and passed else
              "fails" if supported else "unresolved")
        if primary or train is not None:
            print("  date gains",numbers(gain))


def run(csvpath,folder):
    files = m.read(csvpath,folder)
    base = [v for key,v in files["S01"].items() if key[2:6] in PRIMARY]
    assert {s[0].file[2:6] for s in base}==PRIMARY
    main = panel("Primary 1.00 s",base,1000)
    evaluate(main,primary=True)
    print("All primary probabilities agree between two optimizers within 1e-5")
    for ms in (750,1250):
        evaluate(panel("Timing %d ms"%ms,base,ms))
    disputed,seg = m.segment(files["S01"])
    assert disputed==696
    evaluate(panel("All segmented 1.00 s",seg,1000))
    evaluate(panel("Disjoint 1.00 s",base,1000,True))
    evaluate(panel("Transfer S04",files["S04"].values(),1000),train=main)
    print("Prefix-only feature and issuance comparisons passed")


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
