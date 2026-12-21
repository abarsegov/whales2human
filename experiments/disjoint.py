"""Exact sensitivity of the two-second shortage to minimum own-row omissions."""
from bisect import bisect_right
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import exp,prod
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from remote_overlap import PINS
from remote_repeat import dedup


def omissions(own):
    """Maximize retained count, and independently find every minimum vertex cover."""
    spans = sorted((r["end"],r["start"],r["line"]) for r in own)
    assert all(r["complete"] and r["start"]<r["end"] for r in own)
    ends = []
    best = [[()]]
    for e,s,line in spans:
        i = bisect_right(ends,s)
        keep = [tuple(sorted(t+(line,))) for t in best[i]]
        ignore = best[-1]
        n = max(len(keep[0]),len(ignore[0]))
        best.append([t for t in keep+ignore if len(t)==n])
        ends.append(e)
    ids = {i for e,s,i in spans}
    opts = sorted(tuple(sorted(ids-set(t))) for t in best[-1])
    edges = [(a,b) for (e,s,a),(v,u,b) in combinations(spans,2) if max(s,u)<min(e,v)]

    def covers(pairs):
        if not pairs:
            return {()}
        result = set()
        for x in pairs[0]:
            for opt in covers([p for p in pairs if x not in p]):
                result.add(tuple(sorted(opt+(x,))))
        size = min(map(len,result))
        return {t for t in result if len(t)==size}

    assert opts==sorted(covers(edges))
    return opts


def deficit(D):
    return sum((Fraction(sum(x[0] for x in X),len(X))-X[k][0]
                for d,X,k in D),Fraction())


def rebuild(api,oc,groups,dates,unknown,choice,censor):
    rows,starts = [],{}
    for tag,omit in sorted(choice.items()):
        starts[tag] = list(unknown[tag])
        for r in groups[tag]:
            if r["line"] in omit:
                assert r["focal"]==1
                if censor:
                    starts[tag].append(r["start"])
            else:
                rows.append(r)
        starts[tag].sort()
    iv,why,ctx,causes = api.silences(oc,rows,{k:dates[k] for k in choice},starts)
    oth,own = api.clocks(oc,ctx)
    D = oc.design(iv,oc.risk_sets(iv),oth,own)
    assert abs(float(deficit(D))-(oc.e_own(D)-oc.observed(D)))<1e-9
    return D


def load(source,p465,data):
    for name,d in PINS.items():
        if sha256((source/name).read_bytes()).hexdigest()!=d:
            raise ValueError(name)
    sys.path.insert(0,str(source.resolve()))
    import remote_shortage as api
    oc = api.load_t465(p465.resolve())
    recs = dedup(api.load(data),False)
    raw,dates,unknown,found = api.timelines(oc,recs)
    groups = {tag:[r for r in raw if r["tag"]==tag] for tag in sorted(dates)}
    assert len(groups)==len(found)==24
    assert all(len(g)==len({r["line"] for r in g}) for g in groups.values())
    args = api,oc,groups,dates,unknown
    base = rebuild(*args,{k:() for k in groups},False)
    assert len(base)==188 and oc.observed(base)==20 and round(oc.e_own(base),5)==32.36333
    assert round(exp(oc.fit(base,oc.FULL)[0]),6)==.447693
    print("base",len(base),oc.observed(base),oc.e_own(base))
    return args,deficit(base)


def families(args):
    api,oc,groups,dates,unknown = args
    opts,retain = {},{}
    for tag,g in groups.items():
        own = [r for r in g if r["focal"]==1]
        opts[tag] = omissions(own)
        retain[tag] = len(own)-len(opts[tag][0])
        print("options",tag,len(own),retain[tag],len(opts[tag]))
    for censor in [True,False]:
        designs = {tag:[(o,rebuild(*args,{tag:o},censor)) for o in v] for tag,v in opts.items()}
        for floor in [0,8]:
            yield censor,floor,{k:v for k,v in designs.items() if retain[k]>=floor}


def bounds(args,base,censor,floor,designs):
    api,oc,groups,dates,unknown = args
    label = ("unknown" if censor else "delete")+str(floor)
    lo,hi = [],[]
    for sign in [1,-1]:
        rows = {t:min(v,key=lambda pair:(sign*deficit(pair[1]),pair[0])) for t,v in designs.items()}
        D = [r for _,part in rows.values() for r in part]
        choice = {t:o for t,(o,part) in rows.items()}
        assert D==rebuild(*args,choice,censor)
        scores = {t:deficit(part) for t,(o,part) in rows.items()}
        assert sum(scores.values())==deficit(D)
        (lo if sign==1 else hi).append(scores)
        print("witness",label,sign,{k:o for k,o in choice.items() if o})
        print("endpoint",label,sign,len(D),oc.observed(D),oc.e_own(D),float(deficit(D)),
              float(deficit(D)/base),exp(oc.fit(D,oc.FULL)[0]))
    active = sorted({d for v in designs.values() for _,part in v for d,X,k in part})
    mins = []
    for d in active:
        lower,upper = [sum(x for t,x in scores.items() if dates[t]!=d) for scores in [lo[0],hi[0]]]
        assert lower<=upper
        mins.append((lower,d))
        print("leave",label,d,float(lower),float(upper))
    nmin,nmax = [sum(f(len(part) for _,part in v) for v in designs.values()) for f in [min,max]]
    print("summary",label,len(designs),len(active),sum(len(v[0][0]) for v in designs.values()),
          prod(len(v) for v in designs.values()),nmin,nmax,float(min(mins)[0]),min(mins)[1])


if __name__=="__main__":
    args,base = load(*map(Path,sys.argv[1:]))
    for censor,floor,v in families(args):
        bounds(args,base,censor,floor,v)
