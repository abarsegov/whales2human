"""Audit the two timing conventions on the S06 subset of T-1362 / T-1384."""
from collections import Counter
from itertools import combinations
import importlib.util
from pathlib import Path
import sys

import numpy as np


def module(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name+".py"))
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


clock = module("departure_clock")
f = clock.f
C, A = "sw15_078c", "sw15_091a"
DATES = ["119","061","078","090","091"]


def original_class(e, p, correction):
    stamp = e.t1
    if correction and e.second == A:
        if 6432 <= stamp <= 6443.23 or 6432 <= e.t0 <= 6443.23:
            return None
        if stamp > 6443.23:
            stamp -= 11.23
    shallow = np.flatnonzero(p[:int(stamp*10)+1] < 10)
    assert len(shallow)
    departure = (shallow[-1]+1)/10
    if correction and e.second == A and departure>=6432:
        departure += 11.23
    return departure < e.t0


def joint(events, traces):
    covered = [e for e in events if e.second in traces]
    nominal = [original_class(e,traces[e.second],False) for e in covered]
    assert (len(covered),sum(nominal),sum(e.gone() for e in covered)) == (14,10,9)
    assert all(ok or not e.gone() for e,ok in zip(covered,nominal))
    assert sum(e.shared for e in covered)==sum(e.shared and ok for e,ok in zip(covered,nominal))==7
    print("Nominal first-click comparison 10/14; shared 7/7, other 3/7, speed-positive 9/9")
    new = [original_class(e,traces[e.second],True) for e in covered]
    print("Pressure clock corrected: earlier",sum(bool(v) for v in new),
          "scored",sum(v is not None for v in new),
          "changes",sum(u!=v for u,v in zip(nominal,new) if v is not None))
    outside = [e for e in covered if f.classify(e,traces)[0] == "skip"]
    assert len(outside)==1
    e = outside[0]
    if e.second==C and e.first=="sw15_078d" and e.t0>16376:
        # Change just the early 078c exclusion through a local tag alias.
        from dataclasses import replace
        alt = "late078"
        state,err = f.classify(replace(e,second=alt), {alt:traces[C]})
        print("Additional c/d window beyond the 078c cut: comparable",bool(err is not None and err<=5),
              "category",state,"original speed-positive",bool(e.gone()))
    else:
        print("No post-break c/d reassessment permitted")


def passages(p):
    # First time a new >=200 m spell begins, then nearest previous shallow sample.
    deep = np.flatnonzero(p>=200)
    starts = deep[np.r_[True,np.diff(deep)>1]]
    up = np.flatnonzero(p<10)
    last = np.searchsorted(up,starts)
    leaving = np.unique(up[last[last>0]-1]+1)
    below = np.flatnonzero(p>50)
    return [(int(t),int(below[i-1]) if i else None)
            for t,i in zip(leaving,np.searchsorted(below,leaving))]


def cases(ts, shift_a, shift_c, truncate=False, cut=163463):
    result = {}
    for day,g in f.GROUPS:
        if day not in DATES or "sw15_078d" in g:
            continue

        def common(tag, sample):
            q = sample*10+round(100*g[tag])
            if tag==A and sample>=64320:
                q += shift_a
            if tag==C and sample>=163463:
                q += shift_c
            return q

        for a,b in combinations(g,2):
            for x,y in [(a,b),(b,a)]:
                leaving = np.array([common(y,t) for t,_ in ts[y]])
                for i,(t,_) in enumerate(ts[x]):
                    if truncate and x==C and t>=cut:
                        continue
                    at = common(x,t)
                    if at < common(y,0) or at >= common(y,LENGTH[y]):
                        continue
                    pos = int(np.searchsorted(leaving,at))
                    indexes = [j for j,(v,u) in enumerate(ts[y]) if u is not None and
                               common(y,u)<=at<=common(y,v)]
                    accepted = (pos<len(leaving) and ts[y][pos][1] is not None and
                                common(y,ts[y][pos][1])<=at)
                    assert indexes == ([pos] if accepted else [])
                    if not accepted:
                        continue
                    if truncate and y==C and ts[y][pos][0]>=cut:
                        continue
                    result[(x,i,y,pos)] = (day,int(leaving[pos]-at))
    return result


def counts(rec):
    gaps = [v for _,v in rec.values()]
    return len(gaps),sum(v<1000 for v in gaps),sum(v<6000 for v in gaps)


def compare(base,test):
    prior,after = set(base),set(test)
    reverse = {(y,j,x,i) for x,i,y,j in after}
    swaps = len((prior-after)&reverse)
    return counts(test)+(len(prior-after),len(after-prior),swaps)


LENGTH = {}


def run(path,*folders):
    events = f.opportunities(f.read(Path(path)))
    traces = f.pressure([Path(root) for root in folders])
    joint(events,traces)
    ts = {tag:passages(p) for tag,p in traces.items()}
    LENGTH.update({t:len(p) for t,p in traces.items()})
    old = cases(ts,0,0)
    assert counts(old)==(28,8,11)
    assert Counter(day for day,_ in old.values())==dict(zip(DATES,[4,5,9,6,4]))
    print("Nominal N/<10s/<60s",counts(old),"five date supports verified")
    print("N, <10s, <60s, old-only ordered pairs, new-only ordered pairs, reversed pairs")
    corrected = cases(ts,1123,0)
    print("091a corrected vs nominal",compare(old,corrected))
    print("Also restrict 078c vs nominal",compare(old,cases(ts,1123,0,True)))
    # Pre-publication cross-check of the author's later 6e93ffd1e revision.
    recent = cases(ts,0,0,True,163160+1)
    recent_corrected = cases(ts,1123,0,True,163160+1)
    assert counts(recent)==(23,8,11)
    assert recent==cases(ts,0,0,True) and recent_corrected==cases(ts,1123,0,True)
    print("6e93ffd1e with 30 s guard",counts(recent),"091a correction",compare(recent,recent_corrected))
    scenarios = Counter(compare(old,cases(ts,1123,x)) for x in range(900,1701,10))
    print("091a corrected + 078c forward vs nominal, number of settings")
    for key, value in sorted(scenarios.items()):
        print(key,value)
    print("Independent interval membership check passed")


if __name__ == "__main__":
    run(*sys.argv[1:])
