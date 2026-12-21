"""Check within-sheet repeated acoustic timing evidence among remote listener overlaps."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import exp
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from remote_overlap import PINS,uncertainty

M = F(1,1000)


def match(x,y):
    i = j = 0
    pairs = []
    while i<len(x) and j<len(y):
        dt = x[i]-y[j]
        if dt < -5*M:
            i += 1
        elif dt > 5*M:
            j += 1
        else:
            pairs.append((i,j))
            i += 1
            j += 1
    prev = [0]*(len(y)+1)
    for p in x:
        row = [0]
        for k,q in enumerate(y):
            row.append(max(prev[k+1],row[-1],prev[k]+int(abs(p-q)<=5*M)))
        prev = row
    assert len(pairs)==prev[-1]
    return pairs


def classify(x,y):
    ok = min(x[-1],y[-1])>max(x[0],y[0])
    if not ok:
        return "disjoint",[],None
    pairs = match(x,y)
    dist = max(abs(t-u) for t,u in zip(x,y)) if len(x)==len(y) and len(x)>=4 else None
    if x==y:
        label = "exact"
    elif dist is not None and dist<=5*M:
        label = "near"
    elif len(pairs)>=4 and 5*len(pairs)>=4*min(len(x),len(y)):
        label = "partial"
    else:
        label = "other"
    return label,pairs,dist


def locate(signal,rate,t):
    a = round(float(t)*rate)
    lo,hi = a-round(.002*rate),a+round(.004*rate)
    if not 0<=lo<=hi<len(signal):
        return None
    return int(lo+np.argmax(abs(signal[lo:hi+1])))


def inspect(api,folder,recs):
    evidence = {}
    all_pairs,related,shifted = Counter(),Counter(),Counter()
    for name,records in recs.items():
        pending = []
        for a,b in combinations(sorted(records,key=lambda c:c["row"]),2):
            x,y = a["times"],b["times"]
            label,pairs,dist = classify(x,y)
            if label=="disjoint":
                continue
            all_pairs[label] += 1
            if dist is not None:
                for n in (2,5,10):
                    all_pairs["full"+str(n)] += int(dist<=n*M)
            key = name,a["row"],b["row"]
            evidence[key] = (label,False)
            for k in [-25,25]:
                result = classify(x,[t+k*M for t in y])[0]
                if result in ("exact","near","partial"):
                    shifted[k,result] += 1
            if label!="other":
                pending.append((key,x,y,pairs,label))
        if not pending:
            continue
        signal,rate = api.prep(folder/"Remote"/(name+".WAV"))
        for key,x,y,pairs,label in pending:
            matched = [(locate(signal,rate,x[i]),locate(signal,rate,y[j])) for i,j in pairs]
            same = all(u is not None and v is not None and abs(u-v)*5000<=rate for u,v in matched)
            evidence[key] = label,same
            related[label,same] += 1
            print("related",*key,label,len(x),len(y),len(pairs),"line_gap",key[2]-key[1],
                  "max_ms",float(max(abs(x[i]-y[j]) for i,j in pairs)*1000),"peaks",same)
    print("pairs",dict(all_pairs),"same_peaks",dict(related),"controls",dict(shifted))
    return evidence


def summarize(api,records,evidence):
    seen = defaultdict(Counter)
    unique = defaultdict(set)
    with_conflicts = Counter()
    for name,rows in records.items():
        mu = api.listeners(rows)
        for center,_ in mu:
            roles = {r["row"]:api.role(r,center,api.PRIMARY[2]) for r in rows}
            active = set()
            for key,(label,same) in evidence.items():
                group,i,j = key
                if group!=name:
                    continue
                design = sorted([roles[i],roles[j]])
                if design==["own","own"]:
                    title = "own"
                elif design==["cue","own"]:
                    title = "cross"
                else:
                    continue
                active.add(title)
                unique[title].add(key)
                seen[title][label] += 1
                if label in ("exact","near") and same:
                    seen[title]["full_peak"] += 1
            with_conflicts.update(active)
    for title in ("own","cross"):
        print("intersection",title,"groups",with_conflicts[title],"unique",len(unique[title]),
              dict(seen[title]))


def dedup(recs,last):
    out = {}
    for name,rows in recs.items():
        kept = {}
        for r in sorted(rows,key=lambda c:c["row"],reverse=last):
            kept.setdefault(tuple(r["times"]),r)
        out[name] = sorted(kept.values(),key=lambda c:(c["times"][0],c["row"]))
    return out


def evaluate(api,oc,recs):
    rows,dates,unknown,found = api.timelines(oc,recs)
    iv,_,ctx,_ = api.silences(oc,rows,dates,unknown)
    oth,own = api.clocks(oc,ctx)
    D = oc.design(iv,oc.risk_sets(iv),oth,own)
    b,limits,_ = uncertainty(oc,D)
    count = sum(any(min(u["times"][-1],v["times"][-1])>max(u["times"][0],v["times"][0])
                    for u,v in combinations([r for r in recs[name]
                        if api.role(r,center,api.PRIMARY[2])=="own"],2))
                for name,_,center,_,_ in found)
    print("cohort calls/listeners/overlap/events/O/E/HR/interval",sum(map(len,recs.values())),
          len(found),count,len(D),oc.observed(D),oc.e_own(D),exp(b) if b is not None else None,limits)
    return D


def run(source,p465,data):
    for name,d in PINS.items():
        if sha256((source/name).read_bytes()).hexdigest()!=d:
            raise ValueError(name)
    sys.path.insert(0,str(source.resolve()))
    import remote_shortage as api
    oc = api.load_t465(p465.resolve())
    recs = api.load(data)
    assert sum(map(len,recs.values()))==1184
    evidence = inspect(api,data,recs)
    summarize(api,recs,evidence)
    D = evaluate(api,oc,recs)
    assert len(D)==192 and oc.observed(D)==20
    first,last = dedup(recs,False),dedup(recs,True)
    n = sum(len(recs[t])-len(first[t]) for t in recs)
    print("exact removals",n)
    if n:
        for t in first:
            assert sorted(r["times"] for r in first[t])==sorted(r["times"] for r in last[t])
        print("identical designs",evaluate(api,oc,first)==evaluate(api,oc,last))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
