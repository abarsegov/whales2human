"""Keep all four ordered transitions through both flanks of a run."""
from collections import Counter
from itertools import groupby, product
from math import log,prod
from pathlib import Path
import sys

import numpy as np

from inputs import PAIRS,load_data,roster
from joint import candidates,outcome,components,merged,key,revise,rebuild,score,domains
from transitions import CAP,checked,edges

MODES = ("circular","all","nested")


def choices(tags,pair,lookup,target):
    stats = Counter()
    variables = {k:[] for k in MODES}
    for a in pair:
        tag = tags[a]
        active = sorted(j for sender,j,_,_ in lookup.values() if sender==a)
        for _,run in groupby(enumerate(active),lambda v:v[1]-v[0]):
            js = [j for i,j in run]
            raw = tuple(int(tag.mark[j]) for j in js)
            left,right = js[0]-1,js[-1]+1
            cyclic = {raw[k:]+raw[:k] for k in range(len(raw))}
            stats["runs"] += 1
            stats["mixed"] += int(len(cyclic)>1)
            if all(0<=j<len(tag.mark) and tag.base[j] and tag.mark[j] in (0,1)
                   for j in (left,right)):
                l,r = int(tag.mark[left]),int(tag.mark[right])
                full = checked(raw,l,r)
                # The cyclic subset is independently recoverable by
                # directly tabulating the physical, linear transitions.
                valid = {s for s in cyclic if edges((l,*s,r))==edges((l,*raw,r))}
                assert valid == cyclic & full
            else:
                stats["missing flank"] += 1
                stats["mixed missing flank"] += int(len(cyclic)>1)
                full = {raw}
            affected = [e for e in target if e[0]==a and js[0]<e[1]<=js[-1]+2]
            eligible = {}
            for s in full | cyclic:
                delta = {(a,j):x for j,x in zip(js,s)}
                if all(outcome(e,delta,tags)==target[e] for e in affected):
                    eligible[s] = delta
            assert raw in eligible
            for name,proposed in zip(MODES,(cyclic,full,cyclic & full)):
                retained = eligible.keys() & proposed
                stats[name+" alternatives"] += len(retained)-1
                if len(retained)>1:
                    options = [eligible[v] for v in [raw]+sorted(retained-{raw})]
                    variables[name].append(options)
    return variables,stats


def rows(tags,listing,groups):
    owner = {slot:k for k,options in enumerate(groups) for slot in options[0]}
    for r,edge in listing:
        a,j,b,i = edge
        touch = [(a,v) for v in range(j-4,j+1)]+[(b,i-5),(b,i-4)]
        options = [groups[k] for k in sorted({owner[x] for x in touch if x in owner})]
        assert prod(map(len,options))<=CAP
        batch = [revise(tags,edge,r,merged(assignment)) for assignment in product(*options)]
        assert (batch[0].x,batch[0].both)==(r.x,r.both)
        yield batch


def cases(tags,test,verbose):
    total = Counter()
    for g,pair in PAIRS.items():
        orig = {key(r):r for r in test[g]}
        cand = candidates(tags,pair)
        target = {e:outcome(e,{},tags) for e in cand}
        lookup = {(a,tags[a].row[j],b,tags[b].row[i]):(a,j,b,i)
                  for a,j,b,i in cand if target[a,j,b,i]>=0}
        assert set(lookup)==set(orig)
        assert all(target[e]==orig[k].y for k,e in lookup.items())
        variables,stats = choices(tags,pair,lookup,target)
        # Same unconstrained circular control as FL56, including every
        # distinct placement, not only the number of alternatives.
        before,_ = domains(tags,pair,cand,target)
        def signature(vs):
            return {tuple(sorted(x.items())) for v in vs for x in v}
        assert signature(before)==signature(variables["circular"])
        total.update(stats)
        if verbose:
            print(g,"screen",dict(stats))
        listing = [(r,lookup[key(r)]) for r in test[g]]
        for mode in MODES:
            groups,width = components(tags,variables[mode],target)
            checks,sides = rebuild(tags,pair,g,listing,groups,orig)
            batch = list(rows(tags,listing,groups))
            can = [any(r.x!=v[0].x for r in v) for v in batch]
            movable = sum(f and v[0].y for f,v in zip(can,batch))
            n = sum(v[0].y for v in batch)
            if verbose:
                print(" ",mode,"runs",len(variables[mode]),"joint",prod(map(len,groups)),
                      "max component",width,"full replays",checks,"changed tags",sides,
                      "movable",sum(can),"returns",movable,"of",n)
            yield g,mode,movable,batch
    assert total["runs"]==113 and total["mixed"]==52


def main(folder,support):
    train,_,tags = load_data(folder)
    test = roster(tags,True)
    stats = {k:[] for k in MODES}
    N = {k:[] for k in MODES}
    for g,arm,movable,batch in cases(tags,test,support):
        N[arm].append(movable)
        if support:
            continue
        d0 = log(1.5)*np.mean([v[0].y*(v[0].x-sum(r.x for r in v)/len(v)) for v in batch])
        other = [r for name in PAIRS if name!=g for r in test[name]]
        measures = []
        for training in (train,other):
            present,shifted = score(training,batch)
            measures.append(float(np.mean(present-shifted)))
        print(g,arm,"D historic %.9f 2019 %.9f count %.9f"%(*measures,d0))
        stats[arm].append(measures)
    assert N["circular"]==[13,5,5,1]
    for mode in MODES:
        ok = sum(N[mode])>=10 and sum(u>0 for u in N[mode])>=3
        print(mode,"movable returns",sum(N[mode]),"support",ok)
        if support:
            continue
        for k,name in enumerate(("historic","2019")):
            v = np.array(stats[mode])[:,k]
            ref = np.mean(np.array(stats["circular"])[:,k])
            assert abs(ref-(.003219736,.003232447)[k])<1e-8
            omission = (v.sum()-v)/3
            passed = sum(v>1e-10)>=3 and min(omission)>1e-10 and v.mean()>=ref/2-1e-10
            print(" ",name,"D %.9f retention %.4f%%"%(v.mean(),100*v.mean()/ref),
                  "omissions"," ".join(f"{z:.9f}" for z in omission),
                  ("pass" if passed else "fail") if ok else "insufficient")


if __name__=="__main__":
    main(Path(sys.argv[1]),"--support" in sys.argv)
