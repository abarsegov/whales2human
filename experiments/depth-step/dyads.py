"""FL35. Joint continuation and competition from switched endpoint labels."""
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from earlier_pairs import HERE, collect, compatible, digest
from follow import WINDOWS, match_half
from prefix import build, thin, S, C3
from instrument import one_to_one


class Half(NamedTuple):
    passed: bool
    bins: tuple
    at384: tuple
    at705: tuple


def hits(p,i,j,k,h,rot=0):
    """i indexes 705, j indexes 384 direction, k indexes the retained lag."""
    start,end = WINDOWS[h]
    ident = p.key[3+i]
    axis,delay = p.links[j].axis,p.links[k].twice
    x,y = p.x,p.y
    q = thin(y.subset((y.track==ident)&(y.time>=start*S)&(y.time<end*S)))
    offset = 2*x.time-2*start*S-delay
    valid = (offset>=0)&(offset<56*S)
    sub = x.subset(valid)
    z = thin(sub.subset(sub.axis @ np.array(axis)>C3))
    tx = (2*z.time-2*start*S-delay+2*rot*S)%(56*S)
    ty = 2*(q.time-start*S)
    ix = dict(zip(tx,z.number))
    iy = dict(zip(ty,q.number))
    assert len(ix)==len(tx) and len(iy)==len(ty)
    matches = list(one_to_one(sorted(ix),sorted(iy),-30000,30001))
    span = matches[-1][1]-matches[0][1] if matches else 0
    good = len(matches)>=5 and span>=8*S
    times = Counter(b//(14*S) for _,b in matches)
    out = Half(good,tuple(times[n] for n in range(4)),
               tuple(int(ix[a]) for a,b in matches),tuple(int(iy[b]) for a,b in matches))
    if i==j==k:
        check = match_half(x,y,ident,p.links[i],start,end,rot)
        assert (good,out.at384,span)==check
    return out


def together(a,b):
    return a.passed and b.passed and any(min(s,t)>=2 for s,t in zip(a.bins,b.bins))


def trial(p):
    native = [[hits(p,i,i,i,h) for i in range(2)] for h in range(2)]
    for field in ("at384","at705"):
        sets = [set(getattr(a,field)) for row in native for a in row]
        assert len(set.union(*sets))==sum(map(len,sets))
    both = all(a.passed for row in native for a in row)
    active = all(together(*row) for row in native)
    swaps = [[hits(p,i,1-i,i if keep else 1-i,h).passed for i in range(2)]
             for h in range(2) for keep in (False,True)]
    flag,exchange = any(map(any,swaps)),any(map(all,swaps))
    controls = tuple(all(together(hits(p,i,i,i,h,rot),native[h][1-i]) for h in range(2))
                     for i in (0,1) for rot in (9,-9))
    result = p.measured,both,active,flag,exchange,active and not flag,*controls
    return result,native,swaps


def run(cases):
    pairs,rows = collect(cases)
    assert "locked pairs "+digest(pairs) in (HERE/"earlier_pairs.txt").read_text().splitlines()
    return pairs,rows,{k:trial(v) for k,v in pairs.items()}

def report(pairs,rows,ev):
    def summarize(label,group):
        values=[ev[k][0] for k in group]
        kept=[pairs[k] for k in group if ev[k][0][5]]
        flags=[sum(x[i] for x in values) for i in range(1,10)]
        dates=len({p.day for p in kept})
        ok=2*len(kept)>=len(group) and len(kept)>max(flags[-4:])
        print(label,len(group),*flags,len({p.key[1] for p in kept}),dates,
              len({p.pair for p in kept}),int(ok))
        return ok,dates

    print("group n both coactive ambiguous exchanged success small+ small- large+ large- files days pairs threshold")
    gates=[]
    for e in (False,True):
        for ok in (True,False):
            tag=f"echo{int(e)}-measured{int(ok)}"
            group=[k for k,p in pairs.items() if k[0]==e and p.measured==ok]
            passed,ndays=summarize(tag,group)
            checks=[passed,ndays>=3]
            for block in sorted({pairs[k].block for k in group}):
                keep=[k for k in group if pairs[k].block!=block]
                checks.append(summarize("omit-"+block,keep)[0])
            early={}
            for k in group:
                early.setdefault(pairs[k].pair,k)
            summarize("first-only",list(early.values()))
            if ok:
                gates.append(all(checks))
            count=Counter(sum(a.passed for row in ev[k][1] for a in row) for k in group)
            print("0 through 4 half passes",*(count[i] for i in range(5)))
            print("mixed successes/keys",sum(ev[k][0][5] and len(set(pairs[k].labels.values()))>1 for k in group),
                  sum(len(set(pairs[k].labels.values()))>1 for k in group))
            for success in (True,False):
                examples=[k for k in group if ev[k][0][5]==success]
                if not examples:
                    continue
                key=examples[0]
                value,native,swaps=ev[key]
                print("pass" if success else "fail",*key[1:],
                      "bins",*[",".join(map(str,a.bins))+("/Y" if a.passed else "/N") for row in native for a in row],
                      "cross",*["".join(str(int(x)) for x in row) for row in swaps])
        for field in ("at384","at705"):
            bymark=defaultdict(set)
            for key,(_,native,_) in ev.items():
                if key[0]!=e:
                    continue
                for halves in native:
                    for i,half in enumerate(halves):
                        for mark in getattr(half,field):
                            bymark[mark].add((key,key[3+i]))
            dup=[s for s in bymark.values() if len(s)>1]
            print("echo",int(e),field,"unique",len(bymark),"repeated",len(dup),
                  "multiple file/minute/ID",sum(len({(k[1],k[2],i) for k,i in uses})>1 for uses in dup))
    stable=set()
    for ok in (True,False):
        common=[k for k,p in pairs.items() if not k[0] and p.measured==ok and (True,*k[1:]) in pairs]
        agree=[k for k in common if compatible(pairs[k],pairs[True,*k[1:]])]
        good=[k for k in agree if ev[k][0][5] and ev[True,*k[1:]][0][5]]
        stable.update(good)
        print("measured",int(ok),"shared consistent survived files days blocks",
              len(common),len(agree),len(good),len({k[1] for k in good}),
              len({pairs[k].day for k in good}),len({pairs[k].block for k in good}))
    print("group measured rows earlierAny any all")
    for e in (False,True,None):
        for ok in (True,False):
            group=[v for (ee,_),v in rows.items() if ee==bool(e) and v[0]==ok]
            def count(k):
                return k in stable if e is None else ev[k][0][5]
            quantities=[sum(count(k) for k in m.values()) for _,_,m in group]
            before=sum(any((True,*k[1:]) in pairs and compatible(pairs[k],pairs[True,*k[1:]])
                           for k in m.values()) if e is None else bool(m) for _,_,m in group)
            print("joint" if e is None else str(int(e)),int(ok),len(group),before,sum(bool(t) for t in quantities),
                  sum(t==len(peers) for t,(_,peers,_) in zip(quantities,group,strict=True)))
    print("primary gates",*map(int,gates),"common",all(gates))


if __name__=="__main__":
    report(*run(build()))
