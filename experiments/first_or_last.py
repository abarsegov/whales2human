"""Matched comparisons between onset and end clocks. See first-or-last-plan.md."""
from bisect import bisect_right
from collections import Counter
import hashlib
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

CODE = {
    "first_coda_end.py":"655a4f38c7a6339a05c913995dc43e0b74db88f34006a8653d36b9f9e2811602",
    "forward_pause.py":"dc6ba9792debc45243e9781b92f091e7584a8ac7ac86de23bda59cc9a1dce440",
    "forward_forecast.py":"e351b66a0b6d8c048486ed283b8674d4dd15496fd24f984db31ff5d2c79d24fe"
}


def race(a,b,u,U):
    # u is age at F, L is age at restart or censoring.
    first = min(a["L"],b["L"])
    assert first > u+U//4
    if first>u+8*U:
        return "beyond"
    if a["L"]==b["L"]:
        return "tie"
    win = a["L"]<b["L"]
    if not (a if win else b)["event"]:
        return "censor"
    return first-u,int(win)


def construct(api,oc,ivs,tags,ctx):
    U = oc.U
    assert U%4==0
    X,_,dates,src,_,flag,_,uses = api["data"](oc,ivs,tags,ctx)
    roster,sets = api["fp"]["ledger"](oc,ivs,tags,True)
    features = {}
    for i,items in roster.items():
        for (issue,a,b,weight),(k,c,d) in zip(items,uses[i],strict=True):
            assert a==c and b==d and issue+7*U//4==a
            assert flag[k]==(weight>0) and dates[k]==ivs[i]["date"] and src[k]==ivs[i]["cohort"]
            key = i,issue
            if key in features:
                np.testing.assert_array_equal(features[key],X[k,2:-1])
            features[key] = X[k,2:-1]
    assert X.shape[1]==13
    roster_date,roster_dur = [],[]
    meta,base,counts,mass = [],[],Counter(),Counter()
    for i,js in sets:
        a = ivs[i]
        tag = tags[a["tag"]]
        E = a["E"]
        k = bisect_right(tag.ends,E)
        S,F = tag.starts[k],tag.ends[k]
        assert F>E and F>S
        assert S==min(s for s,f in zip(tag.starts,tag.ends) if f==F)
        D,u = F-S,F-E
        issue = u+U//4
        roster_date.append(a["date"])
        roster_dur.append(D)
        context = [np.log1p(issue/U),np.log1p(D/U),int(S<=E),int(a["cohort"]=="S04")]
        for j in js:
            b = ivs[j]
            assert i!=j and (a["tag"],a["cl"],a["date"])==(b["tag"],b["cl"],b["date"])
            assert bisect_right(tag.ends,b["E"]+issue)==bisect_right(tag.ends,b["E"])
            result = race(a,b,u,U)
            label = result if isinstance(result,str) else "scored"
            counts[label] += 1
            w = 1/len(js)
            mass[label] += w
            if label!="scored":
                continue
            t,win = result
            meta.append((i,j,a["date"],a["cohort"],S<=E,D,t,w,win))
            base.append([*(features[i,issue]-features[j,issue]),*context])
    assert len(sets)==497 and sum(counts.values())==7091 and abs(sum(mass.values())-497)<1e-8
    assert set(roster_date)==set(row[2] for row in meta)
    print("comparisons",dict(counts),"weights",{k:round(v,6) for k,v in mass.items()})
    col = [np.asarray(x) for x in zip(*meta)]
    return np.array(roster_date),np.array(roster_dur),np.array(base),col


def columns(z,w):
    mean = np.average(z,axis=0,weights=w)
    sd = np.sqrt(np.average((z-mean)**2,axis=0,weights=w))
    good = sd>1e-10
    def design(x):
        return np.column_stack([np.ones(len(x)),(x[:,good]-mean[good])/sd[good]])
    np.testing.assert_allclose(np.average(design(z)[:,1:],weights=w,axis=0),0,atol=1e-8)
    return design


