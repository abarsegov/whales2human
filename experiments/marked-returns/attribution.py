"""Accounting for a sign change on the post hoc shared subset."""
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import actual
import history
import weighting


def rebuild(s01,s19):
    _,_,source,_ = actual.forward(Path(s01),Path(s19))
    audit = sys.modules["match_latency_audit"]
    sets = {p:{} for p in history.POLICIES}
    for p,(rows,_) in history.build(audit,[source[k] for k in sorted(source)]):
        sets[p].update((k,v) for k,v in rows.items() if v["target"])
    common = set.intersection(*(set(rows) for rows in sets.values()))
    assert len(common)==596
    return {p:[d[k] for k in sorted(common)] for p,d in sets.items()},audit.m


def design(o):
    return (*o["features"],o["match"])


def ranges(rows,orig,model):
    scores = {}
    cache = {}
    days = sorted({o["date"] for o in orig})
    for vectors,fit,test in product((0,1),repeat=3):
        base = alt = [orig,rows]
        out = []
        for day in days:
            train = [dict(r,y=s["y"]) for r,s in zip(base[vectors],alt[fit],strict=True) if r["date"]!=day]
            held = [o for o in base[vectors] if o["date"]==day]
            values = [o["y"] for o in alt[test] if o["date"]==day]
            key = (day,tuple((design(o),o["y"]) for o in train),tuple(map(design,held)))
            if key not in cache:
                mapping = weighting.predict(model,train,held)
                cache[key] = [mapping[o["aid"],o["pid"]] for o in held]
            out.append(mean((b-y)**2-(f-y)**2 for (b,f),y in zip(cache[key],values,strict=True)))
        scores[vectors,fit,test] = mean(out)
        print("cell",vectors,fit,test,f"{mean(out):.10f}","by date",*(f"{v:.9f}" for v in out))
    s,t,u,v = (scores[p] for p in ((0,0,0),(0,0,1),(0,1,1),(1,1,1)))
    direct,refit,predictors = t-s,u-t,v-u
    assert abs(direct+refit+predictors-(v-s))<1e-10
    print("original direct refit predictors final",*(f"{z:.10f}" for z in (s,direct,refit,predictors,v)))
    return s,t,v


def main(s01,s19):
    assert __debug__
    panels,m = rebuild(s01,s19)
    original = panels["omit","omit"]
    for drop in (False,True):
        def select(items):
            return [r for r in items if not drop or r["date"]!="20140429"]
        ref = select(original)
        print("drop April 29",drop,"n",len(ref),"dates",sorted(Counter(o["date"] for o in ref).items()))
        known = {}
        for p,allrows in panels.items():
            rows = select(allrows)
            changes = Counter()
            for a,b in zip(ref,rows,strict=True):
                if design(a)!=design(b):
                    changes[a["date"],"predictors"]+=1
                if (a["target"],a["y"])!=(b["target"],b["y"]):
                    changes[a["date"],"outcome"]+=1
                if a["rows"][:3]!=b["rows"][:3]:
                    changes[a["date"],"history IDs"]+=1
            vector = tuple((design(o),o["y"]) for o in rows)
            print("policy",*p,sorted(changes.items()))
            if vector in known:
                previous,(s,t,v) = known[vector]
                print("equal model inputs and outcomes to",*previous)
            else:
                s,t,v = ranges(rows,ref,m)
                known[vector] = p,(s,t,v)
            if not drop:
                assert abs(s-.0031470149)<1e-8
                assert abs(v-(s if p[1]=="omit" else -.0030460755))<1e-8
            print("sign flip direct and final",s*t<0,s*v<0)


if __name__=="__main__":
    main(*sys.argv[1:])
