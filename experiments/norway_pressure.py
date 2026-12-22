"""Bounds on pressure at joint starts, using table or figure separately."""
from collections import Counter
import hashlib
import importlib.util
from pathlib import Path
import re
import sys
import warnings

import numpy as np
import pymupdf
import pypdf
import rdata


def pin(path, digest, code=False):
    data = path.read_bytes()
    if code:
        data = data.replace(b"\r\n", b"\n")
    assert hashlib.sha256(data).hexdigest()==digest, path.name
    if code:
        return data.decode("utf-8")


src = Path(__file__).with_name("departure_pressure.py")
pin(src, "d3574b0dffb35c7f57a584f44ac0c3a2e70fe513c3789c150c6f1026cee385cc", True)
spec = importlib.util.spec_from_file_location("first", src)
f = importlib.util.module_from_spec(spec)
spec.loader.exec_module(f)
ORIGIN = 1567067565.2
TAGS = {"sw19_241a":0, "sw19_241b":4230}
PAGES = dict(zip(TAGS,[184,197]))


def table(folder):
    path = folder/"Supplementary_data.Rdata"
    pin(path, "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        tab = rdata.read_rda(path)["mtab"]
    out = {}
    for tag,n in zip(TAGS, [1406,1254]):
        g = tab[tab["ind"]==tag]
        t,z = g[["datetime","depth_first"]].to_numpy(dtype=float, na_value=np.nan).T
        assert len(t)==n and np.isfinite(t).all() and (np.diff(t)>0).all()
        k = np.isfinite(z)
        out[tag] = t[k]-ORIGIN,z[k]
    return out


def calibrate(marks, records, windows):
    for who,(t,z) in records.items():
        k = np.ones(len(t),bool)
        for e in windows:
            at,end = interval(e)
            k &= (t<at-125)|(t>max(end,at+5)+120)
        residuals = []
        for name in (who, next(a for a in TAGS if a!=who)):
            x,y = marks[name]
            mask = np.isfinite(y)
            x,y = x[mask]+TAGS[name], y[mask]
            i = x.searchsorted(t)
            j = i.clip(1,len(x)-1)
            kept = k & (i>0) & (i<len(x)) & (x[j]-x[j-1]<=3)
            residuals.append(np.where(kept,abs(np.interp(t,x,y)-z),np.nan))
        a,b = residuals
        h = np.isfinite(a+b)
        n = np.isfinite(a).sum()
        med = np.nanmedian(a)
        ok = n>=60 and med<=1 and h.sum()>=20 and np.median(a[h])<np.median(b[h])
        print("Off-window clock",who,"n, median, common, same/swapped medians, pass",
              n,round(med,4),h.sum(),round(np.median(a[h]),4),round(np.median(b[h]),4),bool(ok))
        if not ok:
            return False
    return True


def panel_check(x,y,records,tag):
    stats = []
    for name in (tag,next(a for a in TAGS if a!=tag)):
        t,z = records[name]
        j = x.searchsorted(t).clip(1,len(x)-1)
        j -= t-x[j-1]<=x[j]-t
        k = abs(x[j]-t)<=3
        if not k.any():
            return False
        stats.append((k.sum(),*np.percentile(abs(y[j[k]]-z[k]),[50,90])))
    (n,m,q),(other,sw,_) = stats
    print("Panel calibration",tag,n,round(m,4),round(q,4),"swapped",other,round(sw,4))
    return n>=30 and m<=5 and q<=15 and m<sw


def plots(folder,readers,records):
    path = folder/"plots.pdf"
    pin(path,"2cfbbfaf3ab2542139d7bcd93977c110463ae1442be606290e8c674a20178c19")
    env = {"np":np,"re":re}
    for name,digest,start,end in [
        ("buzz_ffi.py","a093a24473f73f1950d95ffe2c1ca2e110463e66248c729c81bf3c1b7a5c6d09",
         "EARLY =","def zero("),
        ("buzz_ffi_check.py","dd4e75e687b5aefb906da3f92fc7ea2e55b4233e1cb4add4512ce72b10ca8ebb",
         "TICKS =","def recount(")]:
        s = pin(readers/name,digest,True)
        exec(compile(s[s.index(start):s.index(end)],name,"exec"),env)
    both = [{},{}]
    with pymupdf.open(path) as doc, path.open("rb") as stream:
        pdf = pypdf.PdfReader(stream)
        for tag,page in PAGES.items():
            for output,(x,y) in zip(both,[list(env["panel"](doc[page-1]))[1],env["raw"](pdf,page,True)]):
                x = x - (ORIGIN % 86400)
                assert np.isfinite(x+y).all() and (np.diff(x)>0).all()
                if panel_check(x,y,records,tag):
                    output[tag] = x,y
    return both


def interval(e):
    g = TAGS[e.second]
    return e.t0+g,e.t1+g

def floor_on(x,z,v,lo,hi):
    # z = anchor lower ends. On a segment the tightest bound is
    # the maximum of two lines (one decreasing, one increasing).
    assert x[0]<=lo<=hi<=x[-1]
    left = np.maximum.accumulate(z+v*x)
    right = np.maximum.accumulate((z-v*x)[::-1])[::-1]
    low,high = np.maximum(x[:-1],lo),np.minimum(x[1:],hi)
    k = low<=high
    cross = np.clip((left[:-1]-right[1:])/(2*v),low,high)
    return np.max([left[:-1]-v*cross,right[1:]+v*cross],axis=0)[k].min()


def covered(x,z,v,lo,hi,level):
    # Second calculation: do overlapping closed intervals cover the band?
    cursor = lo
    for a,b in sorted((s-(d-level)/v,s+(d-level)/v) for s,d in zip(x,z) if d>=level):
        if a>cursor+1e-8:
            return False
        cursor = max(cursor,b)
        if cursor>=hi-1e-8:
            return True
    return False


def classify(e,data,gap,v,deptherr,timeerr):
    if e.second not in data:
        return "failed_calibration",False
    a,b = interval(e)
    t,z = data[e.second]
    i = t.searchsorted(a-5,"right")-1
    j = t.searchsorted(max(a+5,b))
    if i<0 or j>=len(t):
        return "outside",False
    x = t[i:j+1]-a
    z = z[i:j+1]
    if np.diff(x).max()>gap:
        return "gap",False
    u = b-a
    emax = deptherr+timeerr*v
    radius = v*abs(x[:,None]-x[None,:])
    if (np.max(z[None,:]-emax-radius,axis=1)>np.min(z[None,:]+emax+radius,axis=1)+1e-9).any():
        return "incompatible",False
    if not np.isfinite(e.z) or not max(z-emax-v*abs(x-u))-5<=e.z<=min(z+emax+v*abs(x-u))+5:
        return "depth_mismatch",False

    def check(sign,lo,hi,threshold):
        levels = sign*z-emax
        ok = bool(floor_on(x,levels,v,lo,hi)>=threshold-1e-9)
        assert ok==covered(x,levels,v,lo,hi,threshold)
        return ok

    under = check(1,-5,5,10)
    hold = u<=5 or check(1,5,u,5)
    near = check(-1,-5,5,-5)
    point = check(1,0,0,10)
    assert not (under and near)
    state = "underwater" if under and hold else "near" if near else "unresolved"
    return state,point


def score(events,datasets):
    print("Depth/time allowances (m/s units separately), speed, source, original flag, outcomes, point >=10")
    for d,s in ((5,3),(10,5)):
        claims = []
        for speed in (2,3):
            results = {}
            for name,records,gap in datasets:
                result = [classify(e,records,gap,speed,d,s) for e in events]
                if name=="reader2":
                    assert result==results["plot"]
                    continue
                results[name]=result
                for flag in (False,True):
                    rows = [r for r,e in zip(result,events) if e.gone()==flag]
                    print(d,s,speed,name,flag,dict(sorted(Counter(r[0] for r in rows).items())),
                          sum(r[1] for r in rows))
            for i in range(len(events)):
                assert {r[i][0] for r in results.values()}!={"underwater","near"}
            claims.append({(name,i) for name,rows in results.items() for i,(r,_) in enumerate(rows)
                           if r=="underwater"})
        both = claims[0] & claims[1]
        print("Both caps same source, distinct original unresolved / speed positive",
              *[len({i for _,i in both if events[i].gone()==flag}) for flag in (False,True)])
    print("Two plot readers agree. Interval coverage check passed on all supported classifications.")


def run(data,readers):
    marks = f.read(data/"clall.txt")
    events = [e for e in f.opportunities(marks) if e.day=="241"]
    assert len(events)==6
    print("Six starts. Distinct second trains",len({(e.second,e.t1) for e in events}),
          "speed flags",sum(e.gone() for e in events),
          "shared",sum(e.shared for e in events))
    records = table(data)
    if not calibrate(marks,records,events):
        raise ValueError("minute clock gate failed")
    plot,alt = plots(data,readers,records)
    score(events,[("minute",records,61),("plot",plot,6.1),("reader2",alt,6.1)])


if __name__ == "__main__":
    run(*map(Path,sys.argv[1:]))
