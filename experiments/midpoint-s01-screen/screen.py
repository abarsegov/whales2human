"""Replay the merged T-91 code with three predeclared S01 sensitivity checks."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import csv
from dataclasses import replace
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha1, sha256
from io import StringIO
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import mean, median
import sys

HERE = Path(__file__).resolve().parents[1]
raw = (HERE/"midpoint.py").read_bytes().replace(b"\r\n",b"\n")
assert sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()=="c9d6f0eacda16a388217e80f5493f73d9ce90219"
sys.path.insert(0, str(HERE))
import midpoint as m

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


def inventory(path):
    assert sha256(path.read_bytes()).hexdigest()==SHA==m.SHA
    flagged = {}
    recs,bad,extra = set(),set(),set()
    with path.open(encoding="utf-8-sig",newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==3840
    for line,r in enumerate(rows,2):
        n = int(r["nClicks"])-1
        assert 0 <= n <= 28
        values = [D(r["ICI"+str(i)] or "0") for i in range(1,29)]
        if any(x<=0 for x in values[:n]):
            bad.add(line)
        if any(x>0 for x in values[n:]):
            extra.add(line)
        repeated = {i for i,x in enumerate(values[:n]) if 0<x<D(".001")}
        if repeated:
            flagged[line] = repeated
            recs.add(r["REC"])
    print("S01",len(rows),"short positive rows",len(flagged),"REC",len(recs),
          "short gaps",sum(map(len,flagged.values())))
    print("declared nonpositive or blank rows",len(bad),"also flagged",len(bad&flagged.keys()),
          "positive outside declared",len(extra))
    assert (len(flagged),len(recs))==(11,8)
    return flagged


def revise(calls,flagged,mode):
    for c in calls:
        skip = flagged.get(c.row)
        if not skip or mode=="original":
            yield c
        elif mode=="drop gap":
            gaps = tuple(g for i,g in enumerate(c.gaps) if i not in skip)
            yield replace(c,gaps=gaps,clicks=tuple(accumulate(gaps,initial=c.clicks[0])))
        elif mode=="drop mark":
            ticks = tuple(x for i,x in enumerate(c.clicks) if i-1 not in skip)
            yield replace(c,clicks=ticks,gaps=tuple(v-u for u,v in pairwise(ticks)))
        else:
            assert mode=="drop row"


def key(g):
    return g.b.row,g.a.row,g.b.clicks[g.k-1],g.p,g.x


def check(g,pool):
    def priority(h):
        return (2*abs(h.p-g.p)+abs(h.previous-g.previous)
                +20000*abs(h.activity-g.activity),h.b.row)
    donors = [h for h in pool if h.k==g.k and h.b.day!=g.b.day]
    nearest = sorted(donors,key=priority)[:15]
    if len(nearest)<5:
        return None
    def clipped(t):
        return min(F(500000),max(F(3*g.p,4)+1,t))
    baseline = clipped(median([F(h.y) for h in nearest]))
    return (baseline,clipped((3*baseline+2*g.x)/4),clipped((5*baseline-2*g.x)/4))


def analyze(calls,mode,flagged):
    out = StringIO()
    with redirect_stdout(out):
        targets,train = m.opportunities(list(revise(calls,flagged,mode)))
        scores,fc = m.evaluate(targets,train,False)
    seen = {key(g) for g in targets}
    assert len(seen)==len(targets)
    missing = {key(g) for g in targets if g.y is None}
    late = {key(g) for g in targets if g.y is not None and g.y>500000}
    scored,days = {},defaultdict(list)
    fields = ["history","midpoint","reverse"]
    for g in targets:
        pred = check(g,train[g.k])
        assert (pred is None)==(g not in fc)
        if pred is None:
            continue
        assert max(abs(float(v)-fc[g][k]) for k,v in zip(fields,pred))<1e-7
        if g.y is not None and g.y<=500000:
            scored[key(g)] = (g.y,*pred)
            days[g.b.day].append([abs(v-g.y)/1000 for v in pred])
    assert set(scored)==set(map(key,scores))
    errors = [mean(mean(row[i] for row in v) for v in days.values()) for i in range(3)]
    displayed = next(s.split() for s in out.getvalue().splitlines() if s.startswith("all "))
    assert [f"{float(x):.4f}" for x in errors]==displayed[3:6]
    unscored = len(seen)-len(missing)-len(late)-len(scored)
    history = Counter((h.b.row,h.k,h.p,h.previous,h.y,h.activity) for seq in train.values() for h in seq)
    print(mode,"eligible",len(seen),"missing",len(missing),"late",len(late),
          "few controls",unscored,"scored",len(scores),"dates",len(days),"pool",history.total())
    print("  MAE ms history, midpoint, reverse",*(f"{float(v):.6f}" for v in errors),
          "midpoint gain %.6f"%float(errors[0]-errors[1]))
    print("  support",len(scores)>=30 and len(days)>=4,
          "beats both",errors[1]<min(errors[0],errors[2]))
    if mode=="original":
        assert (len(seen),len(missing),unscored,len(scores),len(days))==(192,48,4,140,7)
        assert [round(float(v),2) for v in errors[:2]]==[20.81,24.71]
        print("  flagged calls on included dates",sum(c.row in flagged for c in calls),
              "touching A or B among eligible",sum(g.b.row in flagged or g.a.row in flagged for g in targets))
    return seen,missing,scored,history


def main(path):
    flags = inventory(path)
    calls = list(m.read_calls(path))
    base,miss,sc,pool = analyze(calls,"original",flags)
    for mode in ["drop gap","drop mark","drop row"]:
        s,u,f,tr = analyze(calls,mode,flags)
        common = sc.keys() & f.keys()
        print("  identities lost/added: eligible",len(base-s),len(s-base),
              "missing",len(miss-u),len(u-miss),"scored",len(sc.keys()-f.keys()),len(f.keys()-sc.keys()))
        print("  common scored with changed outcome",sum(sc[k][0]!=f[k][0] for k in common),
              "changed predictions",sum(sc[k][1:]!=f[k][1:] for k in common),
              "pool lost/added",(pool-tr).total(),(tr-pool).total())
    print("Published scorer and rational verification agree on all arms.")


if __name__=="__main__":
    main(Path(sys.argv[1]))
