"""Test prior movement in the fixed first-end sets. See before-pause-plan.md."""
from collections import Counter,defaultdict
import hashlib
import math
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

CODE = {
    "first_coda_end.py":"655a4f38c7a6339a05c913995dc43e0b74db88f34006a8653d36b9f9e2811602",
    "forward_pause.py":"dc6ba9792debc45243e9781b92f091e7584a8ac7ac86de23bda59cc9a1dce440",
    "forward_forecast.py":"e351b66a0b6d8c048486ed283b8674d4dd15496fd24f984db31ff5d2c79d24fe"
}
RELEASE = {"sw114b":23390,"sw119b":31620,"sw078a":35600,"sw085a":34260,"sw090b":32485}


def verify(p,expected):
    with p.open("rb") as stream:
        if hashlib.file_digest(stream,"sha256").hexdigest()!=expected:
            raise ValueError(p.name)


def sensor_inputs(folders):
    inputs = {}
    manifest = Path(__file__).with_name("before-pause.sha256")
    for line in manifest.read_text(encoding="utf-8").splitlines():
        h,name = line.split()
        p = next((d/name for d in folders if (d/name).exists()),None)
        if p is None:
            raise FileNotFoundError(name)
        verify(p,h)
        inputs["sw"+name[5:9]] = p
    assert len(inputs)==20
    return inputs


