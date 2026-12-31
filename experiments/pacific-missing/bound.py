"""Completion bounds on fixed circular forecasts. No new labels are imputed."""
from collections import defaultdict,Counter
from itertools import combinations
from statistics import mean

from forecast import forecast
from fl78_outer import envelope

EPS = 1e-9


def distance(a,b):
    return abs((a-b+180)%360-180)


def diff(p,q,y):
    return distance(q,y)-distance(p,y)


def angle_limits(terms):
    # Each term is (geometry prediction, comparator prediction, weight).
    knots = {x+d for p,q,_ in terms for x in (p,q) for d in (0,180)}
    vals = [sum(w*diff(p,q,z) for p,q,w in terms) for z in knots]
    radius = sum(w*distance(p,q) for p,q,w in terms)
    assert min(vals)>=-radius-EPS and max(vals)<=radius+EPS
    assert abs(min(vals)+max(vals))<EPS
    return min(vals),max(vals)


def retain(table,n,lo,hi):
    if n in table:
        lo,hi=min(lo,table[n][0]),max(hi,table[n][1])
    table[n]=lo,hi


def add(left,right):
    res={}
    for n,(a,b) in left.items():
        for m,(c,d) in right.items():
            retain(res,n+m,a+c,b+d)
    return res


def average(table):
    return {n:(a/n,b/n) if n else (0.,0.) for n,(a,b) in table.items()}


def choose_group(table):
    # One group may contribute any nonzero number of averaged pair-issues.
    ans={}
    for n,(a,b) in average(table).items():
        retain(ans,int(n>0),a,b)
    return ans


def local(rows,comp,mode):
    # Same site, recording, cutoff. Subsets operate on distinct B targets.
    missing=sorted({r["outcome"] for r in rows if r["y"] is None})
    if len(missing)>14:
        raise ValueError("local enumeration limit")
    out={}
    sizes=[0] if mode=="observed" else [len(missing)] if mode=="full" else range(len(missing)+1)
    for size in sizes:
        for keys in combinations(missing,size):
            use=[r for r in rows if r["y"] is not None or r["outcome"] in keys]
            counts=Counter(r["key"][:5] for r in use)
            unknown=defaultdict(list)
            const=0.
            for r in use:
                p,q=r["pred"][1],r["pred"][comp]
                w=1/counts[r["key"][:5]]
                if r["y"] is None:
                    unknown[r["outcome"]].append((p,q,w))
                else:
                    const+=w*diff(p,q,r["y"])
            bounds=[angle_limits(terms) for terms in unknown.values()]
            retain(out,len(counts),const+sum(t[0] for t in bounds),const+sum(t[1] for t in bounds))
    return out


def group_options(rows,comp,mode):
    parts=defaultdict(lambda:defaultdict(list))
    for r in rows:
        parts[r["run"]][r["outcome"][:3]].append(r)
    res={}
    for run,blocks in parts.items():
        state={0:(0.,0.)}
        for items in blocks.values():
            state=add(state,local(items,comp,mode))
        res[run]=choose_group(state)
    return res


def combine(groups,omit=None):
    s={0:(0.,0.)}
    for run,z in groups.items():
        if run!=omit:
            s=add(s,z)
    return average(s)


def collapse(table,floor):
    rows=[v for k,v in table.items() if k>=floor]
    return (min(a for a,_ in rows),max(b for _,b in rows)) if rows else None


def independent(rows,j):
    def term(r):
        p,q=r["pred"][1],r["pred"][j]
        gain=diff(p,q,r["y"]) if r["y"] is not None else None
        return r["run"], r["key"][:5], gain, distance(p,q)
    return envelope([term(r) for r in rows])


def summary(t):
    return " ".join(f"{k}g[{a:+.9f},{b:+.9f}]" for k,(a,b) in sorted(t.items()))


def report(rows,panel,j,floor):
    v=[r for r in rows if panel=="all" or r["panel"]==panel]
    un=[r for r in v if r["y"] is None]
    levels=[distance(r["pred"][j],r["pred"][1]) for r in un]
    observed=combine(group_options(v,j,"observed"))
    full=combine(group_options(v,j,"full"))
    group=group_options(v,j,"any")
    any_set=combine(group)
    outer=independent(v,j)
    unique=len({r["outcome"] for r in un})
    assert outer.keys()==any_set.keys()
    for k,(a,b) in any_set.items():
        left,right=outer[k]
        assert left-EPS<=a<=b<=right+EPS
        if unique==len(un):
            assert abs(a-left)<EPS and abs(b-right)<EPS
        for fixed in (observed,full):
            if k in fixed:
                assert a-EPS<=fixed[k][0]<=fixed[k][1]+EPS<=b+2*EPS
    print(panel,"vs",("own","projected","yaw","older")[j],"known, missing, distinct missing",len(v)-len(un),len(un),unique)
    if levels:
        print("missing prediction distances min mean max",*(f"{x:.9f}" for x in (min(levels),mean(levels),max(levels))))
    print("observed",summary(observed))
    print("full",summary(full))
    print("any",summary(any_set))
    print("independent outer",summary(outer))
    eligible=collapse(any_set,floor)
    print("required groups",floor,"range", "no subset" if eligible is None else
          " ".join(f"{t:+.9f}" for t in eligible))
    if j==0 and panel=="all":
        highs=[]
        for i,run in enumerate(sorted(group)):
            bound=collapse(combine(group,run),floor)
            if bound:
                highs.append(bound[1])
                print("omit sorted group",i+1,"upper",f"{bound[1]:+.9f}")
        print("eligible omissions, below .025, largest",len(highs),sum(x<.025-1e-7 for x in highs),
              f"{max(highs):+.9f}")


def tests():
    assert angle_limits([(179,-179,1)])==(-2.,2.)
    assert angle_limits([(1,1,.5)])==(0.,0.)
    assert angle_limits([(0,3,1),(3,0,1)])==(0.,0.)
    def row(issue,target,p,q,y=None):
        return dict(key=(0,0,issue,0,240),outcome=(0,0,240,target),pred=[q,p],y=y)
    ties=[row(1,7,0,3),row(2,7,3,0)]
    assert local(ties,0,"any")=={0:(0.,0.),2:(0.,0.)}
    half=[row(1,7,0,3),row(1,8,0,2,0)]
    assert local(half,0,"any")=={1:(-.5,2.5)}
    optional=choose_group(local(ties[:1],0,"any"))
    assert optional=={0:(0.,0.),1:(-3.,3.)}
    assert combine({"a":{1:(1,1)},"b":optional})=={1:(1.,1.),2:(-1.,2.)}
    print("wrapped, equal, opposed, missing and optional-group controls passed")


if __name__=="__main__":
    tests()
    rows=forecast()
    for panel,j,floor in (("all",0,12),("opposite",2,6),("all",2,12),("all",3,12),("near",0,8)):
        report(rows,panel,j,floor)
