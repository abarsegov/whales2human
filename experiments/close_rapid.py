"""Eligibility of rapid lists on the two 241 tags. See close-rapid-plan.md."""
from datetime import datetime,timezone
from hashlib import file_digest
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import rdata

PINS = {
    "clall.txt":"266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "Supplementary_data.Rdata":"aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
}
U = 1_000_000_000
M = 60*U
DAY = int(datetime(2019,8,29,tzinfo=timezone.utc).timestamp())
ATTACHED = {"a":8*3600+32*60+44,"b":9*3600+43*60+14}
LATE = (19*3600+30*60)*U


def load(folder):
    for name,ref in PINS.items():
        with (folder/name).open("rb") as f:
            if file_digest(f,"sha256").hexdigest()!=ref:
                raise ValueError(name)
    classes = {**rdata.conversion.DEFAULT_CLASS_MAP,"POSIXct":lambda x,attrs:x}
    mt = rdata.read_rda(folder/"Supplementary_data.Rdata",constructor_dict=classes)["mtab"]
    names = ["sw19_241"+k for k in ATTACHED]
    pieces = []
    for chunk in pd.read_csv(folder/"clall.txt",sep=" ",skiprows=1,
                             names=["row","sss","tag","z"],usecols=["sss","tag","z"],
                             chunksize=200000,float_precision="round_trip"):
        pieces.append(chunk[chunk.tag.isin(names)])
    ct = pd.concat(pieces)
    d = {}
    for k,nc,nm in [("a",168025,1406),("b",91942,1254)]:
        m = mt[mt.ind=="sw19_241"+k].sort_values("datetime")
        c = ct[ct.tag=="sw19_241"+k].sort_values("sss")
        assert len(c)==nc and len(m)==nm
        t = np.rint((m.datetime.to_numpy(dtype=float)-DAY)*U).astype("int64")
        assert np.all(np.diff(t)==M) and 0<=t[0]<86400*U
        depth = m.depth_first.to_numpy(dtype=float,na_value=np.nan)
        secs = c.sss.to_numpy()
        z = c.z.to_numpy()
        assert np.isfinite(z).all() and np.isfinite(secs).all()
        q = np.rint(secs*U).astype("int64")
        assert np.max(abs(q/U-secs))<5.2e-10
        np.testing.assert_array_equal(np.diff(q)<=U//10,np.diff(secs)<=.100000001)
        x = q+ATTACHED[k]*U+14*U//10
        assert (np.diff(x)>0).all()
        d[k] = x,z,t,depth,m
    return d


def pressure(x,z,t,y):
    j = x.searchsorted(t).clip(1,len(x)-1)
    good = ((t>=LATE)&np.isfinite(y)&(x[j-1]<=t)&(t<=x[j])&
            ((x[j]-x[j-1]<=3*U)|(x[j]==t)|(x[j-1]==t)))
    yhat = np.interp(t,x,z)
    return np.where(good,abs(yhat-y),np.nan)


def verify(d):
    ok = []
    for k,other in [("a","b"),("b","a")]:
        x,z,t,y,_ = d[k]
        aligned = pressure(x,z,t,y)
        shifted = np.stack([pressure(x+h,z,t,y) for h in
                            (0,-U,U,-1127*U//100,1127*U//100)])
        common = np.isfinite(shifted).all(axis=0)
        swapped = pressure(*d[other][:2],t,y)
        both = common&np.isfinite(swapped)
        n = np.isfinite(aligned).sum()
        print("pressure",k,"after 19:30",sum(t>=LATE),"support",n,
              "median",round(np.nanmedian(aligned),6),"common",sum(common),
              "medians",np.median(shifted[:,common],axis=1).round(5),
              "swap",sum(both),round(np.median(swapped[both]),5),flush=True)
        ok.append(n>=200 and np.nanmedian(aligned)<.02 and both.sum()>=30 and
                  np.median(swapped[both])>5)
    if not all(ok):
        raise ValueError("clock gate")


def rapid(x):
    i = np.flatnonzero(np.diff(x)>U//10)+1
    a = np.r_[0,i]
    b = np.r_[i,len(x)]
    eligible = b-a>=20
    idx = np.concatenate([np.arange(lo,hi-19) for lo,hi in zip(a[eligible],b[eligible])])
    first = np.r_[True,x[idx[1:]]-x[idx[:-1]+19]>=5*U]
    starts = idx[first]
    # Independent sequential scan. Reset at every long gap.
    run,previous = 0,None
    onset = []
    count = 0
    for j,tick in enumerate(x):
        run = run+1 if j and tick-x[j-1]<=100000000 else 1
        if run<20:
            continue
        if previous is None or x[j-19]-previous>=5000000000:
            onset.append(j-19)
        previous = tick
        count += 1
    assert count==len(idx) and onset==list(starts)
    return x[idx],x[starts],x[starts+19]


def counts(times,t):
    result = times.searchsorted(t+M)-times.searchsorted(t)
    bins = ((times-t[0])//M)
    valid = (bins>=0)&(bins<len(t))
    np.testing.assert_array_equal(result,np.bincount(bins[valid],minlength=len(t)))
    return result

def metrics(y,p,mask,label=None):
    hits = int(sum(mask&(y==1)&p))
    fp = int(sum(mask&(y==0)&p))
    pos,neg = int(sum(mask&(y==1))),int(sum(mask&(y==0)))
    prec,rec = hits/max(1,hits+fp),hits/max(1,pos)
    f1 = 2*hits/max(1,pos+hits+fp)
    if label:
        print(label,"positive negative TP FP",pos,neg,hits,fp,"P R F1 FPR",
              np.round([prec,rec,f1,fp/max(1,neg)],5))
    return np.array([prec,rec,f1])


def audit(k,x,z,t,y,m):
    flags = m.BUZZ_pres.to_numpy(dtype=float,na_value=np.nan)
    valid = np.isin(flags,[0,1])
    raw,start,end = rapid(x)
    print("tag",k,"all sliding",len(raw),"bouts",len(start),"unmarked rows",sum(~valid))
    p = counts(start,t)>0
    full = metrics(flags,p,valid,"full")
    metrics(flags,counts(raw,t)>0,valid,"all sliding")
    for label,mask in [("early",t<15*3600*U),("mid",(t>=15*3600*U)&(t<LATE)),
                       ("late",t>=LATE)]:
        metrics(flags,p,valid&mask,label)
    vals = []
    for ms in [-120000,-60000,60000,120000,-2000,2000,-1400]+([110] if k=="b" else []):
        r = metrics(flags,counts(start+ms*(U//1000),t)>0,valid,str(ms)+"ms")
        if abs(ms)>=60000:
            vals.append(r[2])
    hours = t//(3600*U)
    leave = np.array([metrics(flags,p,valid&(hours!=h)) for h in np.unique(hours)])
    gap = full[2]-max(vals)
    enough = all(sum(valid&(flags==v))>=50 for v in [0,1])
    passed = bool(enough and min(full[:2])>=.8 and gap>=.10)
    print(k,"hour-deletion min",leave.min(0).round(6),
          "F1 advantage",round(gap,6),"passes",passed,flush=True)
    return passed


if __name__=="__main__":
    data = load(Path(sys.argv[1]))
    verify(data)
    passed = [audit(k,*row) for k,row in data.items()]
    print("two-tag gate",all(passed))
