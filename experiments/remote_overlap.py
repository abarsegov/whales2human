"""Sensitivity of #1056 to overlap inside inferred remote listener groups."""
from bisect import bisect_right
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations,pairwise
from math import exp,sqrt
from pathlib import Path
from statistics import mean
import sys

PINS = {
    "remote_shortage.py":"6ebd0ee5aa34e883220f21708a5fb6c9b1c3f464f3d26236dfc87cc9a7e323a3",
    "paired-opening.sha256":"db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a",
}


def reject(rows,trim):
    runs = sorted((t[-1]-trim,t[0]+trim) for t in rows.values() if t[-1]-t[0]>2*trim)
    prev,kept,ends,best = None,0,[],[0]
    for end,start in runs:
        if prev is None or start>=prev:
            prev = end
            kept += 1
        best.append(max(best[-1],1+best[bisect_right(ends,start)]))
        ends.append(end)
    assert kept==best[-1]
    return len(runs)-kept


def screen(api,recs,found):
    flags = {}
    for name,tag,center,width,counts in found:
        rows = {c["row"]:c["times"] for c in recs[name] if api.role(c,center,api.PRIMARY[2])=="own"}
        assert len(rows)==counts["own"]
        pairs = Counter()
        for i,j in combinations(rows,2):
            x,y = rows[i],rows[j]
            lo,hi = max(x[0],y[0]),min(x[-1],y[-1])
            if hi<=lo:
                continue
            pairs["any"] += 1
            if hi-lo<=F(1,10):
                continue
            pairs["long"] += 1
            if min(sum(lo<=s<=hi for s in u) for u in (x,y))<2:
                continue
            if min(b-a for a,b in pairwise(sorted(x+y)))<=F(15,1000):
                continue
            if len(x)==len(y) and max(abs((b-a)-(d-c)) for (a,b),(c,d) in
                                     zip(pairwise(x),pairwise(y)))<=F(2,1000):
                continue
            pairs["separated"] += 1
            print("geometry",tag,i,j,round(float(1000*(hi-lo)),3))
        drop,trim = reject(rows,0),reject(rows,F(1,20))
        assert (drop>0)==bool(pairs["any"]) and (trim>0)==bool(pairs["long"])
        flags[tag] = {k for k,v in pairs.items() if v}
        print("track",tag,counts["own"],counts["cue"],counts["unknown"],pairs["any"],
              pairs["long"],pairs["separated"],drop,trim)
    return flags


def estimate(oc,D):
    if not any(len({x[0] for x in X})>1 for _,X,_ in D):
        return None
    return oc.fit(D,oc.FULL)[0]


def uncertainty(oc,D):
    dates = sorted({d for d,_,_ in D})
    b = estimate(oc,D)
    omit = {key:estimate(oc,[r for r in D if r[0]!=key]) for key in dates}
    valid = {k:x for k,x in omit.items() if x is not None}
    bounds = None
    if b is not None and len(valid)==len(dates) and len(dates)>=2:
        avg = mean(valid.values())
        se = sqrt((len(dates)-1)/len(dates)*sum((x-avg)**2 for x in valid.values()))
        bounds = exp(b-1.96*se),exp(b+1.96*se)
    return b,bounds,valid


def display(values):
    return "NA" if not values else " ".join(f"{v:.6f}" for v in values)


def analyze(api,oc,recs):
    assert len(recs)==33 and sum(map(len,recs.values()))==1184
    rows,dates,unknown,found = api.timelines(oc,recs)
    assert len({x[0] for x in found})==16
    names = {tag:name for name,tag,*_ in found}
    assert len(names)==len(found)
    flags = screen(api,recs,found)
    iv,why,ctx,censor = api.silences(oc,rows,dates,unknown)
    oth,own = api.clocks(oc,ctx)
    rs = oc.risk_sets(iv)
    D = oc.design(iv,rs,oth,own)
    tags = [iv[i]["tag"] for i,_,_ in rs]
    print("tracks",len(found),"intervals",len(iv),"causes",dict(why),dict(censor))
    for (i,R,e),(_,X,pos) in zip(rs,D,strict=True):
        t = iv[i]["tag"]
        assert R[pos]==i
        for j,x in zip(R,X,strict=True):
            assert iv[j]["tag"]==t and iv[j]["L"]>=e
            u = iv[j]["E"]+e
            assert x[0]==int(any(0<=u-h<2*oc.U for h in oth[t]))
    b,bounds,_ = uncertainty(oc,D)
    expected = oc.e_own(D)
    observed = oc.observed(D)
    print("replication",len(D),observed,expected,exp(b),bounds,flush=True)
    assert observed==20 and round(expected,2)==33.03 and round(exp(b),3)==.437
    assert tuple(round(v,3) for v in bounds)==(.230,.832)
    # Use exactly the original random offsets on surviving tracks.
    rotations = oc.rotation_shifts(ctx,oc.ROTATIONS)
    assert len(rotations)==499
    rotated = []
    for rot in rotations:
        oth_rot = {tag:sorted(rot[tag].values()) for tag in ctx}
        draw = oc.design(iv,rs,oth_rot,own)
        rotated.append([X[pos][0] for _,X,pos in draw])
    exposure = [sum(values)/len(rotations) for values in zip(*rotated,strict=True)]
    assert len(exposure)==len(D)
    all_tags = set(tags)|set(names)

    def report(label,keep,full=True):
        data = [r for t,r in zip(tags,D) if t in keep]
        sub = [v for v in iv if v["tag"] in keep]
        again = oc.design(sub,oc.risk_sets(sub),oth,own)
        assert data==again
        O,E = oc.observed(data),oc.e_own(data)
        R = sum(v for v,t in zip(exposure,tags) if t in keep)
        encounters = {dates[k] for k in keep}
        event_dates = {d for d,_,_ in data}
        print("evidence",label,len(keep),len(encounters),len(event_dates),len(data),O,
              display([E,E-O,R]),"floor",len(data)>=100 and R>=30,"coverage",len(encounters)>=3)
        if full:
            beta,ci,drop = uncertainty(oc,data)
            lohi = [exp(min(drop.values())),exp(max(drop.values()))] if drop else []
            print("fit",label,"HR",display([exp(beta)] if beta is not None else []),
                  "JK",display(ci),"deletions",len(drop),display(lohi))
            if drop:
                print("largest_after_drop",label,max(drop,key=drop.get))
        return len(data),O,E,R

    pooled = report("all",all_tags)
    for tag in sorted(all_tags):
        report(tag,{tag},False)
    affected = {names[t] for t in names if "any" in flags[t]}
    for key in ["any","long","separated","file"]:
        bad = {t for t in all_tags if (names[t] in affected if key=="file" else key in flags[t])}
        positive = report(key+"_overlap",bad)
        remaining = report(key+"_remaining",all_tags-bad)
        for total,x,y in zip(pooled,positive,remaining):
            assert abs(total-x-y)<1e-8
        print("shortage_share",key,(positive[2]-positive[1])/(expected-observed))


def run(source,p465,data):
    for name,d in PINS.items():
        if sha256((source/name).read_bytes()).hexdigest()!=d:
            raise ValueError(name)
    sys.path.insert(0,str(source.resolve()))
    import remote_shortage as api
    oc = api.load_t465(p465.resolve())
    analyze(api,oc,api.load(data))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
