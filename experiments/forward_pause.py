"""Single issue age and two follow-up bins. CLI as for first_coda_end.py."""
from bisect import bisect_right
from collections import Counter,defaultdict
from pathlib import Path
import runpy
import sys

import numpy as np

load = runpy.run_path(str(Path(__file__).with_name("first_coda_end.py")))["cohort"]
EARLY = np.array([-1.,0.,.5,1.])
LATE = np.array([0.,1.,1.,1.])


def ledger(oc,ivs,tags,local):
    # A role is (age at issue, last early tick, last late tick, signed weight).
    groups = defaultdict(list)
    first = []
    for i,v in enumerate(ivs):
        g = v["tag"],v["cl"] if local else None
        groups[g].append(i)
        ends = tags[v["tag"]].ends
        j = bisect_right(ends,v["E"])
        first.append(ends[j]-v["E"] if j<len(ends) else float("inf"))
    roles,anchors = defaultdict(list),[]
    counts = Counter()
    for group in groups.values():
        for i in group:
            u = first[i]
            if u>ivs[i]["L"]:
                counts["no_end"] += 1
                continue
            t = u+oc.U//4
            if t>=ivs[i]["L"]:
                counts["no_followup"] += 1
                continue
            controls = [j for j in group if ivs[j]["L"]>t and first[j]>t]
            if not controls:
                counts["no_control"] += 1
                continue
            assert i not in controls
            anchors.append((i,controls))
            gate = (t,u+2*oc.U,u+4*oc.U)
            roles[i].append((*gate,1.))
            for j in controls:
                roles[j].append((*gate,-1/len(controls)))
    counts["matched"] = len(anchors)
    assert sum(counts.values())==len(ivs)
    print("selection",dict(counts))
    return roles,anchors


def value(roles,t):
    total = np.zeros(4)
    for start,edge,end,w in roles:
        assert start<t
        if t<=edge:
            total += w*EARLY
        elif t<=end:
            total += w*LATE
    return total


def bounds(roles,L,event):
    if event:
        obs = value(roles,L)
        return np.stack([obs]*3)
    # Each pause has a common restart time. Test L and each first tick
    # after a boundary. No restart is always attainable for an unknown.
    times = {L}|{k+1 for _,a,b,_ in roles for k in [a,b] if k>=L}
    possible = np.array([np.zeros(4)]+[value(roles,t) for t in times])
    return np.stack([np.zeros(4),possible.min(axis=0),possible.max(axis=0)])


def check():
    r = [(2,5,9,1.),(1,4,8,-.75),(3,6,10,-.5)]
    for L in range(4,13):
        brute = np.array([value(r,t) for t in range(L,15)])
        np.testing.assert_allclose(bounds(r,L,False)[1:],np.stack([brute.min(0),brute.max(0)]))
    np.testing.assert_array_equal(value([r[0]],5),EARLY)
    np.testing.assert_array_equal(value([r[0]],6),LATE)
    np.testing.assert_array_equal(value([r[0]],9),LATE)
    np.testing.assert_array_equal(value([r[0]],10),np.zeros(4))
    assert bounds([r[0]],9,False)[2,1]==1
    assert np.all(bounds([r[0]],10,False)==0)


def robust(z):
    return bool(z[1,0]>0 and z[1,2]>=0)


def report(title,n,z):
    print(title,"n",n,"observed, min, max (D X M net) per 100")
    print((100*z/n).round(5))


def score(cu,oc,ivs,tags,local):
    print("same cluster" if local else "same tag")
    roles,anchors = ledger(oc,ivs,tags,local)
    n = len(anchors)
    if not n:
        print("no supported landmarks")
        return
    dates = sorted({ivs[i]["date"] for i,_ in anchors})
    sources = sorted({v["cohort"] for v in ivs})
    day_source = {v["date"]:v["cohort"] for v in ivs}
    assert all(v["cohort"]==day_source[v["date"]] for v in ivs)
    nd = np.array([sum(ivs[i]["date"]==d for i,_ in anchors) for d in dates])
    assert nd.sum()==n
    controls = Counter(j for _,js in anchors for j in js)
    print("dates",len(dates),"largest date",nd.max(),"control uses",
          sum(controls.values()),"distinct",len(controls),"max reuses",max(controls.values()),
          "also exposed",sum(i in controls for i,_ in anchors))
    weights = np.zeros((2,len(ivs)))
    # Two groups, then observed starts in the two cumulative windows and
    # observation ending by the endpoint before a start is documented.
    full = np.zeros((2,4))
    zs = np.zeros((len(dates),3,4))
    for i,uses in roles.items():
        row = ivs[i]
        L,ev = row["L"],row["event"]
        zs[dates.index(row["date"])] += bounds(uses,L,ev)
        for u,a,b,w in uses:
            assert L>u
            k = int(w<0)
            weights[k,i] += abs(w)
            full[k] += abs(w)*np.array([ev and L<=a,ev and L<=b,
                                        not ev and L<=a,not ev and L<=b],float)
    np.testing.assert_allclose(weights.sum(axis=1),[n,n])
    print("largest control weight",round(weights[1].max(),5))
    print("early, through 4, censored by 2, by 4 (exposed then weighted comparison)")
    print(full.round(6))
    z = zs.sum(0)
    d,net = full[1,0]-full[0,0],full[0,1]-full[1,1]
    np.testing.assert_allclose(z[0],[d,d+net,.5*d+net,net],atol=1e-9)
    report("pooled",n,z)
    support = n>=100 and len(dates)>=6
    passes = robust(z)
    for source in sources:
        mask = np.array([day_source[d]==source for d in dates])
        ns = nd[mask].sum()
        support &= ns>=20
        sub = zs[mask].sum(axis=0)
        if ns:
            report(source,ns,sub)
        passes &= robust(sub)
    if len(dates)<2:
        print("no date comparison")
        return
    leave = 100*(z-zs)/(n-nd)[:,None,None]
    print("deletions failing lower thresholds",
          [day for day,q in zip(dates,leave) if not robust(q)])
    print("minimum across deletion lower bounds",*leave[:,1].min(axis=0).round(5))
    passes &= all(robust(q) for q in leave)
    print("support",bool(support),"bounds criterion",bool(passes))
    for k in [0,2]:
        lo,hi = cu["jack"](leave[:,0,k],100*z[0,k]/n)
        print(["D","X","M"][k],"date jackknife",round(lo,5),round(hi,5))


if __name__=="__main__":
    check()
    inputs = load(*map(Path,sys.argv[1:]))
    for local in [True,False]:
        score(*inputs,local)
