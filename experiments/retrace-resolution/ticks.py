"""Pressure-grid refinement for paired busy and quiet minutes in S429C and S06."""
from collections import Counter
import csv
from dataclasses import dataclass
import hashlib
import io
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.io import loadmat


U = 1000000
STEP = U//10
CONFIG = {
    "sw14_119a":(0,697,33363), "sw14_119b":(1870.17,0,31572),
    "sw15_061b":(0,0,26738), "sw15_061c":(3833.84,0,21743),
    "sw15_078a":(0,0,35538), "sw15_078b":(1224.22,642,18930),
    "sw15_090a":(0,0,36851), "sw15_090b":(1449.72,0,32423),
    "sw15_091a":(0,0,31504), "sw15_091b":(2011.47,5373,29500)}
PAIRS = list(zip(list(CONFIG)[::2],list(CONFIG)[1::2]))
PINS = "e1fe00797d6586b84b9ebc4ae7cebe6d30336505"
FAULT = "3b11840e853254cbca8036b6659231f5b099ae73"


def blob(key):
    raw = subprocess.check_output(["git","cat-file","blob",key])
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==key
    return raw.decode("utf8")


def verify(path,pin):
    with open(path,"rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==pin


@dataclass
class Track:
    ticks: np.ndarray
    times: np.ndarray
    depth: np.ndarray
    bout: np.ndarray
    first: np.ndarray
    last: np.ndarray


def read(listing,*folders):
    pins = {k:v for v,k in (s.split() for s in blob(PINS).splitlines())}
    assert len(pins)==11
    verify(listing,pins["clall.txt"])
    bad = list(csv.DictReader(io.StringIO(blob(FAULT))))
    seen = {k:set() for k in CONFIG}
    keys = {('"'+k+'"').encode():k for k in CONFIG}
    with open(listing,"rb") as f:
        next(f)
        for line in f:
            _, value, name, _ = line.split()
            tag = keys.get(name)
            if tag is None:
                continue
            offset,on,off = CONFIG[tag]
            t = round(float(value)*U)
            if on*U <= t <= off*U:
                seen[tag].add(t+round(offset*U))
    tags = {}
    for tag,(offset,on,off) in CONFIG.items():
        file = tag+"prh10.mat"
        path = next(Path(d)/file for d in folders if (Path(d)/file).is_file())
        verify(path,pins["S06/"+file])
        mat = loadmat(path,variable_names=["p","fs"])
        assert mat["fs"].item()==10
        p = mat["p"].ravel().astype(float)
        time = np.arange(len(p),dtype=np.int64)*STEP
        ok = np.isfinite(p) & (time>=(on+30)*U) & (time<(off-30)*U)
        for rec in bad:
            if rec["tag"] == tag:
                lo,hi = (round(float(rec[k])*U) for k in ("start_s","end_s"))
                ok &= (time<lo-U) | (time>hi+U)
        if tag=="sw15_091a":
            time[time>=6432*U] += 11230000
        times = time[ok]+round(offset*U)
        assert min(np.diff(times))>=STEP
        ticks = np.array(sorted(seen[tag]),dtype=np.int64)
        gap = np.diff(ticks)
        bout = np.r_[0,np.cumsum(gap>=480*U)]
        cut = np.flatnonzero(gap>=200000)+1
        # Store starts and stops of short-gap runs. Clip the final run at each issue.
        starts = np.r_[0,cut]
        ends = np.r_[cut,len(ticks)]
        first = np.repeat(starts,ends-starts)
        last = np.repeat(ends,ends-starts)
        tags[tag] = Track(ticks,times,p[ok],bout,first,last)
    return tags


def pressure(q,start,end):
    j,k = q.times.searchsorted([start,end],side="right")-1
    if j<0 or k<j or start-q.times[j]>STEP or end-q.times[k]>STEP:
        return None
    if (k-j)*STEP != end-start or q.times[k]-q.times[j] != end-start:
        return None
    return int(j),int(k)


def features(q,t,span):
    earlier = t-60*U
    left,end = q.ticks.searchsorted([earlier,t],side="right")
    if not left or earlier-q.ticks[left-1]>5*U or t-q.ticks[end-1]>5*U:
        return "marks",None
    side = pressure(q,t-span*U,t)
    if side is None:
        return "prior pressure",None
    idx = side[1]
    start,stop = q.depth[idx-600],q.depth[idx]
    if min(start,stop)<100:
        return "shallow",None
    raw = q.ticks[left:end]-t
    counts = int(np.sum(np.minimum(end,q.last[left:end])-q.first[left:end]<6))
    # Independent one-pass calculation on a past prefix with one run of context.
    times = q.ticks[max(0,left-5):end]
    rapid = np.zeros(len(times),bool)
    if len(times)>=6:
        starts = np.flatnonzero(np.all(np.lib.stride_tricks.sliding_window_view(np.diff(times),5)<200000,axis=1))
        rapid[starts[:,None]+np.arange(6)] = True
    assert counts==sum((times>earlier)&~rapid)
    return "ok", (int(q.bout[end-1]),counts,float(stop),float(stop-start),idx,raw)


def copied(r,s):
    if min(len(r),len(s))<5:
        return False
    i,j = np.nonzero(np.abs(r[:-4,None]-s[None,:-4])<=2500000)
    x = np.lib.stride_tricks.sliding_window_view(np.diff(r),4)
    y = np.lib.stride_tricks.sliding_window_view(np.diff(s),4)
    return bool(np.any(np.all(np.abs(x[i]-y[j])<=2000,axis=1)))


def compatible(old,new):
    for k in ("a","b"):
        i,x,z,d = old[k][:4]
        j,y,w,e = new[k][:4]
        if i!=j or abs(z-w)>100 or abs(d-e)>30:
            return False
        if k=="a" and abs(x-y)<10 or k=="b" and abs(x-y)>20:
            return False
    return True


def minutes(q,r):
    t = r["time"]
    span = pressure(q,t-120*U,t+60*U)
    if span is None:
        return None
    lo,hi = span
    assert lo+1200==r["b"][4] and hi-lo==1800
    out = q.depth[lo:hi+1:10]
    smooth = None
    if lo>=9 and q.times[lo]-q.times[lo-9]==9*STEP:
        smooth = np.median(q.depth[lo-9:hi+1].reshape(181,10),axis=1)
    return out,smooth


def match(tags,shift):
    cases = []
    flow = Counter()
    for pair in PAIRS:
        for a,b in (pair,pair[::-1]):
            A,B = tags[a],tags[b]
            pending = {}
            start = (int(B.ticks[0])+120*U-1)//(120*U)
            for index in range(start,int(B.ticks[-1])//(120*U)+1):
                t = index*120*U
                err, xb = features(B,t,120)
                if err!="ok":
                    flow["B "+err]+=1
                    continue
                err, xa = features(A,t-shift*U,60)
                if err!="ok":
                    flow["A "+err]+=1
                    continue
                if copied(xa[-1],xb[-1]):
                    flow["copy"]+=1
                    continue
                issue = dict(time=t,a=xa,b=xb)
                flow["eligible"]+=1
                for other in range(t-120*U,t-901*U,-120*U):
                    if other in pending and compatible(pending[other],issue):
                        partner = pending.pop(other)
                        high,low = sorted((partner,issue),key=lambda q:-q["a"][1])
                        x,y = minutes(B,high),minutes(B,low)
                        if x is None or y is None:
                            flow["incomplete"]+=1
                        else:
                            day = b[-4:-1]
                            cases.append(dict(day=day,block=day if day!="091" else "090",b=b,
                                              hi=high["time"]//U,lo=low["time"]//U,x=x,y=y))
                            flow["matched"]+=1
                        break
                else:
                    pending[t] = issue
            flow["unused"]+=len(pending)
    assert flow["eligible"]==2*(flow["matched"]+flow["incomplete"])+flow["unused"]
    unique = [(r["b"],r[k]) for r in cases for k in ("hi","lo")]
    assert len(set(unique))==len(unique)
    print("flow",shift,*[f"{k.replace(' ','_')}={v}" for k,v in sorted(flow.items())])
    return cases

def retrace(levels,grid):
    values = levels[np.array([0,60,120])[:,None]+np.array(grid)]
    moves = np.diff(values,axis=1)
    r = np.minimum(moves.clip(min=0).sum(axis=1),(-moves).clip(min=0).sum(axis=1))
    chk = (np.abs(moves).sum(axis=1)-abs(values[:,0]-values[:,-1]))/2
    np.testing.assert_allclose(r,chk,rtol=0,atol=1e-9)
    return r


def components(raw):
    curves = np.stack([retrace(raw,np.arange(0,61,k)) for k in (20,10,5,1)])
    assert np.min(np.diff(curves,axis=0)) >= -1e-9
    return np.vstack([curves,curves[2]-curves[0]])


def delta(x):
    return x[...,2]-x[...,1]


def fmt(x):
    return " ".join(f"{v:.6f}" for v in np.atleast_1d(x))


def group(cases,values):
    days = sorted({c["day"] for c in cases})
    by_day = {d:np.mean([v for c,v in zip(cases,values,strict=True) if c["day"]==d],axis=0)
              for d in days}
    return by_day,np.mean(list(by_day.values()),axis=0)


def report(label,cases,smooth=False):
    k = int(smooth)
    cases = [c for c in cases if c["x"][k] is not None and c["y"][k] is not None]
    counts = Counter(r["block"] for r in cases)
    supported = sum(v>=10 for v in counts.values())>=3
    print("panel",label,len(cases),sorted(counts.items()),"support",supported)
    if not cases:
        return False,np.nan
    x = np.array([components(r["x"][k]) for r in cases])
    y = np.array([components(r["y"][k]) for r in cases])
    diff = x-y
    daily,avg = group(cases,diff)
    primary = delta(avg[-1])
    assert abs(primary-delta(avg[2])+delta(avg[0]))<=1e-9
    print("20 10 5 1 hidden next-current",fmt(delta(avg)))
    if label!="main":
        return supported,primary
    print("high-low before current next")
    for step,vec in zip(("20","10","5","1","hidden"),avg):
        print(step,fmt(vec))
    for d in daily:
        print("date",d,sum(c["day"]==d for c in cases),fmt(delta(daily[d])))
    blocks = {b:np.mean([delta(v[-1]) for d,v in daily.items() if ("090" if d=="091" else d)==b])
              for b in sorted(counts)}
    equal = np.mean(list(blocks.values()))
    omissions = [np.mean([delta(v[-1]) for d,v in daily.items() if ("090" if d=="091" else d)!=b])
                 for b in blocks if len(blocks)>1]
    print("equal blocks",fmt(equal),"drop each block in sorted order",fmt(omissions))
    for side,view in (("busy",x),("quiet",y)):
        empty = view[:,0,:] < 1e-9
        found = empty & (view[:,2,:]>=1-1e-9)
        print(side,"zero on 20s, at least 1m on 5s within those",empty.sum(axis=0).tolist(),found.sum(axis=0).tolist())
    for idx in (np.argmin(delta(diff[:,-1,:])),np.argmax(delta(diff[:,-1,:]))):
        c = cases[idx]
        print("extreme B, high t, low t, fine-minus-coarse contrast",c["b"],c["hi"],c["lo"],fmt(diff[idx,-1]))
    phase = []
    for offset in range(-9,10):
        grid = [0,20+offset,40+offset,60]
        values = [delta(retrace(c["x"][0],grid)-retrace(c["y"][0],grid)) for c in cases]
        phase.append(group(cases,values)[1])
    assert abs(phase[9]-delta(avg[0]))<=1e-9
    print("phase -9 to +9",fmt(phase))
    print("phase min max #positive",fmt([min(phase),max(phase)]),int(sum(z>0 for z in phase)))
    passed = (supported and primary>=1 and bool(omissions) and min(omissions)>0
              and equal>0 and avg[-1,2]>max(avg[-1,:2]) and delta(avg[2])>0)
    return bool(passed),primary


def main(listing,*folders):
    assert __debug__
    tags = read(listing,*folders)
    nominal = match(tags,0)
    passed,primary = report("main",nominal)
    ss,smoothed = report("trailing",nominal,True)
    follow = {d:report(str(d),match(tags,d)) for d in (-300,-60,60,300)}
    coverage = sum(v>=10 for v in Counter(c["block"] for c in nominal).values())>=3
    clock = (min(follow[d][1] for d in (-60,60))>0 and
             primary>max(follow[d][1] for d in (-300,300)))
    sufficient = coverage and ss and all(ok for ok,val in follow.values())
    print("coverage, main, smoothed positive, shifts, overall",sufficient,passed,bool(smoothed>0),
          bool(clock),bool(sufficient and passed and smoothed>0 and clock))


if __name__=="__main__":
    main(*sys.argv[1:])
