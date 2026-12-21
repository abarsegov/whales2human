"""A second view of the disputed April 2014 quartet. See opposite-view-plan.md."""
from collections import Counter
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, combinations, product
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from four_callers import PINS, tag, gaps, pulses

B = (3633,3632,3631,3634)  # S19A on 119b, A/B/C/Y
A = (3539,3538,3537,3540)  # S19A on 119a, same order
LINES = {B:(3539,3538,3537,3540), A:(3445,3444,3443,3446)}


def verify_times(src,dst):
    for group,ids in LINES.items():
        for i,j in zip(group,ids,strict=True):
            x,y = dst[i],src[j]
            assert tag(x)==tag(y) and F(x["TsTo"])==F(y["TsTo"])
            assert int(x["nClicks"])==int(y["nClicks"])==5
            t = D(y["TsTo"])
            direct = [t]
            for z in range(1,5):
                t += D(y["ICI"+str(z)])
                direct.append(t)
            assert list(map(F,direct))==list(accumulate(gaps(x),initial=F(x["TsTo"])))


def clock(rows):
    g = {i:gaps(r) for i,r in rows.items() if tag(r) in ("sw119a","sw119b")
         and 5<=int(r["nClicks"])<=41}
    t = {i:F(rows[i]["TsTo"]) for i in g}
    left = [i for i in g if tag(rows[i])=="sw119b"]
    right = [j for j in g if tag(rows[j])=="sw119a"]
    def near(p,q,d):
        return len(p)==len(q) and max(abs(x-y) for x,y in zip(p,q))<=F(d,1000)
    edges = [(i,j) for i in left for j in right if near(g[i],g[j],2)]
    count = Counter(k for e in edges for k in e)
    other = [(i,j,t[j]-t[i]) for i,j in edges
             if count[i]==count[j]==1 and i not in B and j not in A
             and abs(t[i]-t[B[0]])<=120 and round(t[j]-t[i])==1870]
    print("external clock count",len(other))
    if len(other)<5:
        print("INSUFFICIENT LOCAL CLOCK")
        return False
    ref = median(d for _,_,d in other)
    print("median a minus b",float(ref),"range",*[float(op(d for _,_,d in other)) for op in (min,max)])
    success = True
    for role,i,j in zip("ABCY",B,A,strict=True):
        offset = [1000*(v-u-ref) for u,v in zip(accumulate(g[i],initial=t[i]),
                                                  accumulate(g[j],initial=t[j]))]
        dg = [1000*(v-u) for u,v in zip(g[i],g[j])]
        assert [y-x for x,y in zip(offset,offset[1:])]==dg
        print(role,"a-b gaps_ms",*[float(x) for x in dg],"arrival_resid_ms",*[float(x) for x in offset])
        success &= max(map(abs,offset))<=10
        for u,v,options,sign in [(i,j,right,1),(j,i,left,-1)]:
            pool = [k for k in options if abs(t[k]-t[u]-sign*ref)<=F(1,100)]
            h = g[u]
            result = [[k for k in pool if near(q,g[k],5)] for q in
                      (h,h[::-1],h[1:]+h[:1],h[-1:]+h[:-1])]
            print("query",u,"pool",pool,"forward reversed shift_left shift_right",result)
            success &= result==[[v],[],[],[]]
    return success


def resolve(series):
    if min(map(len,series))<3:
        return "few"
    a,b,c,y = map(median,series)
    if any(abs(x-z)<=F(1,10) for x,z in combinations((a,b,c),2)):
        return "unseparated"
    d = [abs(x-y) for x in (a,b,c)]
    if min(d)<=F(1,20) and sum(x<=F(1,10) for x in d)==1:
        return "ABC"[d.index(min(d))]
    return "ambiguous"


def profiles(rows,cr,group):
    values = [[x for x in pulses(rows[j]) if x>0 and x!=65535] for j in group]
    def check(profile):
        got = resolve(profile)
        lookup = {j:(j,median(v) if len(v)>=3 else None) for j,v in zip(group,profile)}
        their = cr.assign(group,lookup)
        assert got==their or (got=="few" and their in ("invalid-template","missing-Y"))
        return got
    labels = [rows[j]["Whale"] for j in group]
    for role,j,values_j in zip("ABCY",group,values,strict=True):
        r = rows[j]
        print(tag(r),role,j,"role",r["Whale"],"focal",r["Focal"],"pulse_ms",
              *[f"{float(x):.6f}" for x in values_j],"median",float(median(values_j)) if values_j else None)
    short = [[v[:k]+v[k+1:] for k in range(len(v))] for v in values]
    joint = Counter(check(z) for z in product(*short))
    one = Counter(check(values[:i]+[v]+values[i+1:]) for i,cuts in enumerate(short) for v in cuts)
    selected = [[x for x in v if 1<=x<=7] for v in values]
    tight = all(len(v)>=3 and median(abs(x-median(v)) for x in v)<=F(1,20) for v in selected)
    filtered = check(selected) if tight else "excluded"
    y = [r for r,v in zip("ABC",labels) if v==labels[-1]]
    result = check(values)
    print("label",y,"profile",result,"one",dict(one),"joint",dict(joint),"filtered",filtered)
    return result if filtered==result and set(one)=={result} and result in ("B","C") else None


def run(folder,s01,s19):
    if sha256((folder/"caller_replies.py").read_bytes()).hexdigest()!=PINS["caller_replies.py"]:
        raise ValueError(folder)
    sys.path.insert(0,str(folder.resolve()))
    import caller_replies as cr
    x,y = cr.rows(s01,cr.S01),cr.rows(s19,cr.S19A)
    verify_times(x,y)
    timing = clock(y)
    b = profiles(y,cr,B)
    a = profiles(y,cr,A)
    copied = [i for i,j in zip(B,A) if pulses(y[i])==pulses(y[j])]
    print("timing",timing,"identical",copied,"stable",bool(timing and b and a==b and not copied))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
