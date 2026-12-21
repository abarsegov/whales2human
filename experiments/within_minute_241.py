"""Temporal holdout within one 241 deployment. See within-minute-241-plan.md."""
import hashlib
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

path = Path(__file__).with_name("close_rapid.py")
if hashlib.sha256(path.read_bytes()).hexdigest()!="166d412b7c963ce616acf27ebaec79bb1e8d9e93578f300fec05187025816ccc":
    raise ValueError("changed extraction")
api = runpy.run_path(str(path))
U,M,CUT = api["U"],api["M"],api["LATE"]
HALF = np.log(1.5)/2


def fit(X,y,train):
    A,z = X[train],y[train]
    def loss(b):
        eta = A@b
        return ((np.logaddexp(0.,eta)-eta*z).sum()+.5*(b[1:]@b[1:]),
                A.T@(expit(eta)-z)+np.r_[0.,b[1:]])
    zero = np.zeros(X.shape[1])
    best = minimize(loss,zero,method="BFGS",jac=True,options={"gtol":1e-9}).x
    grad = max(abs(loss(best)[1]))
    assert grad<1e-5
    # Separate Newton equations. Penalize only nonconstant columns.
    b = zero.copy()
    ridge = np.diag(np.r_[0.,np.ones(len(zero)-1)])
    for _ in range(70):
        q = 1/(1+np.exp(-(A@b)))
        step = np.linalg.solve(A.T@((q*(1-q))[:,None]*A)+ridge,A.T@(z-q)-ridge@b)
        b += step
        if max(abs(step))<1e-10:
            break
    assert max(abs(step))<1e-8
    np.testing.assert_allclose(expit(X@b),expit(X@best),atol=1e-6,rtol=0)
    return X@b


def recent(t,r):
    edges = t-5*U-np.arange(7)*M
    return -np.diff(r.searchsorted(edges)),int(r.searchsorted(edges[0])-r.searchsorted(t-35*U))


def design(d,r):
    _,_,at,_,_ = d["a"]
    _,_,bt,h,b = d["b"]
    flags = b.BUZZ_pres.to_numpy(dtype=float,na_value=np.nan)
    rows = []
    for i,t in enumerate(bt):
        if i<5 or not np.isfinite(h[i]) or h[i]<20:
            continue
        if not (np.all(np.isfinite(h[i-5:i])) and np.isin(flags[i-5:i+1],[0,1]).all()):
            continue
        if t-365*U<at[0] or t-5*U>at[-1]+M:
            continue
        counts,late = recent(t,r)
        ages = t-r
        verify = np.array([sum((ages>(5+j*60)*U)&(ages<=(65+j*60)*U)) for j in range(6)])
        np.testing.assert_array_equal(counts,verify)
        assert late==sum((ages>5*U)&(ages<=35*U))
        assert bt[i-5]==t-5*M and t==bt[i-1]+M
        sign = (2*late-1) if counts[0]==1 else 0
        x = [1.,h[i]/500,(h[i]-h[i-1])/100,(h[i]-h[i-5])/500,
             *flags[i-5:i][::-1],*np.minimum(counts,3)]
        rows.append((i,t,flags[i],sign,x))
    cols = list(zip(*rows))
    return tuple(np.array(col) for col in cols)


def loss(eta,y):
    ll = np.logaddexp(0.,eta)-eta*y
    p = expit(eta)
    alt = -np.log(np.where(y==1,p,1-p))
    np.testing.assert_allclose(ll,alt,atol=1e-10,rtol=0)
    return ll


def score(data,r,offset):
    ticks = r+offset*U
    i,t,y,s,X = design(data,ticks)
    train = t+M<=CUT
    test = t>=CUT
    sub = test&(s!=0)
    assert max(t[train])+M<=min(t[test])
    b = fit(X[:,:9],y,train)
    ctx = fit(X,y,train)
    pred = ctx+s*HALF
    vals = np.stack([loss(z,y) for z in (b,ctx,pred,ctx-s*HALF)],axis=1)
    change = vals[:,1]-vals[:,2]
    print("offset",offset,"fit",sum(train),"skipped",sum(~(train|test)),"test",sum(test),
          "primary",sum(sub),"y",int(sum(y[sub])))
    report = vals[sub].mean(0)
    gains = report-report[2]
    print("primary losses B CONTEXT RECENCY REVERSE",report.round(8),"gains",gains.round(8))
    print("all losses",vals[test].mean(0).round(8),"gain",round(change[test].mean(),8))
    n = int(sum(sub))
    hrs = t//(3600*U)
    groups = np.unique(hrs[sub])
    for sign in [-1,1]:
        sel = sub&(s==sign)
        print("half",sign,"n",sum(sel),"B now/prev",int(sum(y[sel])),int(sum(X[sel,4])),
              "observed and fitted",np.round([y[sel].mean(),expit(ctx[sel]).mean(),
                                                expit(pred[sel]).mean()],6))
    support = (n>=60 and min(sum(sub&(s==v)) for v in [-1,1])>=20
               and min(sum(sub&(y==v)) for v in [0,1])>=10 and len(groups)>=4)
    if n<2 or len(groups)<2:
        print("unsupported")
        return False,False
    delta = change[sub].mean()
    if offset:
        return support,delta>0
    print("UTC hours since midnight, n, gain",[(int(hour),int(sum(sub&(hrs==hour))),
            round(float(change[sub&(hrs==hour)].mean()),5)) for hour in groups])
    leave = [change[sub&(hrs!=h)].mean() for h in groups]
    # Rotate signs within the fixed ordered roster, with predictions and labels frozen.
    rotate = np.array([(vals[sub,1]-loss(ctx[sub]+HALF*np.roll(s[sub],j),y[sub])).mean()
                       for j in range(1,n)])
    ahead = np.mean(rotate<delta-1e-12)
    print("rotations >= observed",sum(rotate>=delta-1e-12),"of",len(rotate),
          "fraction strictly beaten",round(ahead,6),"min max dropped hour",np.round([min(leave),max(leave)],7))
    slope = np.mean((expit(ctx[sub])-y[sub])*s[sub])
    print("derivative loss at zero",round(slope,8),"any strictly helpful positive weight",slope<0)
    worst = np.where(sub)[0][np.argmin(change[sub])]
    k = i[worst]
    cause = ticks[(ticks>=t[worst]-65*U)&(ticks<t[worst]-5*U)]
    assert len(cause)==1
    print("worst B R row",data["b"][-1].index[k],"A detection age s",round((t[worst]-cause[0])/U,6),
          "B target",y[worst],"p0 p1",expit(np.array([ctx[worst],pred[worst]])).round(6),
          "gain",round(change[worst],7))
    return support,bool(delta>=.001 and min(gains[[0,3]])>0 and min(leave)>0 and ahead>.95)

if __name__=="__main__":
    for age,expected in [(5*U,(0,0)),(5*U+1,(1,1)),(35*U,(1,1)),(35*U+1,(1,0)),
                         (65*U,(1,0)),(65*U+1,(0,0))]:
        a,near = recent(0,np.array([-age]))
        assert (a[0],near)==expected
    data = api["load"](Path(sys.argv[1]))
    api["verify"](data)
    first,start,r = api["rapid"](data["a"][0])
    assert len(r)==442 and np.all((r>start)&(r-start<=1900000000))
    ok,positive = score(data,r,0)
    checks = [score(data,r,j) for j in [-2,2]]
    print("support",ok,"sensitivity support",[s for s,p in checks],
          "verdict",("inconclusive" if not ok else
          "survives" if positive and all(p for s,p in checks) else "retire"))