def solve(x,y,w):
    pen = np.ones(x.shape[1])
    pen[0] = 0
    def objective(b):
        s = x@b
        nll = w@np.logaddexp(0.,(1-2*y)*s)
        return nll+.5*pen@(b*b),x.T@(w*(expit(s)-y))+pen*b
    b = np.zeros(x.shape[1])
    for _ in range(50):
        val,g = objective(b)
        if max(abs(g))<1e-9:
            break
        p = expit(x@b)
        direction = np.linalg.solve(x.T@((w*p*(1-p))[:,None]*x)+np.diag(pen),g)
        step = 1.
        while objective(b-step*direction)[0]>val+1e-10:
            step *= .5
            assert step>1e-7
        b -= step*direction
    ref = minimize(objective,np.zeros_like(b),jac=True,method="BFGS",options={"gtol":1e-9})
    assert max(abs(objective(b)[1]))<1e-6 and max(abs(ref.jac))<1e-5
    np.testing.assert_allclose(expit(x@b),expit(x@ref.x),rtol=0,atol=2e-6)
    return b


def bands(t,d,train_d,U):
    # Integer double ticks retain half-tick medians.
    z = sorted(int(x) for x in train_d)
    m2 = z[(len(z)-1)//2]+z[len(z)//2]
    diff = 2*d-m2
    clocks = np.column_stack([2*t,2*t+diff,2*t-diff])
    return (clocks>4*U).astype(int)+(clocks>8*U).astype(int),m2


def models(X,y,w,bins,fit,test):
    trans = columns(X[fit],w[fit])
    H = trans(X)
    Z = [H]+[np.column_stack([H,b==0,b==1]) for b in bins.T]
    scores = []
    betas = []
    for z in Z:
        b = solve(z[fit],y[fit],w[fit])
        scores.append(z[test]@b)
        betas.append(b)
    stack = np.vstack([z[fit] for z in Z[1:3]])
    shared = solve(stack,np.tile(y[fit],2),np.tile(w[fit],2)*.5)
    scores.extend(z[test]@shared for z in Z[1:3])
    s = np.array(scores).T
    LL = -np.logaddexp(0.,(1-2*y[test,None])*s)
    np.testing.assert_allclose(LL,np.log(expit((2*y[test,None]-1)*s)),atol=1e-10)
    same = bins[test,0]==bins[test,1]
    np.testing.assert_allclose(LL[same,4],LL[same,5],atol=1e-12)
    return LL,np.stack([b[-2:] for b in betas[1:]])


def tests():
    U = 100
    def ev(t,y=True):
        return dict(L=t,event=y)
    assert race(ev(826),ev(827),26,U)==(800,1)
    assert race(ev(827),ev(826),26,U)==(800,0)
    assert race(ev(827),ev(828),26,U)=="beyond"
    assert race(ev(53,False),ev(56),26,U)=="censor"
    assert race(ev(53),ev(56,False),26,U)==(27,1)
    assert race(ev(53),ev(53),26,U)=="tie"
    edge = np.array([200,201,400,401])
    b,m = bands(edge,np.full(4,150),[100,201],U)
    assert m==301 and b[:,0].tolist()==[0,1,1,2] and b[0,1]==0 and b[0,2]==1
    rng = np.random.default_rng(929)
    N = 6000
    bins,_ = bands(rng.integers(26,801,N),rng.integers(50,251,N),[150],U)
    fit = np.arange(N)<4000
    X = rng.normal(size=(N,3))
    for j in (0,1):
        eta = np.array([-1.6,1.6,0.])[bins[:,j]]
        y = (rng.random(N)<expit(eta)).astype(int)
        ll,coef = models(X,y,np.ones(N),bins,fit,~fit)
        assert np.argmax(ll[:,:4].mean(axis=0))==1+j and coef[j,1]>coef[j,0]
        assert ll[:,4+j].mean()>ll[:,5-j].mean()
    print("edges and synthetic clock recovery passed")


def evaluate(data,U,cu,drop=None):
    dates,durations,X,col = data
    i,j,day,source,pre,d,t,w,y = col
    active = np.ones(len(y),bool) if drop is None else day!=drop
    dates_ok = np.ones(len(dates),bool) if drop is None else dates!=drop
    days = sorted(set(day[active]))
    ll = np.full((len(y),6),np.nan)
    diff = np.zeros(len(y),bool)
    medians = []
    for target in days:
        test,train = active&(day==target),active&(day!=target)
        assert not set(np.r_[i[test],j[test]])&set(np.r_[i[train],j[train]])
        bins,m2 = bands(t,d,durations[dates_ok&(dates!=target)],U)
        medians.append(m2/(2*U))
        diff[test] = bins[test,0]!=bins[test,1]
        ll[test],_ = models(X,y,w,bins,train,test)
    assert np.isfinite(ll[active]).all()
    bins,_ = bands(t,d,durations[dates_ok],U)
    _,coeff = models(X,y,w,bins,active,active)
    print("drop",drop,"training median range",min(medians),max(medians))
    print("full-fit early late vs >4, end start mirror",coeff.round(6))
    C = np.column_stack([ll[:,1]-ll[:,2],ll[:,1]-ll[:,0],ll[:,2]-ll[:,0],
                         ll[:,1]-ll[:,3],ll[:,2]-ll[:,3],ll[:,4]-ll[:,5]])
    def mean(select):
        return np.average(C[select],axis=0,weights=w[select]) if select.any() else np.full(6,np.nan)
    print("label sets pairs mass wins | end-start end-base start-base end-mirror start-mirror shared")
    def show(label,select):
        select = select&active
        a = mean(select)
        print(label,len(set(i[select])),int(select.sum()),round(w[select].sum(),5),
              round(w[select]@y[select],5),*a.round(8))
        return a
    total = show("overall",active)
    same = show("agree",~diff)
    other = show("disagree",diff)
    portion = w[active&diff].sum()/w[active].sum()
    if 0<portion<1:
        np.testing.assert_allclose(total,(1-portion)*same+portion*other,atol=1e-12)
    print("primary contributions agree/disagree",(1-portion)*same[0],portion*other[0])
    grp = [show(n,source==n) for n in ("S19A","S04")]
    for label,mask in (("pre",pre),("post",~pre)):
        show(label,mask)
        show(label+" disagreement",mask&diff)
    per_date = np.array([show(k,day==k) if drop is None else mean(active&(day==k)) for k in days])
    equal = per_date.mean(axis=0)
    print("equal date",equal.round(8),"dates end ahead",sum(per_date[:,0]>0),"of",len(days))
    leave = [mean(active&(day!=k))[0] for k in days]
    interval = cu["jack"](leave,total[0])
    print("jackknife",np.round(interval,8))
    return total,other,equal,grp,interval,coeff


def run(earlier,*args):
    for f,h in CODE.items():
        if hashlib.sha256((earlier/f).read_bytes()).hexdigest()!=h:
            raise ValueError(f)
    api = runpy.run_path(str(earlier/"forward_forecast.py"))
    cu,oc,ivs,tags,ctx = api["fp"]["load"](*args,return_ctx=True)
    data = construct(api,oc,ivs,tags,ctx)
    dates,D,_,col = data
    print("duration seconds min quartiles max",np.quantile(D/oc.U,[0,.25,.5,.75,1]))
    biggest,n = sorted(Counter(dates).items(),key=lambda pair:(-pair[1],pair[0]))[0]
    print("largest date",biggest,n,"anchors covered",len(set(col[0])))
    total,other,equal,grp,(lo,hi),coef = evaluate(data,oc.U,cu)
    trimmed = evaluate(data,oc.U,cu,biggest)[0]
    for k,(name,bound) in enumerate([("end",lo),("start",-hi)]):
        direction = 1-2*k
        leads = np.array([equal[0],other[5],trimmed[0],*(g[0] for g in grp)])*direction
        success = (bound>0 and total[1+k]>0 and total[3+k]>0
                   and coef[k,1]>coef[k,0] and (leads>0).all())
        print(name,"passes",bool(success))


if __name__=="__main__":
    tests()
    run(*map(Path,sys.argv[1:]))
