"""T-380 fixed outcomes when each subset of three shape exclusions retains its onset."""
from bisect import bisect_left
from collections import defaultdict
import csv
from decimal import Decimal as D
from itertools import product
import math
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import actual as a

LINES = (52,129,3514)


def common(x,y):
    n = 0
    for u,v in zip(a.clicks(x),a.clicks(y)):
        if abs((u-a.clicks(x)[0])-(v-a.clicks(y)[0]))>a.PAD:
            break
        n += 1
    return n


def inspect(source,retag):
    ledger = list(csv.DictReader(a.blob(a.PAIRS).decode().splitlines()))
    links = {}
    for i in LINES:
        s = source[i]
        def near(x,y):
            return x["REC"][:6]==y["Tag"] and a.number(y["TsTo"]) is not None and abs(D(x["TsTo"])-D(y["TsTo"]))<=a.PAD
        hits = [j for j,r in retag.items() if near(s,r)]
        print("onset",i,"candidates",hits)
        for j in hits:
            t = retag[j]
            back = [k for k,x in source.items() if near(x,t)]
            agree = a.role(s)==a.role(t)
            rel = abs(D(s["TsTo"])-D(t["TsTo"]))
            n = 0
            for x,y in zip(a.clicks(s),a.clicks(t)):
                if abs(x-y)>a.PAD:
                    break
                n += 1
            gaps = [abs(u-v) for u,v in zip(
                [q-p for p,q in zip(a.clicks(s),a.clicks(s)[1:])],
                [q-p for p,q in zip(a.clicks(t),a.clicks(t)[1:])])]
            print("second",j,"reverse",back,"role",agree,"onset abs ms",float(1000*rel),
                  "counts",len(a.clicks(s)),len(a.clicks(t)),"prefix",n,
                  "gap mismatches",sum(v>a.PAD for v in gaps))
            if hits==[j] and back==[i] and agree:
                links[i] = j
        mates = set()
        for r in ledger:
            if r["table"]!="dialogues":
                continue
            x,y = int(r["line"]),int(r["other_line"])
            if i in (x,y):
                mates.add(y if i==x else x)
        print("other tag ledger",i,sorted(mates))
        for k in sorted(mates):
            print("relative prefix",i,k,common(s,source[k]),"counts",len(a.clicks(s)),len(a.clicks(source[k])))
    return links


def uid(o):
    return o["aid"],o["pid"]


def restore(panel,source,choice,negative=False):
    full,inserted = defaultdict(list),[]
    for i,s in source.items():
        if i in LINES and i not in choice:
            continue
        t = float(s["TsTo"])
        if s["REC"][:6]=="sw106a" and t>30625:
            continue
        role = "unused" if negative and i in LINES else s["Whale"]
        full[s["REC"],role].append((t,i))
        if i in LINES:
            inserted.append((s["REC"],role,t,i))
    for v in full.values():
        v.sort()
    changes = {}
    for o in panel:
        rec,role,t,u,x = (o[k] for k in ("rec","role","t","u","x"))
        table = full[rec,role]
        j = bisect_left(table,(t,))
        new = table[j] if j<len(table) and table[j][0]<=u+10 else None
        old = (x.start,x.row) if x else None
        additions = [(v,i) for h,b,v,i in inserted if h==rec and b==role and t<=v<=u+10]
        assert min(additions+([old] if x else []),default=None)==new
        if old!=new:
            assert new[1] in choice and uid(o) not in changes
            changes[uid(o)] = new
    return changes


def evaluate(rows,changes):
    by = defaultdict(list)
    for o in rows:
        y = math.log(changes[uid(o)][0]-o["u"]) if uid(o) in changes else o["y"]
        by[o["date"]].append((o["base"]-y)**2-(o["full"]-y)**2)
    means = {d:mean(v) for d,v in by.items()}
    return mean(means.values()),means


def main(s01,s19):
    assert __debug__
    scores,opened,left,right = a.forward(Path(s01),Path(s19))
    decisions = scores+opened
    assert len({uid(o) for o in decisions})==1256
    links = inspect(left,right)
    triples = a.join(a.triple(left,True),a.triple(right,False),0)
    bad,_ = a.flags()
    first = {}
    for o in sorted(scores,key=lambda z:(z["t"],z["aid"])):
        first.setdefault(o["x"].row,o)
    assert len(first)==397
    for mask in product((0,1),repeat=3):
        pick = [i for i,v in zip(LINES,mask,strict=True) if v]
        changes = restore(decisions,left,pick)
        assert not restore(decisions,left,pick,True)
        result,dates = evaluate(scores,changes)
        view = evaluate(first.values(),changes)[0]
        n = sum(uid(o) in changes for o in scores)
        print("subset",pick,"earlier scored",n,"new unresolved",len(changes)-n,
              "gain",f"{result:.10f}","first",f"{view:.10f}")
        if not pick:
            assert not changes and abs(result+.00159491)<1e-8
            original = dates
        if pick!=list(LINES):
            continue
        days = set()
        for o in decisions:
            if uid(o) not in changes:
                continue
            t,i = changes[uid(o)]
            s = left[i]
            assert s["REC"]==o["rec"] and a.role(s)==a.number(o["role"])
            state,key = a.anchor(o,triples,left,right,bad)
            same = state=="ok" and i in links and key==a.block(right[links[i]])+(a.role(right[links[i]]),)
            print("change",o["date"],"A P",*uid(o),"X",o["x"].row if o["x"] else "-",
                  "to",i,"old",f"{o['latency']:.6f}" if o["x"] else "-","new",f"{t-o['u']:.6f}",
                  "second listing same block and role",same)
            if o["x"]:
                days.add(o["date"])
        for d in sorted(days):
            other = mean(v for k,v in dates.items() if k!=d)
            print("date old new excluding",d,*(f"{v:.10f}" for v in (original[d],dates[d],other)))
    print("all full-list, minimum and absent-role checks passed")


if __name__=="__main__":
    main(*sys.argv[1:])