def samples(z,rate,start,U,lead,stop):
    # Exact ceiling on the integer tick grid, including 12.5 Hz.
    def at(seconds):
        return -(-((start-seconds*U)*int(rate*2))//(2*U))
    l,r = at(lead+10),at(lead)
    assert r-l==int(rate*10)
    if l<0 or r>stop:
        return None
    seg = z[l:r]
    if not np.isfinite(seg).all():
        return None
    depth,pitch,roll = seg[:,:3].T
    seconds = np.arange(len(depth))/rate
    x = seconds-seconds.mean()
    slope = (x@(depth-depth.mean()))/(x@x)
    acc = np.diff(seg[:,3:],axis=0)*rate
    delta = np.angle(np.exp(1j*np.diff(seg[:,1:3],axis=0)))*rate
    return np.array([depth.mean(),slope,abs(slope),np.sin(pitch).mean(),np.cos(roll).mean(),
                     np.log1p(np.sqrt((acc**2).sum(axis=1).mean())),
                     *np.log1p(np.sqrt((delta**2).mean(axis=0)))])


def tests():
    for rate in (10.,12.5):
        t = np.arange(int(rate*40))/rate
        z = np.column_stack([2*t,0*t,.1*t,t,2*t,2*t])
        z[:,2] = (z[:,2]+np.pi)%(2*np.pi)-np.pi
        a = samples(z,rate,3600,100,2,len(z))
        ix = (t>=24)&(t<34)
        np.testing.assert_allclose(a,[2*t[ix].mean(),2,2,0,np.cos(.1*t[ix]).mean(),
                                      np.log1p(3),0,np.log1p(.1)],atol=1e-11)
        z[~ix] = np.nan
        np.testing.assert_array_equal(samples(z,rate,3600,100,2,len(z)),a)
        assert samples(z,rate,3601,100,2,len(z)) is None
        assert samples(z,rate,10,100,2,len(z)) is None


def load_motion(files,oc,ivs,ctx):
    cols = ["p","pitch","roll","A"]
    result = np.full((2,len(ivs),8),np.nan)
    starts = {}
    for tag,path in sorted(files.items()):
        rows = {r["line"]:r for r in ctx[tag]["group"]}
        mat = loadmat(path,variable_names=cols+["fs"],squeeze_me=True)
        fs = float(mat["fs"])
        assert fs in (10.,12.5) and int(math.ceil(fs))==int(path.stem[-2:])
        z = np.column_stack([mat[k] for k in cols])
        assert z.shape[1]==6
        stop = len(z)-int(60*fs)
        if tag in RELEASE:
            stop = min(stop,int((RELEASE[tag]-30)*fs))
        counts = Counter()
        for i,v in enumerate(ivs):
            if v["tag"]!=tag:
                continue
            row = rows[v["line"]]
            assert row["end"]==v["E"] and row["focal"]==1
            starts[i] = row["start"]
            for m,lead in enumerate((2,12)):
                a = samples(z,fs,starts[i],oc.U,lead,stop)
                if a is not None:
                    result[m,i] = a
                    counts[m] += 1
        print(tag,"Hz and usable windows",fs,counts[0],counts[1])
        del z,mat
    assert len(starts)==1002
    return result,starts


def roster(api,oc,ivs,tags,ctx):
    table = api["data"](oc,ivs,tags,ctx)
    X,Y,d,source,w,role,known,use = table
    roles,anchors = api["fp"]["ledger"](oc,ivs,tags,True)
    members = defaultdict(list)
    for i,js in anchors:
        for j in [i,*js]:
            members[j].append(i)
    index = np.full(len(d),-1,dtype=int)
    set_id = index.copy()
    post = np.zeros(len(d),bool)
    earliest = {}
    for j,assignments in use.items():
        assert len(assignments)==len(members[j])
        for (k,a,b),anchor in zip(assignments,members[j]):
            index[k],set_id[k] = j,anchor
            assert role[k]==(j==anchor) and d[k]==ivs[anchor]["date"]
            if anchor not in earliest:
                v = ivs[anchor]
                T = tags[v["tag"]]
                end = min(u for u in T.ends if u>v["E"])
                earliest[anchor] = (end,min(t for t,e in zip(T.starts,T.ends) if e==end))
            end,on = earliest[anchor]
            assert end-ivs[anchor]["E"]==a-2*oc.U
            post[k] = on>ivs[anchor]["E"]
    assert set(index)==set(roles) and len(set(set_id))==497
    early = source=="S19A"
    assert role[early].sum()==417
    return table,index,set_id,post,early,earliest


def logistic(x,y,w,v):
    m = np.average(x,axis=0,weights=w)
    s = np.sqrt(np.average((x-m)**2,axis=0,weights=w))
    good = s>1e-10
    def model(X):
        return np.column_stack([np.ones(len(X)),(X[:,good]-m[good])/s[good]])
    a,test = model(x),model(v)
    lam = np.ones(a.shape[1])
    lam[0] = 0.
    def loss(b):
        score = a@b
        return (w@(np.logaddexp(0.,score)-y*score)+.5*lam@(b*b),
                a.T@(w*(expit(score)-y))+lam*b)
    b = np.zeros(a.shape[1])
    for _ in range(60):
        val,g = loss(b)
        if abs(g).max()<1e-8:
            break
        p = expit(a@b)
        H = a.T@((w*p*(1-p))[:,None]*a)+np.diag(lam)
        step = np.linalg.solve(H,g)
        u = 1.
        while loss(b-u*step)[0]>val+1e-10:
            u /= 2
            assert u>1e-7
        b -= step*u
    check = minimize(loss,np.zeros_like(b),method="BFGS",jac=True,options={"gtol":1e-8})
    assert abs(loss(b)[1]).max()<1e-6 and abs(check.jac).max()<1e-5
    prob = expit(test@b)
    np.testing.assert_allclose(prob,expit(test@check.x),rtol=0,atol=1e-6)
    return prob


# Positive = gain. Final column tests how much the marker gain shrinks.
CONTRAST = np.array([[1.,-1,0,0], [0,0,1,-1], [1,0,-1,0],
                     [0,1,0,-1], [.5,-.5,-1,1]])


def evaluate(label,ok,motion,ids,table,ivs,api,cu,by_date=False):
    X,Y,dates,src,w,roles,known,use = table
    days = sorted(set(dates[ok]))
    print(label,"anchors",sum(roles&ok),"dates",len(days),flush=True)
    if len(days)<2:
        print("insufficient support")
        return False
    assert np.isfinite(motion[ok]).all() and set(src[ok])=={"S19A"}
    np.testing.assert_allclose(w[roles&ok].sum(),w[~roles&ok].sum())
    features = [X[:,:-1],X,np.column_stack([X[:,:-1],motion]),np.column_stack([X,motion])]
    earlier = [X[:,:7],np.column_stack([X[:,:7],motion])]
    preds = np.zeros((len(ok),4,3))
    selection = np.zeros((len(ok),2))
    for d in days:
        held,train = ok&(dates==d),ok&(dates!=d)
        assert not set(ids[train])&set(ids[held])
        np.testing.assert_allclose(w[held&roles].sum(),.5*sum(held&roles))
        np.testing.assert_allclose(w[held&~roles].sum(),.5*sum(held&roles))
        fit = train&known
        for k,x in enumerate(features):
            preds[held,k] = api["fit"](x[fit],Y[fit],w[fit],x[held])
        for k,x in enumerate(earlier):
            selection[held,k] = logistic(x[train],roles[train].astype(float),w[train],x[held])
    np.testing.assert_allclose(preds[ok].sum(axis=2),1.)
    outcome_loss = np.sum((preds-Y[:,None,:])**2,axis=2)
    selection_loss = (selection-roles[:,None])**2
    print("loss H HE HM HME",*np.average(outcome_loss[ok],weights=w[ok],axis=0).round(7))
    # Loss for each possible outcome, then transform before subject-level extrema.
    L = 1+(preds**2).sum(axis=2)[:,:,None]-2*preds
    C = (L.transpose(0,2,1)@CONTRAST.T)*w[:,None,None]
    contrast = np.sum(C*Y[:,:,None],axis=1)
    np.testing.assert_allclose(contrast,(outcome_loss@CONTRAST.T)*w[:,None],atol=1e-12)
    values = np.zeros((len(days),3,len(CONTRAST)))
    den = np.array([w[ok&(dates==d)].sum() for d in days])
    for j,entries in use.items():
        keep = [entry for entry in entries if ok[entry[0]]]
        if not keep:
            continue
        k = days.index(ivs[j]["date"])
        z = contrast[[entry[0] for entry in keep]].sum(axis=0)
        lo,hi = z.copy(),z.copy()
        if not ivs[j]["event"]:
            for h in range(len(z)):
                lo[h],hi[h] = api["range_loss"](keep,ivs[j]["L"],C[:,:,h])
        assert (lo<=z+1e-10).all() and (hi>=z-1e-10).all()
        values[k] += np.stack([z,lo,hi])
    pooled = values.sum(axis=0)/den.sum()
    equal = np.mean(values/den[:,None,None],axis=0)
    np.testing.assert_allclose(pooled[0],contrast[ok].sum(axis=0)/den.sum(),atol=1e-10)
    # Selection diagnostic uses both roles, including pauses with a later censor.
    delta = selection_loss[:,0]-selection_loss[:,1]
    sel = [np.average(delta[ok&(dates==d)],weights=w[ok&(dates==d)]) for d in days]
    print("selection gain pooled equal date",round(np.average(sel,weights=den),7),
          round(np.mean(sel),7))
    print("gain H-HE HM-HME H-HM HE-HME half-first minus second")
    print("pooled obs low high",pooled.round(7),sep="\n")
    print("equal obs low high",equal.round(7),sep="\n")
    if by_date:
        leave = (values[:,0].sum(axis=0)-values[:,0])/(den.sum()-den[:,None])
        for k in [1,4]:
            print("jackknife",k,*np.round(cu["jack"](leave[:,k],pooled[0,k]),7))
        print("dates gaining with movement and marker",int(sum(values[:,0,1]>0)))
    def explains(lower):
        return bool(lower[0]>0 and lower[2]>0 and lower[4]>=0)
    return explains(pooled[1]) and explains(equal[1])


def run(earlier,p929,p738,p465,early,may,*sensor_folders):
    for filename,h in CODE.items():
        verify(earlier/filename,h)
    api = runpy.run_path(str(earlier/"forward_forecast.py"))
    files = sensor_inputs(sensor_folders)
    cu,oc,ivs,tags,ctx = api["fp"]["load"](p929,p738,p465,early,may,return_ctx=True)
    assert set(files)=={v["tag"] for v in ivs if v["cohort"]=="S19A"}
    table,idx,anchors,post,eligible,first = roster(api,oc,ivs,tags,ctx)
    dates,roles = table[2],table[5]
    z,starts = load_motion(files,oc,ivs,ctx)
    for k,lead in enumerate([2,12]):
        motion = z[k,idx]
        missing = eligible&~np.isfinite(motion).all(axis=1)
        excluded = set(anchors[missing])
        ok = eligible&~np.isin(anchors,list(excluded))
        days = Counter(dates[ok&roles])
        if not days:
            print("no support")
            return
        day,n = sorted(days.items(),key=lambda v:(-v[1],v[0]))[0]
        sample = int(sum(ok&roles))
        overlap = sum(first[j][1]<=starts[j]-lead*oc.U for j in anchors[ok&roles])
        print("lead",lead,"excluded sets",len(excluded),"anchors",sample,
              "days",len(days),"largest",day,n,"onset by motion cutoff",overlap)
        support = sample>=300 and len(days)>=8 and sample-n>=100
        primary = evaluate("full",ok,motion,idx,table,ivs,api,cu,True)
        if k==0:
            trim = evaluate("drop largest",ok&(dates!=day),motion,idx,table,ivs,api,cu)
            print("support",support,"movement criterion",bool(support and primary and trim))
            evaluate("onsets after E",ok&post,motion,idx,table,ivs,api,cu)


if __name__=="__main__":
    tests()
    run(*map(Path,sys.argv[1:]))
