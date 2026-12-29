"""Follow a prefix-locked axis and lag, with separate post and pre challenges."""
import sys
from collections import Counter
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prefix import C3, S, build, frozen_hash, subset, stamp_key, fingerprint, attached, thin
from instrument import one_to_one
from roster import HERE

WINDOWS = ((2,30),(30,58))


def match_half(x,y,ident,edge,lo,hi,shift):
    left = thin(y.subset((y.track==ident) & (y.time>=lo*S) & (y.time<hi*S)))
    origin = 2*lo*S+edge.twice
    width = 2*(hi-lo)*S
    mask = (2*x.time>=origin) & (2*x.time<origin+width)
    rec = x.subset(mask)
    axis = np.array(edge.axis)
    right = thin(rec.subset(rec.axis @ axis > C3))
    # Exact half-microsecond coordinates allow ties at the inclusive tolerance.
    u = ((2*right.time-origin+2*shift*S)%width) + 2*lo*S
    ids = dict(zip(map(int,u),map(int,right.number)))
    hits = list(one_to_one(np.sort(u), 2*left.time, -30000,30001))
    span = hits[-1][1]-hits[0][1] if hits else 0
    return len(hits)>=5 and span>=8*S,tuple(ids[t] for t,s in hits),span


def observe(group):
    for key,r,m,x,y in group:
        result = dict(row=r,pre=r["b"] in m[0],two=False,first=False,last=False,any=False,
                      plus=False,minus=False,peer=False,allpeers=False,used=(),before=(),hits="-")
        if result["pre"]:
            edge = m[0][r["b"]]
            result["link"] = edge
            result["before"] = edge.used
            k = attached(r,m[0])
            result["peer"],result["allpeers"] = k>0,k==len(r["peers"])
            for rot,col in ((0,"two"),(9,"plus"),(-9,"minus")):
                h = [match_half(x,y,r["b"],edge,i,j,rot) for i,j in WINDOWS]
                result[col] = all(z[0] for z in h)
                if rot==0:
                    result["first"],result["last"] = h[0][0],h[1][0]
                    result["any"] = any(v[0] for v in h)
                    result["used"] = h[0][1]+h[1][1]
                    result["hits"] = "/".join(f"{len(v[1])}@{v[2]/(2*S):.6f}" for v in h)
        yield result


def report(label,items):
    cohort = [z for z in items if z["two"]]
    kept = [z["row"] for z in cohort]
    print(label,len(items),*(sum(x[k] for x in items) for k in
          ("pre","first","last","any","two","plus","minus")),
          sum(z["peer"] for z in cohort),sum(z["allpeers"] for z in cohort),
          len({r["file"] for r in kept}),len({(r["file"],r["b"]) for r in kept}),
          len({(r["file"],r["m"]) for r in kept}),len({r["day"] for r in kept}))


def main():
    cases = build()
    digest = frozen_hash(cases)
    prior = (HERE/"prefix.txt").read_text().splitlines()
    assert "preselection "+digest in prior
    print("preselection",digest)
    print("group n pre first second either both +9 -9 bothWithPeer bothWithAll files tracks windows days")
    all_groups = {}
    passes = []
    for echo in (False,True):
        for measured in (True,False):
            group = subset(cases,echo,measured)
            items = list(observe(group))
            all_groups[echo,measured] = {stamp_key(z["row"]):z for z in items}
            assert len(items)==len(all_groups[echo,measured])
            movers = [z["row"] for z in items if z["two"]]
            linked = [z["row"] for z in items if z["pre"]]
            assert "pre keys "+fingerprint(linked) in prior
            report(f"echo{int(echo)}-measured{int(measured)}",items)
            print("both keys",fingerprint(movers))
            for block in sorted({z["row"]["block"] for z in items}):
                report("only-"+block,[z for z in items if z["row"]["block"]==block])
                report("omit-"+block,[z for z in items if z["row"]["block"]!=block])
            if measured:
                rotations = [sum(r["b"] in m[k] for _,r,m,_,_ in group) for k in (9,-9)]
                passes.append(2*len(movers)>=len(items) and len({r["day"] for r in movers})>=3 and
                              len(linked)>max(rotations) and
                              len(movers)>max(sum(z[k] for z in items) for k in ("plus","minus")))
            for label,passed in (("hit","two"),("lost","pre")):
                witness = next((z for z in items if z[passed] and (passed=="two" or not z["two"])),None)
                if witness:
                    print(label,stamp_key(witness["row"]),"d_us",witness["link"].twice/2,
                          "hits@span",witness["hits"])
        union = [z for (e,_),group in all_groups.items() if e==echo for z in group.values()]
        prefix = Counter(i for z in union for i in z["before"])
        later = Counter(i for z in union for i in z["used"])
        print("repeated 384 rows within prefix, within post, and across prefix/post",
              sum(c>1 for c in prefix.values()),sum(c>1 for c in later.values()),len(set(prefix)&set(later)))
    for measured in (True,False):
        a,b = [all_groups[e,measured] for e in (False,True)]
        stable = []
        assert set(a)==set(b)
        for key in sorted(a):
            if a[key]["pre"] and b[key]["pre"]:
                x,y = a[key]["link"],b[key]["link"]
                if np.dot(x.axis,y.axis)>C3 and abs(x.twice-y.twice)<=30000:
                    stable.append(key)
        both = [k for k in stable if a[k]["two"] and b[k]["two"]]
        print("measured",int(measured),"stable prefix",len(stable),"stable both",len(both))
        print("stable both keys",fingerprint([a[k]["row"] for k in both]))
    print("broad support",all(passes))


if __name__=="__main__":
    main()
