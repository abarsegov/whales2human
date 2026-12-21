"""Sample-level crosswalk of #1068 J1 and #1056 C3 and no-reuse sensitivity."""
from collections import Counter,defaultdict
from hashlib import sha256
from math import exp
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from join_recovery import modules,times


def import_c3(p1056):
    for f,d in [
        ("remote_shortage_check.py","b879e2d0b52abea16cc07899b1c46d3081e9e456a748532b43cb461fdd3e6c96"),
        ("remote_shortage_posthoc.py","01820520449e5f02d03317c21c3d8642fae75c2641e7f592533b46b9bb8f03e7")]:
        assert sha256((p1056/f).read_bytes()).hexdigest()==d
    import remote_shortage_posthoc as c3
    return c3


def make_lists(j,c3,rs,recs,data):
    assert c3.rs is rs and (j.SPAN_TAIL,c3.WIDEN)==(.5,.05)
    names = sorted(n for n,v in recs.items() if rs.listeners(v))
    assert len(names)==16
    line = 1+sum(map(len,recs.values()))
    out = defaultdict(list)
    totals = Counter()
    for name,y,hz,picks,free,ends,exposure in c3.detected(data,recs,names,c3.loose):
        rows = recs[name]
        assert np.array_equal(picks,j.picks_of(y,hz,times(rows)))
        spans = [(float(r["times"][0]),float(r["times"][-1])) for r in rows]
        centres = [m for m,_ in rs.listeners(rows)]
        raw = j.overlap_groups(picks,rows)
        totals.update(picks=len(picks),groups=len(raw))
        old = j.SPAN_TAIL
        try:
            j.SPAN_TAIL = 0.
            trimmed = j.overlap_groups(picks,rows)
        finally:
            j.SPAN_TAIL = old
        for label,groups in (("J1",raw),("C3",free),("trim",trimmed)):
            for g0 in groups:
                g = list(map(float,g0))
                c = j.as_coda(rs,y,hz,g,name,line)
                line += 1
                m = j.centre_of(rs,c,centres)
                if label=="C3":
                    assert (c3.c3_class(y,hz,g,centres)=="listener-like")==(m is not None)
                if m is None:
                    continue
                sample = tuple(round(t*hz) for t in g)
                assert all(t==k/hz for k,t in zip(sample,g))
                inside = [any(a<=t<=b for a,b in spans) for t in g]
                if label=="trim":
                    assert all(inside)
                if label=="C3":
                    assert all(not any(a-c3.WIDEN<=t<=b+c3.WIDEN for a,b in spans) for t in g)
                if label=="J1":
                    for t,i in zip(g,inside):
                        assert i or any(b<t<=b+old for a,b in spans)
                lag = min((g[0]-float(r["times"][0]) for r in rows if
                           rs.role(r,m,rs.PRIMARY[2])=="cue" and float(r["times"][0])<g[0]),default=10)
                c.update(centre=m,hz=hz,sample=sample,inside=inside,recent=lag<=1,early=lag<=.2)
                out[label].append(c)
    assert totals==dict(picks=7852,groups=184)
    assert len(out["C3"])==25 and len(out["J1"])==18
    assert sum(c["recent"] for c in out["J1"])==9 and sum(c["early"] for c in out["J1"])==4
    print("counts",totals,flush=True)
    return out


def keys(v):
    allkeys = [(c["name"],s) for c in v for s in c["sample"]]
    assert len(allkeys)==len(set(allkeys))
    return set(allkeys)


def cross(A,B):
    shared = keys(A)&keys(B)
    left,right,seen = set(),set(),set()
    for a in A:
        for b in B:
            if a["name"]!=b["name"]:
                continue
            common = sorted(set(a["sample"])&set(b["sample"]))
            if not common:
                continue
            assert a["hz"]==b["hz"]
            assert all(not a["inside"][a["sample"].index(t)] for t in common)
            left.add(a["line"])
            right.add(b["line"])
            seen.update((a["name"],s) for s in common)
            print("share",a["name"],float(a["times"][0]),float(b["times"][0]),
                  "ms",(b["sample"][0]-a["sample"][0])*1000/a["hz"],
                  a["n"],b["n"],len(common),a["centre"],b["centre"],common)
    assert seen==shared
    print("shared",len(left),len(right),len(shared))
    return [x for x in A if x["line"] not in left],[x for x in B if x["line"] not in right]


def score(label,v,j,mw,rs,recs):
    keys(v)
    extra = defaultdict(list)
    for c in v:
        extra[c["name"]].append(c)
    sheets = j.sheets_by(rs,recs,lambda c,m:rs.role(c,m,rs.PRIMARY[2]),extra)
    iv,ctx,D,b,ci = j.fit_all(mw,sheets)
    gain,_ = mw.heldout(D)
    o,e,hr = mw.observed(D),mw.e_own(D),exp(b[0])
    if label in ("base","J1"):
        expected = (321,192,26,25.4250561,1.1143752) if label=="base" else (
            333,200,30,28.9648052,1.1839941)
        assert (len(iv),len(D),o,round(e,7),round(hr,7))==expected
    print("fit",label,len(v),len(iv),len(D),o,e,hr,*ci,gain,"reaches",hr>=1.5,flush=True)

def run(p1068,p737,p1056,data):
    j,rs,mw = modules(p1068,p737,p1056)
    c3 = import_c3(p1056)
    recs = rs.load(data)
    out = make_lists(j,c3,rs,recs,data)
    A,B = out["J1"],out["C3"]
    args = j,mw,rs,recs
    score("base",[],*args)
    score("J1",A,*args)
    a,b = cross(A,B)
    start = [x for x in A if x["inside"][0]]
    tail = [x for x in A if not x["inside"][0]]
    for label,v in [("J1",A),("start",start),("tail",tail),("trim",out["trim"]),("C3",B)]:
        print("membership",label,len(v),len(keys(v)),sum(x["recent"] for x in v),
              sum(x["early"] for x in v),sum(not any(x["inside"]) for x in v))
    for x in A:
        print("J1",x["name"],round(float(x["times"][0]),4),x["n"],sum(x["inside"]),
              int(x["inside"][0]),int(x["recent"]))
    for label,v in [("start",start),("trim",out["trim"]),("C3",B),
                    ("J1-first",A+b),("C3-first",a+B),("neither",a+b)]:
        score(label,v,*args)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
