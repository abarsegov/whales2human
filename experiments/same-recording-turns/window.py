"""Decompose the T-5440 projected-turn ordering by file. Derived anchor table only."""
from collections import Counter
import csv
import hashlib
import io
from itertools import combinations, product
import subprocess


PIN = "e125a3f08f54260540172b41083619a02c5d2740"
SHA = "1d9de1fb05b025b2d9898b223c685cc99c72c6036ca84b7a4cb087457fdf737c"
KEYS = ("n25","n80")


def load():
    raw = subprocess.check_output(["git","cat-file","blob",PIN])
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==PIN
    assert hashlib.sha256(raw.replace(b"\r\n",b"\n")).hexdigest()==SHA
    allrows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    assert len(allrows)==len({r["id"] for r in allrows})==35
    roles = [r for r in allrows if r["flag"]!="roles"]
    data = {}
    for r in roles:
        if any(r[k]=="?" for k in ("A","B","overlap")):
            continue
        for k in ("A","B","overlap",*KEYS):
            r[k] = int(r[k])
        r["time"] = float(r["time"])
        a,b = r["judge1"],r["judge2"]
        r["fixed"] = int(a) if a==b and a!="?" else None
        votes = [int(x) for x in (a,b) if x!="?"]
        r["single"] = votes[0] if len(set(votes))==1 else None
        data[r["id"]]=r
    assert len(roles)==28 and len(data)==22
    assert sum(r["fixed"] is not None for r in data.values())==15
    assert sum(r["single"] is None for r in data.values())==2
    return data


def panels(data,mode):
    keep = {i:r for i,r in data.items() if r["fixed"] is not None or mode!="agreed"}
    key = "single" if mode=="single" else "fixed"
    free = sorted(i for i,r in keep.items() if r[key] is None)
    for bits in product((0,1),repeat=len(free)):
        y = {i:r[key] for i,r in keep.items()}
        y.update(zip(free,bits,strict=True))
        yield keep,y


def edges(data,cam,prior):
    ids = sorted(i for i in data if i.startswith(cam))
    fields = ("A","overlap","B") if prior else ("A","overlap")
    return [(i,j) for i,j in combinations(ids,2) if all(data[i][k]==data[j][k] for k in fields)]


def sign(x):
    return (x>0)-(x<0)


def rank(data,comparisons,key,y):
    contributions = [sign(data[i][key]-data[j][key])*(y[i]-y[j]) for i,j in comparisons]
    return sum(contributions),sum(v!=0 for v in contributions)


def recount(data,cam,prior,scope,key,y):
    # Independent per-anchor counting of lower and higher peers.
    total = usable = 0
    for i,r in data.items():
        if not i.startswith(cam) or not y[i]:
            continue
        for j,s in data.items():
            if i==j or not j.startswith(cam):
                continue
            if (r["overlap"],r["A"])!=(s["overlap"],s["A"]) or prior and r["B"]!=s["B"]:
                continue
            if scope!="all" and (scope=="within")!=(r["source"]==s["source"]):
                continue
            total += int(r[key]>s[key])-int(r[key]<s[key])
            usable += int(not y[j] and r[key]!=s[key])
    return total,usable


def gate(future,earlier=None):
    if not future[1] or earlier is not None and not earlier[1]:
        return "unknown"
    return "pass" if future[0]>max(0,earlier[0] if earlier else 0) else "fail"


def joint(states):
    return "fail" if "fail" in states else "unknown" if "unknown" in states else "pass"


def limits(pairs):
    return "/".join(f"{min(v)}..{max(v)}" for v in zip(*pairs))


def report(data,mode,prior):
    panels_list = list(panels(data,mode))
    selected = panels_list[0][0]
    history = {i:r["B"] for i,r in selected.items()}
    n = len(panels_list)
    verdicts = {k:[[] for _ in range(n)] for k in ("all","within","time")}
    for cam in "DM":
        pool = edges(selected,cam,prior)
        within = [(i,j) for i,j in pool if data[i]["source"]==data[j]["source"]]
        across = [e for e in pool if e not in within]
        if mode=="free" and cam=="M":
            print("within Mauritius",prior,*[i+"-"+j for i,j in within])
        if mode=="free":
            assert len(pool)=={("D",False):57,("M",False):9,("D",True):26,("M",True):4}[cam,prior]
        clock = [rank(selected,within,"time",y) for _,y in panels_list]
        for k,(_,y) in enumerate(panels_list):
            assert clock[k]==recount(selected,cam,prior,"within","time",y)
        for key in KEYS:
            by_part = {}
            for scope,pairs in (("all",pool),("within",within),("across",across)):
                past = rank(selected,pairs,key,history)
                assert past==recount(selected,cam,prior,scope,key,history)
                values = []
                for idx,(_,y) in enumerate(panels_list):
                    future = rank(selected,pairs,key,y)
                    assert future==recount(selected,cam,prior,scope,key,y)
                    values.append(future)
                    if scope!="across":
                        verdicts[scope][idx].append(gate(future,None if prior else past))
                by_part[scope] = past,values
                if mode!="single" or scope=="within":
                    print("cell",mode,int(prior),cam,key,scope,"pairs",len(pairs),
                          "past",*past,"future",limits(values))
            for idx in range(n):
                for item in (0,1):
                    v = {s:x[1][idx][item] for s,x in by_part.items()}
                    assert v["all"]==v["within"]+v["across"]
                    assert by_part["all"][0][item]==by_part["within"][0][item]+by_part["across"][0][item]
            acoustic = by_part["within"][1]
            trend = ["unknown" if not a[1] or not t[1] else "pass" if a[0]>abs(t[0]) else "fail"
                     for a,t in zip(acoustic,clock,strict=True)]
            for idx,value in enumerate(trend):
                verdicts["time"][idx].append(value)
            if mode=="free":
                print("trend",int(prior),cam,key,"time",limits(clock),"acoustic",limits(acoustic),
                      "beats abs time",trend.count("pass"),"of",n)
    for k,checks in verdicts.items():
        result = Counter(map(joint,checks))
        print("verdict",mode,int(prior),k,result["pass"],result["fail"],result["unknown"])
        if mode=="free" and k=="all":
            assert result["pass"]==(112 if prior else 104)
        if mode=="single" and k=="all":
            assert result["pass"]==4


def main():
    assert __debug__
    data = load()
    print("cell: mode B-fixed camera detector scope, pair count, prior sum and informative, future sum/informative")
    print("verdict: mode B-fixed scope pass fail unsupported")
    for mode in ("free","single","agreed"):
        for prior in (False,True):
            report(data,mode,prior)
    print("all reference verdicts, per-anchor recounts and partition sums agree")


if __name__=="__main__":
    main()
