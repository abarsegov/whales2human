"""Sensitivity of the #465 IPI reference to #979's doubly credited matches."""
from fractions import Fraction
import hashlib
from itertools import combinations
import math
from pathlib import Path
import random
import runpy
from statistics import median
import sys

A,B = "sw119a","sw119b"
CUT = Fraction(1,10)


def references(values):
    return {tag:median(v) for tag,v in values.items() if len(v)>=10}


def bounds(fixed,options):
    # Entries are (index of conflict, valid IPI). Ignore absent IPI.
    ranked = sorted(options,key=lambda x:(x[1],x[0]))
    examples = []
    for k in range(max(0,10-len(fixed)),len(ranked)+1):
        for picked in (ranked[:k],ranked[len(ranked)-k:]):
            examples.append((median(fixed+[x for i,x in picked]),tuple(sorted(i for i,x in picked))))
    if not examples:
        return []
    return [min(examples),max(examples)]


def tests():
    rng = random.Random(465)
    for count in range(6,13):
        fixed = [Fraction(rng.randrange(5),3) for _ in range(count)]
        for n in range(9):
            x = [(j,Fraction(rng.randrange(6),3)) for j in range(n) if j%5!=3]
            exact = [median(fixed+[v for i,v in subset]) for k in range(len(x)+1)
                     if count+k>=10 for subset in combinations(x,k)]
            got = bounds(fixed,x)
            assert bool(got)==bool(exact)
            if got:
                assert [g[0] for g in got]==[min(exact),max(exact)]
    print("subset tests passed")


def inputs(p465,p979,early):
    checks = {
        p465/"own_cycle.py":"d73c77da9378a46945499b3e4249a9c9f0ff28e1b477ae43cbd198c5f4b0cf47",
        p465/"own-cycle.sha256":"7b07bddcec0cfb7e74529e5b94ae4e814f022725503e0b8a3ee8a38aa284a4c4",
        p979/"own_tag_reply.py":"58b29e2ff3e620d9575bed9127aa7b03d831d6d451f297f8c2369e7351fe0f52"
    }
    for f,h in checks.items():
        if hashlib.sha256(f.read_bytes()).hexdigest()!=h:
            raise ValueError(f.name)
    oc = runpy.run_path(str(p465/"own_cycle.py"))
    own = runpy.run_path(str(p979/"own_tag_reply.py"))
    rows = oc["load"](early,oc["manifest"]())
    tdate = oc["tag_dates"](rows)
    flags = oc["flag_duplicates"](rows,tdate)
    ivs,_,ctx = oc["build"](rows,tdate,flags)
    assert len(ivs)==996  # #465 default exclusions, before #929's alternative censor rule
    tags = own["load_s19a"](early)
    raw = own["build_pair"](tags[A],tags[B],hour=True)
    conflicts = [(a["id"],b["id"]) for a,b,s in raw["matches"] if s=="conflict"]
    assert len(raw["matches"])==69 and len(conflicts)==37
    for tag,k in ((A,0),(B,1)):
        index = {r["line"]:r for r in ctx[tag]["group"]}
        other = {r["id"]:r for r in tags[tag]}
        assert set(index)==set(other)
        assert all(index[i]["focal"]==other[i]["focal"] for i in index)
        assert all(index[m[k]]["focal"]==1 for m in conflicts)
    return oc,rows,flags,ivs,ctx,conflicts


def candidate_sets(ctx,conflicts):
    index = {j:k for k,m in enumerate(conflicts) for j in m}
    keep,choices = {},{}
    for tag in (A,B):
        keep[tag],choices[tag] = [],[]
        for r in ctx[tag]["group"]:
            if r["focal"]!=1 or r["ipi"] is None:
                continue
            if r["line"] in index:
                choices[tag].append((index[r["line"]],r["ipi"]))
            else:
                keep[tag].append(r["ipi"])
        print(tag,"fixed and disputed valid",len(keep[tag]),len(choices[tag]))
    def signatures(state):
        return references({tag:keep[tag]+[v for i,v in choices[tag] if state[i] in (s,"X")]
                           for tag,s in ((A,"A"),(B,"B"))})
    states = {"original":"X"*37,"exclude":"N"*37,"all A":"A"*37,"all B":"B"*37}
    for tag,s,other in ((A,"A","B"),(B,"B","A")):
        for label,(m,indices) in zip(["low","high"],bounds(keep[tag],choices[tag])):
            word = "".join(s if i in indices else other for i in range(37))
            assert signatures(word)[tag]==m
            states[tag+" "+label] = word
    return [(label,state,signatures(state)) for label,state in states.items()]


