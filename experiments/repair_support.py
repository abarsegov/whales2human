"""Paired sensitivity audit of two public, coarsened bearing tables."""
from collections import Counter, defaultdict
import csv
from datetime import date
import gzip
from itertools import combinations
from math import cos, fsum, radians, sqrt
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent / "pacific-boxes"
sys.path.insert(0,str(ROOT))
import together
import runs_needed as reference


def read(path):
    table = defaultdict(lambda: defaultdict(list))
    with gzip.open(path,"rt",newline="") as stream:
        for r in csv.DictReader(stream):
            k = r["recording"]
            site, stamp = k.split(".")
            assert r["day"] == site+stamp[:8]
            table[k][int(r["whale"])].append((float(r["second"]),float(r["bearing"])))
    recordings = {}
    for key, tracks in table.items():
        for track in tracks.values():
            assert all(t[0]<u[0] for t,u in zip(track,track[1:]))
        recordings[key] = tuple(sorted(tuple(t) for t in tracks.values()))
    return recordings


def trend(points):
    n = len(points)
    a = fsum(t for t,b in points)/n
    b0 = fsum(b for t,b in points)/n
    den = fsum((t-a)**2 for t,b in points)
    rate = fsum((t-a)*(b-b0) for t,b in points)/den
    residual = fsum((b-b0-(t-a)*rate)**2 for t,b in points)/(n-2)
    z = rate*sqrt(den/(2*max(.0025,residual)))
    return min(3.,max(-3.,z))


def pairs(records):
    for key, tracks in records.items():
        for a,b in combinations(tracks,2):
            begin,end = max(a[0][0],b[0][0]),min(a[-1][0],b[-1][0])
            if end-begin < 120:
                continue
            x,y = ([p for p in z if begin <= p[0] <= end] for z in (a,b))
            if min(len(x),len(y))<4:
                continue
            gap = (fsum(w for _,w in x)/len(x)-fsum(w for _,w in y)/len(y)+180)%360-180
            if abs(gap)>=12:
                yield key,a,b,cos(radians(gap))*trend(x)*trend(y)


def sums(values):
    values = list(values)
    return fsum(values),fsum(map(abs,values))


def check(path,expected):
    records = read(path)
    items = list(pairs(records))
    groups = reference.pairs(together.read(path))
    weights = np.concatenate([g[0] for g in groups])
    signed, mass = sums(p[3] for p in items)
    delta = max(abs(x-y) for x,y in zip(sorted(weights),sorted(p[3] for p in items),strict=True))
    assert delta < 1e-8
    reference.rng = np.random.default_rng(2)
    shifted = sum(reference.turned(g,10000) for g in groups)
    ties = int((shifted >= sum(g[0].sum() for g in groups)-1e-9).sum())
    assert (len(items),len(groups),ties)==expected, (path.name,len(items),len(groups),ties)
    print(path.name,"recordings",len(records),"tracks",sum(map(len,records.values())))
    print(" pairs",len(items),"runs",len(groups),"turns >= observed",ties,"/ 10000")
    print(f" score {signed/mass:+.9f} signed {signed:.7f} mass {mass:.7f} max term error {delta:.2e}")
    return records,items


def day(key):
    place,stamp = key.split(".")
    return place,date.fromisoformat(stamp[:8])


def groups(keys):
    out = {}
    prev = None
    for d in sorted(keys):
        if prev is None or prev[0]!=d[0] or (d[1]-prev[1]).days>1:
            start = d
        out[d] = start
        prev = d
    return out


def analysis(old,new,x,y):
    classes = ("same","changed","removed","added")
    status = {k:("removed" if k not in new else "added" if k not in old else
                 "same" if old[k]==new[k] else "changed") for k in old.keys()|new.keys()}
    unchanged = {k for k in status if status[k]=="same"}
    a,b = (Counter((r,u,v) for r,u,v,_ in p) for p in (x,y))
    print("Matched full-track pairs",sum((a&b).values()),"old-only",sum((a-b).values()),
          "revised-only",sum((b-a).values()))
    runs = groups({day(p[0]) for p in x+y})
    for items in (x,y):
        for rec,t,u,w in items:
            assert t<=u
    assert Counter(p for p in x if p[0] in unchanged)==Counter(p for p in y if p[0] in unchanged)
    totals = [sums(p[3] for p in data) for data in (x,y)]
    delta = totals[1][0]/totals[1][1]-totals[0][0]/totals[0][1]
    print("Class, recordings, old pairs/signed/absolute, revised pairs/signed/absolute, normalized change")
    changes = []
    for cat in classes:
        print(cat,sum(q==cat for q in status.values()),end=" ")
        portions = []
        for j,data in enumerate((x,y)):
            w = [p[3] for p in data if status[p[0]]==cat]
            num,den = sums(w)
            print(f"{len(w)} {num:+.6f} {den:.6f}",end=" ")
            portions.append(num/totals[j][1])
        changes.append(portions[1]-portions[0])
        print(f"{changes[-1]:+.9f}")
    assert abs(fsum(changes)-delta)<1e-12
    print(f"Total change {delta:+.9f}")
    for name,data in zip(("original","revised"),(x,y),strict=True):
        w = [p[3] for p in data if p[0] not in unchanged]
        num,den = sums(w)
        print(name,"affected",len(w),"score",f"{num/den:+.7f}" if den else "undefined")

    def worst(kept):
        clean = [p[3] for p in kept if p[0] in unchanged]
        dirty = [p[3] for p in kept if p[0] not in unchanged]
        num,den = sums(clean)
        mass = sums(dirty)[1]
        return (num-mass)/(den+mass)

    days = set(runs)
    changed_runs = {runs[day(k)] for k in status if k not in unchanged and day(k) in days}
    clean_data = [p for p in y if p[0] in unchanged]
    num,den = sums(p[3] for p in clean_data)
    fixed = f"{num/den:+.7f}" if den else "undefined"
    print(f"Unchanged recordings alone {fixed},",
          f"revised affected mass {1-den/totals[1][1]:.4%}, lower bound {worst(y):+.7f}")
    assert abs(worst(y)-fsum(p[3] if p[0] in unchanged else -abs(p[3]) for p in y)/totals[1][1])<1e-12
    print("After dropping each site (remaining pairs, lower bound)")
    for site in sorted({d[0] for d in days}):
        kept = [p for p in y if day(p[0])[0]!=site]
        print(site,len(kept),f"{worst(kept):+.7f}")
    union = set(runs.values())
    limits = [(worst([p for p in y if runs[day(p[0])]!=g]),g) for g in sorted(union)]
    lo,g = min(limits)
    print("Union runs",len(union),"omission bounds",f"{lo:+.7f} to {max(limits)[0]:+.7f}",
          "minimum omits",*g,"positive",sum(v>0 for v,_ in limits))
    free = [p for p in y if runs[day(p[0])] not in changed_runs]
    assert all(p[0] in unchanged for p in free)
    assert Counter(free)==Counter(p for p in x if runs[day(p[0])] not in changed_runs)
    top,m = sums(p[3] for p in free)
    print("Drop",len(changed_runs),"touched union runs, remaining runs",len(union-changed_runs),
          "scored recordings",len({p[0] for p in free}),"pairs",len(free),
          "score",f"{top/m:+.7f}" if m else "undefined")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Use assertions")
    old,x = check(ROOT/"tracks-2024.csv.gz",(430,46,16))
    new,y = check(ROOT/"tracks-2024-mended.csv.gz",(448,47,18))
    analysis(old,new,x,y)
