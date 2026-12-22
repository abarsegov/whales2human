"""Search shared peak times across a possible 078c time jump. No source rows printed."""
from collections import Counter
from decimal import Decimal
from hashlib import file_digest
from math import ceil
from pathlib import Path
import sys

import numpy as np

U = 1000000
MINUTE = 60*U
HALF = 3000
WIDTH = 2*HALF
BREAK = 16346250000+2466840000
NOMINAL = dict(a=0,b=1224220000,c=2466840000,d=3053390000)
PAIRS = ("ac","bc","ad","bd")


def load(path):
    with path.open("rb") as f:
        assert file_digest(f,"sha256").hexdigest()=="266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
    rows = {"sw15_078"+k:[] for k in NOMINAL}
    with path.open() as f:
        next(f)
        for line in f:
            _,s,tag,_ = line.split()
            tag = tag.strip('"')
            if tag in rows:
                t = Decimal(s)*U
                # Round once to a microsecond before subtracting tag times.
                rows[tag].append(round(t))
    out = {}
    for tag,v in rows.items():
        key = tag[-1]
        ts = np.unique(np.array(v,dtype=np.int64))
        g = np.diff(ts)
        ok = (np.r_[U,g]>U//5)&(np.r_[g,U]>U//5)
        t = ts[ok]+NOMINAL[key]
        out[key] = t[t>BREAK] if key in "cd" else t
        assert len(out[key]) and np.all(np.diff(out[key])>U//5)
    return out


def differences(x,y,lo,hi):
    # A fixed 6 ms band can contain only one match per click because
    # the within-stream separation of usual clicks exceeds 200 ms.
    z = (x[:,None]-y).ravel()
    return np.sort(z[(z>=lo)&(z<=hi)])


def check_max(d):
    start = best = 0
    for j,v in enumerate(d):
        while v-d[start]>WIDTH:
            start += 1
        best = max(best,j-start+1)
    return best


def unite(intervals):
    merged = []
    for a,b in sorted(intervals):
        if merged and a<=merged[-1][1]:
            merged[-1] = merged[-1][0],max(merged[-1][1],b)
        else:
            merged.append((a,b))
    return merged


def bands(d,k,verify=False):
    # Complete set of centre positions for which >= k residuals
    # lie within +/- 3ms. Include both endpoints of every interval.
    if len(d)==0:
        return 0,[]
    n = int(np.max(np.searchsorted(d,d+WIDTH,side="right")-np.arange(len(d))))
    if verify:
        assert n==check_max(d)
    if n<k:
        return n,[]
    where = np.flatnonzero(d[k-1:]-d[:len(d)-k+1]<=WIDTH)
    out = unite([(int(d[i+k-1])-HALF,int(d[i])+HALF) for i in where])
    assert all(a<=b for a,b in out)
    return n,out


def repeated(windows):
    possible = []
    pairs = 0
    for i,candidates in windows.items():
        for j,refs in windows.items():
            if j<i+3:
                continue
            valid = False
            for a,b in candidates:
                for c,d in refs:
                    if a<=d+50000 and c<=b+50000:
                        possible += [(max(a,c-50000),min(b,d+50000)),
                                     (max(c,a-50000),min(d,b+50000))]
                        valid = True
            pairs += valid
    return pairs,unite(possible)


def tests():
    d = np.array([0,10,WIDTH,WIDTH*2],dtype=np.int64)
    assert bands(d,3,True)==(3,[(HALF,HALF)])
    assert bands(d,4,True)==(3,[])
    assert repeated({0:[(12,14)],2:[(12,14)]})==(0,[])
    assert repeated({0:[(12,14)],3:[(50014,50020)]})==(1,[(14,14),(50014,50014)])
    rng = np.random.default_rng(429)
    y = rng.integers(390000,750000,size=70).cumsum()
    x = y[::2]+13*U+rng.integers(-1000,1001,size=35)
    n,segments = bands(differences(x,y,9*U,17*U),35,True)
    assert n==35 and any(a<=13*U<=b for a,b in segments)
    assert not len(differences(y,x+80*U,9*U,17*U))
    print("synthetic",n,"of",len(y),flush=True)


def planted(x,y,rng):
    chosen = np.sort(rng.choice(y,size=20,replace=False))+13*U
    injected = chosen+rng.integers(-1000,1001,len(chosen))
    left = np.searchsorted(injected,x-210000)
    right = np.searchsorted(injected,x+210000,side="right")
    combined = np.sort(np.r_[x[left==right],injected])
    assert np.all(np.diff(combined)>WIDTH)
    z = differences(combined,y,9*U,17*U)
    n,segs = bands(z,19,True)
    return n>=19 and any(a<=13*U<=b for a,b in segs)


def search(streams,pair,lo,hi,rng=None,verify=False):
    x,y = (streams[k] for k in pair)
    lo,hi = lo*U,hi*U
    windows = {}
    top = 0
    frac = 0.
    count = Counter()
    for idx in np.unique((y-BREAK)//MINUTE):
        time = BREAK+int(idx)*MINUTE
        a,b = np.searchsorted(y,[time,time+MINUTE])
        if b-a<30:
            continue
        i,j = np.searchsorted(x,[time+lo,time+MINUTE+hi])
        if j-i<30:
            continue
        yy,xx = y[a:b],x[i:j]
        count["blocks"] += 1
        diffs = differences(xx,yy,lo,hi)
        n,good = bands(diffs,max(15,ceil(len(yy)/5)),verify)
        assert n<=min(len(xx),len(yy))
        top = max(top,n)
        frac = max(frac,n/len(yy))
        if good:
            windows[int(idx)] = good
        if rng is not None and len(yy)>=60:
            count["plants"] += 1
            count["detected"] += int(planted(xx,yy,rng))
    pairs,possible = repeated(windows)
    count.update(best=top,qualifying=len(windows),separated=pairs)
    return count,frac,possible

def run(path):
    tests()
    streams = load(path)
    rng = np.random.default_rng(780315)
    proposed = []
    for label,group,lo,hi in [("reference",["cd"],-4,4),("primary",PAIRS,9,17),
                              ("expanded",PAIRS,7,19)]:
        for pair in group:
            out,share,intervals = search(streams,pair,lo,hi,rng if label=="primary" else None,True)
            span = (intervals[-1][1]-intervals[0][0])/U if intervals else None
            print("score",label,pair,dict(out),"fraction",round(share,6),"span",span,flush=True)
            if label=="primary":
                proposed.extend(intervals)
    wrong = Counter()
    for k in [j*60 for j in range(-20,21) if j]:
        for pair in PAIRS:
            out,share,bands0 = search(streams,pair,9+k,17+k)
            wrong.update(scans=1,blocks=out["blocks"],qualifying=out["qualifying"],
                         repeats=int(bool(bands0)))
            wrong["best"] = max(wrong["best"],out["best"])
    assert wrong["scans"]==160
    print("wrong",dict(wrong))
    intervals = unite(proposed)
    width = (intervals[-1][1]-intervals[0][0])/U if intervals else None
    print("candidate",bool(intervals) and width<=.10 and wrong["repeats"]==0,
          "span",width,"clusters",len(intervals),flush=True)


if __name__=="__main__":
    run(Path(sys.argv[1]))
