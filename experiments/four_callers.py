"""Cross-recorder audit of PR #1050's four disagreements, using source line IDs."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import median
import sys

PINS = {"trio_replies.py":"d543aad48a4660c31224a310afc501d87bda896987526cdbfaa343cd425c4bd2",
        "caller_replies.py":"871494e8efc0c6b7d4900f8e3b63bf419d2b8b51ac85498caff0e4b03660eac2"}
ANCHORS = {343,493,498,3539}


def tag(r):
    return r.get("Tag", r["REC"][:6])


def pulses(r):
    return tuple(F(r[f"IPI{j}"] or 0) for j in range(1,41))


def gaps(r):
    return tuple(F(r[f"ICI{j}"]) for j in range(1,int(r["nClicks"])))


def key(r):
    if int(r["nClicks"])>41:
        return None
    return tag(r),F(r["TsTo"]),gaps(r)


def classify(series):
    med = []
    for r in series:
        good = [x for x in pulses(r) if x>0 and x!=65535]
        if len(good)<3:
            return "unresolved"
        med.append(median(good))
    if min(abs(x-y) for i,x in enumerate(med[:3]) for y in med[:i])<=F(1,10):
        return "unresolved"
    rank = sorted((abs(v-med[3]),i) for i,v in enumerate(med[:3]))
    return "ABC"[rank[0][1]] if rank[0][0]<=F(1,20) and rank[1][0]>F(1,10) else "unresolved"


def roster(folder,s01,s19):
    for f,h in PINS.items():
        if sha256((folder/f).read_bytes()).hexdigest()!=h:
            raise ValueError(f)
    sys.path.insert(0,str(folder.resolve()))
    import trio_replies as tr
    import caller_replies as cr

    class Data:
        def __truediv__(self,k):
            return {"S01/sperm-whale-dialogues.csv":s01,"S19A/retagged.csv":s19}[k]

    x = tr.read(s01,tr.S01)
    a,b = dict(x),dict(tr.read(s19,tr.S19A))
    issued,cases,_ = tr.collect(x,tr.DEV,"dev")
    assert (len(issued),len(cases))==(186,52)
    _,mapping = cr.link(Data())
    idx = defaultdict(list)
    counts = Counter(key(r) for r in a.values())
    for i,r in b.items():
        idx[key(r)].append(i)
    pairs = {i:idx[k][0] for i,r in a.items()
             if (k:=key(r)) and counts[k]==len(idx[k])==1}
    assert pairs=={k:v[0] for k,v in mapping.items()} and len(pairs)==3670
    found = {}
    why = Counter()
    for v in cases:
        ids = tuple(c.line for c in (v.a,v.b,v.c,v.target))
        label = cr.audit(ids,mapping,v.outcome)
        why[label] += 1
        if all(i in mapping for i in ids):
            independent = classify([b[pairs[i]] for i in ids])
            assert (independent in ("B","C") and independent!=v.outcome)==(label=="opposite")
        if label=="opposite":
            print("decision",v.a.line,"label",v.outcome,"profile",independent)
            found[v.a.line] = ids
    assert set(found)==ANCHORS and why["missing-or-multiple"]==4
    print("audit",dict(why))
    for anchor,ids in sorted(found.items()):
        for role,i in zip("ABCY",ids,strict=True):
            j,ipi = mapping[i]
            r = b[j]
            assert F(r["TsTo"])==F(a[i]["TsTo"])
            print("row",anchor,role,i,j,tag(r),r["TsTo"],r["nClicks"],r["Whale"],r["Focal"],f"{ipi:.6f}")
    return a,b,pairs,found


def view(table,data,focus,quartets):
    for home in sorted({tag(data[i]) for i in focus}):
        records = {i:r for i,r in data.items() if tag(r)[:5]==home[:5]
                   and 2<=int(r["nClicks"])<=41}
        pattern = {i:gaps(r) for i,r in records.items()}
        times = {i:F(r["TsTo"]) for i,r in records.items()}
        others = sorted({tag(r) for r in records.values()}-{home})
        these = {i for i in focus if tag(data[i])==home}
        print(table,home,"other tags",others,"focus",sorted(these),
              "below five",sorted(i for i in these if int(data[i]["nClicks"])<5))
        left = [i for i in records if tag(records[i])==home]
        for other in others:
            right = [i for i in records if tag(records[i])==other]
            for desc,tol,cut in (("full",2,None),("first5",2,4),("loose",5,None)):
                graph = defaultdict(list)
                for i in left:
                    p = pattern[i][:cut]
                    for j in right:
                        q = pattern[j][:cut]
                        if (cut is None or len(p)==4) and len(p)==len(q) and all(abs(u-v)<=F(tol,1000) for u,v in zip(p,q)):
                            graph[i].append(j)
                            graph[j].append(i)
                hits = [(i,j) for i in left for j in graph[i] if len(graph[i])==len(graph[j])==1]
                if desc=="full":
                    offsets = {i:times[j]-times[i] for i,j in hits if len(pattern[i])>=4}
                    def mode(exclude):
                        freq = Counter(round(x) for i,x in offsets.items() if i not in exclude)
                        best = freq.most_common(2)
                        if best and best[0][1]>=5 and (len(best)==1 or best[1][1]<best[0][1]):
                            return best[0]
                        return None
                    print(table,home,other,"reciprocal",len(hits),"mode",mode(set()),
                          "outside all",mode(these))
                for i in sorted(these):
                    if desc!="full" and not graph[i]:
                        continue
                    print(table,desc,i,"candidates",graph[i])
                    for j in graph[i]:
                        x,y = records[i],records[j]
                        delta = times[j]-times[i]
                        omit = set().union(*(set(q) for q in quartets if i in q))
                        clock = mode(omit)
                        same = pattern[i]==pattern[j]
                        copy = pulses(x)==pulses(y) if "IPI1" in x else None
                        reciprocal = (i,j) in hits
                        aligned = clock is not None and abs(delta-clock[0])<=1
                        print("match",i,j,"offset",float(delta),"mutual",reciprocal,
                              "clock",clock,"aligned",aligned,"gap_equal",same,"pulse_equal",copy,
                              "wearer",x.get("Focal"),y.get("Focal"))
                        if desc=="full":
                            around = sorted((abs(times[i]-times[k]),k,float(times[k]-times[i]),
                                             float(offsets[k])) for k in offsets if k not in omit)[:4]
                            print("other links near",i,[r[1:] for r in around])


def run(*args):
    a,b,pairs,found = roster(*args)
    groups = list(found.values())
    want = set().union(*groups)
    view("S01",a,want,groups)
    view("S19A",b,{pairs[i] for i in want},[tuple(pairs[i] for i in g) for g in groups])


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
