"""Lower bounds on retracing from S2648R depth extrema. Times are integer microseconds."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from functools import lru_cache
import gzip
import hashlib
import io
from itertools import permutations, product
import math
import subprocess
import sys
from types import ModuleType

import numpy as np


U = 1000000
MIN = 60*U
READER = "063098764438b792a885e80d97248b17b6d993d4"
HEADINGS = "e60893912317978111e5429cc4ac3d3063d895d9"
MARKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
GROUPS = ["sw05_199abc","sw17_182ab","sw17_186ab","sw19_241ab","sw19_255bc","sw19_259ab"]
FAMILIES = {g[5:8]:[g[:8]+letter for letter in g[8:]] for g in GROUPS}
SHORT = "sw05_199a sw05_199b sw05_199c sw17_186a sw19_241b sw19_259b".split()


def blob(pin):
    b = subprocess.check_output(["git","cat-file","blob",pin])
    assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==pin
    return b


@dataclass(eq=False)
class Tag:
    name: str
    time: np.ndarray
    first: np.ndarray
    lo: np.ndarray
    hi: np.ndarray
    valid: np.ndarray
    start_flag: float
    marks: np.ndarray
    bouts: np.ndarray
    begin: np.ndarray
    end: np.ndarray


def verified(path,pin):
    with open(path,"rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==pin


def read(path,listing):
    # Pinned upstream RData parser only. Do not run the file's CLI.
    lib = ModuleType("norway_reader")
    code = blob(READER).decode().split("NO_COMPASS =")[0]
    exec(compile(code,"table.py","exec"),lib.__dict__)
    verified(path,lib.HASH)
    verified(listing,MARKS)
    names = {n for members in FAMILIES.values() for n in members}
    columns = ("Deploy","datetime","sfromtot","Session","UPAS","SON","depth_first","depth_min","depth_max")
    with gzip.open(path,"rb") as f:
        data = lib.frame(f.read(235000000),lib.AT,columns)
    heading = blob(HEADINGS)
    assert hashlib.sha256(heading).hexdigest()=="40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b"
    counts = Counter()
    usable = []
    flagged = []
    for j,r in enumerate(csv.DictReader(io.StringIO(gzip.decompress(heading).decode()))):
        tag,s = data["Deploy"][j],data["Session"][j]
        t = round(data["datetime"][j]*1000)
        flag = data["UPAS"][j] not in ("","None") or data["SON"][j]>0 or not (
            s in ("Baseline","NSF","NSS") or s.startswith("Post"))
        assert (tag,s,flag)==(r["tag"],r["session"],r["sonar"]=="yes")
        assert int(np.datetime64(r["start_utc"],"ms").astype(int))==t//100*100
        counts["minutes"]+=1
        counts["flagged baseline"]+=int(flag and s=="Baseline")
        usable.append(not flag and s=="Baseline" and math.isfinite(data["depth_first"][j]))
        flagged.append(flag)
    assert counts["minutes"]==len(data["Deploy"])==37301 and counts["flagged baseline"]==715
    print("panel checks",sorted(counts.items()))
    lookup = {('"'+n+'"').encode():n for n in names}
    listed = {n:set() for n in names}
    with open(listing,"rb") as f:
        next(f)
        for line in f:
            _,v,key,_ = line.split()
            name = lookup.get(key)
            if name and math.isfinite(float(v)):
                listed[name].add(round(float(v)*U))
    tags = {}
    for name in sorted(names):
        selected = data["Deploy"]==name
        times = data["datetime"][selected]
        if not len(times):
            print("absent",name,"no minute rows, listed click count",len(listed[name]))
            continue
        zero = round(float(np.median(times-data["sfromtot"][selected]))*1000)*1000
        clock = np.rint(times*1000).astype(np.int64)*1000
        assert len(clock) and np.all(np.diff(clock)>0)
        first,lo,hi = (data[key][selected] for key in ("depth_first","depth_min","depth_max"))
        finite = np.isfinite(first)&np.isfinite(lo)&np.isfinite(hi)
        bad = finite&((first<lo)|(first>hi))
        active = np.asarray(usable)[selected]
        first_flag = min((int(x) for x in clock[np.asarray(flagged)[selected]]),default=math.inf)
        clicks = np.array(sorted(listed[name]),dtype=np.int64)+zero
        assert len(clicks)>0
        gaps = np.diff(clicks)
        cuts = np.flatnonzero(gaps>=200000)+1
        starts,stops = np.r_[0,cuts],np.r_[cuts,len(clicks)]
        begin = np.repeat(starts,stops-starts)
        end = np.repeat(stops,stops-starts)
        tags[name] = Tag(name,clock,first,lo,hi,active,first_flag,clicks,
                         np.r_[0,np.cumsum(gaps>=480*U)],begin,end)
        print("tag",name,"minutes good clicks missing inconsistent irregular",len(clock),
              int(active.sum()),len(clicks),int(sum(~finite)),int(sum(bad)),int(sum(abs(np.diff(clock)-MIN)>1000)))
    assert names-set(tags)=={"sw19_241b"}
    return tags


def continuous(tag,i,j):
    return (0<=i<=j<len(tag.time) and tag.valid[i:j+1].all() and
            (np.abs(np.diff(tag.time[i:j+1])-MIN)<=1000).all())


@lru_cache(None)
def context(tag,t):
    left,j = tag.marks.searchsorted([t-MIN,t],side="right")
    if not left or t-MIN-tag.marks[left-1]>5*U or t-tag.marks[j-1]>5*U:
        return None
    raw = tag.marks[left:j]-t
    n = int(np.sum(np.minimum(tag.end[left:j],j)-tag.begin[left:j]<6))
    # Independent causal mask computed using only the prefix through t.
    v = tag.marks[max(0,left-5):j]
    rapid = np.zeros(len(v),bool)
    if len(v)>=6:
        m = np.flatnonzero((np.lib.stride_tricks.sliding_window_view(np.diff(v),5)<200000).all(axis=1))
        rapid[m[:,None]+np.arange(6)]=True
    assert n==int(np.sum((v>t-MIN)&~rapid))
    return int(tag.bouts[j-1]),n,raw


def feature(tag,index,issue,span,keep):
    if not continuous(tag,index-span,index) or min(tag.first[index-1:index+1])<100:
        return None
    c = context(tag,issue)
    if c is None:
        return None
    bout,n,raw = c
    return bout,len(raw) if keep else n,tag.first[index],tag.first[index]-tag.first[index-1],raw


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


def path(a):
    changes = [y-x for x,y in zip(a,a[1:])]
    return min(sum(max(g,0) for g in changes),sum(max(-g,0) for g in changes))


def bound(z,lows,highs):
    if not all(np.isfinite([x,m,h]).all() and m<=x<=h for x,m,h in zip(z[:3],lows,highs,strict=True)):
        return None
    total = sum(h-m+min(abs(x-m)+abs(h-y),abs(x-h)+abs(m-y))
                for x,y,m,h in zip(z[:-1],z[1:],lows,highs,strict=True))
    grid = path(z)
    lower = (total-abs(z[-1]-z[0]))/2
    check = []
    for bits in product((0,1),repeat=3):
        points = [z[0]]
        for j,k in enumerate(bits):
            pair = (lows[j],highs[j])
            points.extend([pair[k],pair[1-k],z[j+1]])
        check.append(path(points))
    assert abs(lower-min(check))<1e-8 and lower>=grid-1e-8
    return np.array([grid,lower,lower-grid])


@lru_cache(None)
def outcome(b,j):
    segments = []
    for i in (j-6,j-3,j):
        values = bound(b.first[i:i+4],b.lo[i:i+3],b.hi[i:i+3])
        if values is None:
            return None
        segments.append(values)
    return np.stack(segments,axis=1)


def matched(tags,shift=0,keep=False):
    panel = []
    stats = Counter()
    for group,names in FAMILIES.items():
        if not all(k in tags for k in names):
            assert group=="241" and len(names)==2
            continue
        cutoff = min(tags[k].start_flag for k in names)
        for x,y in permutations(names,2):
            a,b = tags[x],tags[y]
            pool = []
            for j in range(6,len(b.time)):
                t = int(b.time[j])
                u = t-shift*U
                i = int(a.time.searchsorted(u,side="right"))-1
                if i<1 or u-a.time[i]>=MIN:
                    continue
                af = feature(a,i,u,1,keep)
                if af is None:
                    continue
                bf = feature(b,j,t,6,keep)
                if bf is None:
                    continue
                if copied(af[-1],bf[-1]):
                    stats["copy"]+=1
                    continue
                item = dict(time=t,a=af,b=bf,j=j)
                stats["eligible"]+=1
                pool = [p for p in pool if t-p["time"]<=900*U]
                pos = next((p for p in range(len(pool)-1,-1,-1)
                            if t-pool[p]["time"]>=180*U and compatible(pool[p],item)),None)
                if pos is None:
                    pool.append(item)
                    continue
                previous = pool.pop(pos)
                stats["matched"]+=1
                high,low = sorted([previous,item],key=lambda p:-p["a"][1])
                ix,iy = high["j"],low["j"]
                if not all(continuous(b,q,q+3) for q in (ix,iy)):
                    stats["lost"]+=1
                    continue
                v,w = outcome(b,ix),outcome(b,iy)
                if v is None or w is None:
                    stats["lost bounds"]+=1
                    continue
                stats["complete"]+=1
                panel.append(dict(group=group,a=x,b=y,hi=ix,lo=iy,pre=b.time[j+3]<cutoff,
                                  full=x not in SHORT and y not in SHORT,v=v,w=w))
    print("counts",shift,keep,sorted(stats.items()))
    assert stats["matched"]==stats["complete"]+stats["lost"]+stats["lost bounds"]
    return panel


def fmt(vals):
    return " ".join(f"{x:.6f}" for x in np.atleast_1d(vals))


def delta(array):
    return array[...,2]-array[...,1]


def report(panel,label):
    groups = defaultdict(list)
    for r in panel:
        groups[r["group"]].append(r["v"]-r["w"])
    counts = [(g,len(groups[g])) for g in sorted(groups)]
    supported = sum(k>=10 for g,k in counts)>=3
    print("sample",label,len(panel),counts,"support",supported)
    if not groups:
        return False,float("nan")
    by = np.array([np.mean(groups[g],axis=0) for g,k in counts])
    avg = np.mean(by,axis=0)
    np.testing.assert_allclose(avg[1]-avg[0],avg[2],atol=1e-8,rtol=0)
    scores = delta(avg)
    print("change",label,"grid minimum extra",fmt(scores))
    if label!="main":
        return supported,scores[2]
    for k,z in zip(("grid","minimum","extra"),avg,strict=True):
        print("earlier concurrent following",k,fmt(z))
    for (g,n),z in zip(counts,by,strict=True):
        print("group",g,n,"grid minimum extra",fmt(delta(z)))
    omit = [np.mean(delta(np.delete(by,j,axis=0))[:,2]) for j in range(len(by)) if len(by)>1]
    print("omit group in sorted order",fmt(omit))
    for side in ("v","w"):
        zero = [r[side] for r in panel if abs(r[side][0,2])<1e-8]
        print("high" if side=="v" else "low","following grid zero",len(zero),
              "minimum at least 1m",sum(q[1,2]>=1 for q in zero))
    for r in sorted(panel,key=lambda r:-abs(delta(r["v"]-r["w"])[2]))[:3]:
        print("large change A B high low minute indices",r["a"],r["b"],r["hi"],r["lo"],
              fmt(delta(r["v"]-r["w"])))
    plausible = bool(supported and scores[2]>=1 and scores[1]>0 and
                     avg[2,2]>max(avg[2,:2]) and omit and min(omit)>0)
    return plausible,scores[2]


def main(archive,listing):
    assert __debug__
    np.testing.assert_allclose(bound([0,1,2,3],[0,1,2],[1,2,3]),[0,0,0])
    np.testing.assert_allclose(bound([5,5,5,5],[3,5,5],[7,5,5]),[0,4,4])
    np.testing.assert_allclose(bound([0,4,8,12],[0,4,8],[2,6,10]),[0,0,0])
    assert bound([5,5,5,5],[7,5,5],[8,5,5]) is None
    tags = read(archive,listing)
    panel = matched(tags)
    primary,v = report(panel,"main")
    support,early = report([r for r in panel if r["pre"]],"pre")
    report([r for r in panel if r["full"]],"without-short")
    report(matched(tags,keep=True),"all-marks")
    shifted = {s:report(matched(tags,s),str(s))[1] for s in (-300,-60,60,300)}
    check = shifted[-60]>0 and shifted[60]>0 and v>shifted[-300] and v>shifted[300]
    print("main criteria, pre-exposure, shifts, all",primary,bool(support and early>0),
          bool(check),bool(primary and support and early>0 and check))


if __name__=="__main__":
    main(*sys.argv[1:])
