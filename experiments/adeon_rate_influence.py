"""Decompose the influence of the 3 May 2020 date on the ADEON forecast."""
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from adeon_rate import arrays,cases_from,evaluate,loss

DAY = "2020-05-03"


def score(rows):
    X,y,d,s = arrays(rows)
    gains = {}
    for key in sorted(set(d)):
        test = d==key
        e0 = loss(X[:,:-1],y,d,test,True)
        e1 = loss(X,y,d,test,True)
        for i,a,b in zip(np.flatnonzero(test),e0,e1,strict=True):
            gains[rows[i]] = (float(a),float(b),float(a-b))
    assert len(gains)==len(rows)
    return gains


def fixed(rows,gains,transition=False):
    groups = defaultdict(lambda:defaultdict(list))
    for i,r in enumerate(rows):
        key = (r.time,r.a,r.accel) if transition else i
        groups[r.date][key].append(gains[r][2])
    return mean(mean(mean(v) for v in group.values()) for group in groups.values())


def refit(rows):
    return evaluate(rows,verify=True)[0]


def run(source,cache):
    rows = cases_from(source,cache)
    counts = Counter(r.date for r in rows)
    assert len(rows)==251 and len(counts)==16 and counts[DAY]==8
    gains = score(rows)
    base = fixed(rows,gains)
    assert abs(base-refit(rows))<1e-10 and round(base,6)==-.018811
    print("original",base)
    for date in sorted(counts):
        sub = [r for r in rows if r.date!=date]
        without = fixed(sub,gains)
        new = refit(sub)
        direct,train = without-base,new-without
        assert abs(direct+train-(new-base))<1e-12
        assert abs(direct-(base-fixed([r for r in rows if r.date==date],gains))/15)<1e-12
        print("deletion",date,counts[date],without,new,direct,train)
    focal = [r for r in rows if r.date==DAY]
    cues,receivers = defaultdict(list),defaultdict(list)
    for r in focal:
        print("case",round(r.time,4),r.a,r.b,"accelerate" if r.accel else "pause",
              r.n,round(r.sep,2),*gains[r])
        cues[(r.time,r.a,r.accel)].append(gains[r][2])
        receivers[r.b].append(gains[r][2])
    for k,v in sorted(receivers.items()):
        print("receiver",k,len(v),sum(v),mean(v))
    for k,v in sorted(cues.items()):
        print("cue",k,len(v),sum(v),mean(v))
    for unit,keys,match in [
        ("track",sorted({i for r in focal for i in (r.a,r.b)}),lambda r,k:k in (r.a,r.b)),
        ("cue",sorted(cues),lambda r,k:(r.time,r.a,r.accel)==k),
    ]:
        changes = []
        for key in keys:
            sub = [r for r in rows if r.date!=DAY or not match(r,key)]
            change = refit(sub)
            changes.append((change,key))
            print("sub",unit,key,len(rows)-len(sub),change)
        print("range",unit,min(changes),max(changes),[k for g,k in changes if g>0])
    print("transition",len({(r.date,r.a,r.time,r.accel) for r in rows}),fixed(rows,gains,True))
    print("event",mean(v[2] for v in gains.values()))
    for need in [5,10]:
        sub = [r for r in rows if counts[r.date]>=need]
        print("threshold",need,len(sub),len({r.date for r in sub}),fixed(sub,gains),refit(sub))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