def score(oc,ivs,flags,ctx,choices,early):
    rs = oc["risk_sets"](ivs)
    other = {k:oc["ends_index"](c["group"]) for k,c in ctx.items()}
    own = {k:sorted(r["end"] for r in c["group"] if r["focal"]==1
                    and r["complete"] and r["line"] not in flags) for k,c in ctx.items()}
    original = oc["design"](ivs,rs,other,own)
    assert len(original)==959
    cases = sorted(set(v["tag"] for v in ivs))
    ref = {k:[r["ipi"] for r in c["group"] if r["focal"]==1 and r["ipi"] is not None]
           for k,c in ctx.items()}
    sig = references(ref)
    comp = {t:[r for r in ctx[t]["group"] if r["focal"]==0 and r["complete"]] for t in cases}
    assert sum(map(len,comp.values()))==2302
    print("119 intervals",[(t,sum(v["tag"]==t for v in ivs)) for t in (A,B)])
    print("all complete on case tags",sum(map(len,comp.values())),
          "without IPI",sum(r["ipi"] is None for rows in comp.values() for r in rows))
    def classify(values,strict=False,floating=False,raw=None):
        def near(t,r):
            if t not in values or r["ipi"] is None:
                return False
            if floating:
                x = float(r["ipi"]) if raw is None else raw[r["line"]]
                return abs(x-values[t])<=.1
            d = abs(r["ipi"]-values[t])
            return d<CUT if strict else d<=CUT
        return {r["line"] for t,rows in comp.items() for r in rows if near(t,r)}
    def design(excluded):
        ends = {t:sorted(r["end"] for r in comp[t] if r["line"] not in excluded) for t in cases}
        new = []
        for (i,group,elapsed),(date,x,pos) in zip(rs,original,strict=True):
            seq = ends[ivs[i]["tag"]]
            z = []
            for j,row in zip(group,x,strict=True):
                t = ivs[j]["E"]+elapsed
                z.append((int(oc["count_in"](seq,t-oc["CUE"],t)>0),)+row[1:])
            new.append((date,z,pos))
        return new
    def hr(D):
        return math.exp(oc["fit_w"](oc["compress"](D))[0])
    baseline = classify(sig)
    assert len(baseline)==805
    refD = design(baseline)
    assert round(hr(refD),3)==.946
    assert design(set())==original
    def check(label,drop):
        alt = design(drop)
        change = sum(x[0]!=y[0] for (_,a,_),(_,b,_) in zip(refD,alt) for x,y in zip(a,b))
        events = sum(a[j][0]!=b[j][0] for (_,a,j),(_,b,_) in zip(refD,alt))
        print(label,"near",len(drop),"changed rows, risk entries, events",len(drop^baseline),
              change,events,"HR",round(hr(alt),8))
    check("inclusive",baseline)
    check("strict",classify(sig,strict=True))
    as_float = references({k:list(map(float,values)) for k,values in ref.items()})
    float_drop = classify(as_float,floating=True)
    print("float excisions coincide with exact boundary",
          (float_drop^baseline)<=(baseline-classify(sig,strict=True)))
    check("float after row median",float_drop)
    import csv
    raw = {}
    with (early/oc["S19A"]).open(encoding="utf-8-sig",newline="") as fh:
        for line,r in enumerate(csv.DictReader(fh),2):
            v = []
            for i in range(1,41):
                try:
                    x = float(r[f"IPI{i}"])
                except (ValueError,TypeError):
                    continue
                if 0<x and x!=65535 and math.isfinite(x):
                    v.append(x)
            if v:
                raw[line] = median(v)
    floating = references({k:[raw[r["line"]] for r in c["group"] if r["focal"]==1
                              and r["ipi"] is not None] for k,c in ctx.items()})
    fully = classify(floating,floating=True,raw=raw)
    assert (fully^baseline)<=(baseline-classify(sig,strict=True))
    check("float from row inputs",fully)
    for label,state,values in choices:
        merged = {k:v for k,v in sig.items() if k not in (A,B)}
        merged.update(values)
        if label=="original":
            assert merged==sig
        removed = classify(merged)
        med = [round(float(values[t]),7) if t in values else None for t in (A,B)]
        apart = abs(values[A]-values[B])>CUT if len(values)==2 else None
        print("assignment",label,state,"median pair",med,"separated",apart)
        print("tag counts",[(t,len(comp[t]),sum(r["line"] in removed for r in comp[t]))
                            for t in (A,B) if t in cases])
        check(label,removed)


if __name__=="__main__":
    tests()
    oc,rows,flags,ivs,ctx,conflicts = inputs(*map(Path,sys.argv[1:]))
    score(oc,ivs,flags,ctx,candidate_sets(ctx,conflicts),Path(sys.argv[3]))
