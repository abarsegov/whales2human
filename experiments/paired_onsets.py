"""Reused marks, co-onset restriction. See paired-onsets-plan.md."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np

MARCH = "2015-03-02"
CODE = {
    "first_coda_end.py":"655a4f38c7a6339a05c913995dc43e0b74db88f34006a8653d36b9f9e2811602",
    "forward_pause.py":"dc6ba9792debc45243e9781b92f091e7584a8ac7ac86de23bda59cc9a1dce440",
}


def paired(times,t,h):
    return bisect_right(times,t+h)>bisect_left(times,t-h)


def label(oc,ctx,ivs,tags,sets):
    U = oc.U
    assert U%4==0
    h = U//2
    assert all(paired([t],0,h)==(abs(t)<=h) for t in [-h-1,-h,0,h,h+1])
    own,starts = {},defaultdict(list)
    for tag,group in ctx.items():
        for r in group["group"]:
            if r["focal"]==1:
                own[tag,r["line"]] = r["start"],r["end"]
            elif r["focal"]==0:
                starts[tag].append(r["start"])
        starts[tag].sort()
    origin,mark = [],[]
    for v in ivs:
        tag = v["tag"]
        t,e = own[tag,v["line"]]
        assert e==v["E"] and t<e
        origin.append(t)
        mark.append(paired(starts[tag],t,h))
        assert mark[-1]==any(abs(t-x)<=h for x in starts[tag])
    known,same,gates = {},{},{}
    tally,bridge = Counter(),Counter()
    for i,js in sets:
        v = ivs[i]
        tag,E = v["tag"],v["E"]
        after = tags[tag].ends
        f = after[bisect_right(after,E)]
        u = f-E
        issue = u+U//4
        gates[i] = issue,u+2*U,u+4*U
        assert all(ivs[j]["L"]>issue and ivs[j]["cl"]==v["cl"]
                   and ivs[j]["tag"]==tag for j in [i,*js])
        def ready(k):
            return origin[k]+h<=ivs[k]["E"]+issue
        tally["unknown controls"] += sum(not ready(j) for j in js)
        if not ready(i):
            tally["unknown anchor"] += 1
            continue
        keep = [j for j in js if ready(j)]
        if not keep:
            tally["no known control"] += 1
            continue
        known[i] = keep
        tied = [r["start"] for r in ctx[tag]["group"] if r["focal"]==0
                and r["complete"] and r["end"]==f]
        assert tied
        link = any(abs(x-origin[i])<=h for x in tied)
        assert not link or mark[i]
        bridge["paired"] += mark[i]
        bridge["first end at least one co-onset"] += link
        bridge["multiple at end"] += len(tied)>1
        matching = [j for j in keep if mark[j]==mark[i]]
        if matching:
            same[i] = matching
        else:
            tally["no match paired" if mark[i] else "no match unpaired"] += 1
    print("unavailable",dict(tally),"known",dict(bridge))
    return np.array(mark),gates,known,same


def audit_bounds(uses,L,answer):
    # For a censored restart enumerate the exact first feasible tick,
    # the right edges themselves, and a time beyond the final edge.
    choices = {L+1,max([L]+[b for _,a,b,w in uses])+1}
    choices.update(edge for _,a,b,w in uses for edge in (a,b) if edge>L)
    def tally(t):
        return [-sum(w for _,a,b,w in uses if t<=a),
                sum(w for _,a,b,w in uses if a<t<=b)]
    vals = np.array([tally(t) for t in choices])
    np.testing.assert_allclose(answer[1:,:2],[vals.min(0),vals.max(0)],atol=1e-10)


def scores(name,sets,mark,gates,ivs,api,before=None,detail=False):
    # When before is given this is a paired difference on identical anchors.
    uses,days = defaultdict(list),Counter()
    direct = np.zeros(2)
    n = len(sets)
    if not n:
        print(name,"unsupported")
        return {}
    if before is not None:
        assert sets.keys()==before.keys()
    rates = np.zeros(2)
    for i,js in sets.items():
        days[ivs[i]["date"]]+=1
        rates += [mark[i],mark[js].mean()]
        t,a,b = gates[i]
        def event(j):
            L = ivs[j]["L"]
            assert L>t
            return np.array([-(int(L<=a)),int(a<L<=b)])*int(ivs[j]["event"])
        for controls,sign in ([(js,1.)] if before is None else [(js,1.),(before[i],-1.)]):
            direct += sign*(event(i)-np.mean([event(j) for j in controls],axis=0))
            uses[i].append((t,a,b,sign))
            for j in controls:
                uses[j].append((t,a,b,-sign/len(controls)))
    by_day = {d:np.zeros((3,2)) for d in days}
    for k,items in uses.items():
        r = ivs[k]
        z = api["bounds"](items,r["L"],r["event"])
        if not r["event"]:
            audit_bounds(items,r["L"],z)
        by_day[r["date"]] += z[:,:2]
    s = sum(by_day.values())
    np.testing.assert_allclose(direct,s[0],atol=1e-9)
    lo = s*100/n
    counts = Counter(j for js in sets.values() for j in js)
    print(name,n,"dates",len(days),"uses/distinct/max",sum(counts.values()),len(counts),
          max(counts.values()),"paired rates",(rates/n).round(5))
    print(" D X",lo[0].round(6),"min",lo[1].round(6),"max",lo[2].round(6))
    if detail:
        print(" dates",dict(sorted(days.items())))
    if len(days)>1:
        omit = np.array([100*(s-by_day[d])/(n-days[d]) for d in days])
        jack = api["jack"]
        print(" date intervals",np.array([jack(omit[:,0,k],lo[0,k]) for k in range(2)]).round(4),
              "min omission lows",omit[:,1].min(0).round(4))
    return {"n":n,"dates":len(days),"x":lo}

def run(folder,*paths):
    for f,h in CODE.items():
        if sha256((folder/f).read_bytes()).hexdigest()!=h:
            raise ValueError(f)
    fp = runpy.run_path(str(folder/"forward_pause.py"))
    fp["check"]()
    cu,oc,ivs,tags,ctx = fp["load"](*paths,return_ctx=True)
    fp["jack"] = cu["jack"]
    _,roster = fp["ledger"](oc,ivs,tags,True)
    assert len(roster)==497 and sum(len(js) for _,js in roster)==7091
    mark,gates,known,same = label(oc,ctx,ivs,tags,roster)
    def report(name,sets,**kw):
        return scores(name,sets,mark,gates,ivs,fp,**kw)
    original = report("original",dict(roster))
    np.testing.assert_allclose(original["x"][0],[5.24668,10.83063],atol=6e-6,rtol=0)
    report("known",known)
    for v,name in [(None,"supported"),(True,"paired"),(False,"unpaired")]:
        x = {i:js for i,js in same.items() if v is None or mark[i]==v}
        base = {i:known[i] for i in x}
        report(name+" before",base)
        sample = report(name+" exact",x,detail=True)
        report(name+" change",x,before=base)
        if v is not False:
            continue
        subsets = [report(source,{i:js for i,js in x.items() if ivs[i]["cohort"]==source})
                   for source in ["S19A","S04"]]
        omit = report("except March 2",{i:js for i,js in x.items() if ivs[i]["date"]!=MARCH})
        support = (sample.get("n",0)>=200 and sample.get("dates",0)>=6
                   and min(s.get("n",0) for s in subsets)>=30 and bool(omit))
        checks = [sample,*subsets,omit]
        print("support",support,"against necessity",bool(support and sample["x"][1,1]>5.415315
              and all(s["x"][1,1]>0 for s in checks)),"D and X positive across planned splits",
              bool(support and all((s["x"][1]>0).all() for s in checks)))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
