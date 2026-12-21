"""A weight and selection check. No direct loading of serialized objects."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
script = HERE/"ornament_joins.py"
if sha256(script.read_bytes()).hexdigest()!="be0ad4dffaba977b5de96d889cd4049ed24f8b4d53cb687c3bf9e9104b6005be":
    raise ValueError(script.name)
select = runpy.run_path(str(script))["select"]


def nearest(risks):
    by = {}
    for r in risks:
        if r.opening not in by or by[r.opening].idx<r.idx:
            by[r.opening] = r
    assert len(by)==len(set(r.opening for r in risks))
    return list(by.values())


def label(rows,risks):
    by = defaultdict(list)
    for x in rows:
        by[x["book"],x["role"]].append(x)
    for r in risks:
        x,a = rows[r.idx-2],rows[r.opening-2]
        assert x["line"]==r.idx and a["line"]==r.opening and x["role"]==a["role"]
        prior = [z for z in by[x["book"],x["role"]] if 0<x["time"]-z["time"]<=10]
        z = max(prior,key=lambda q:(q["time"],q["line"]),default=None)
        r.back_ok = int(z is not None and z["end"]<=x["time"])
        r.back = int(bool(r.back_ok) and int(z["nClicks"])+1==int(x["nClicks"]))
        r.ahead = int(0<a["time"]-x["time"]<=10 and int(a["nClicks"])+1==int(x["nClicks"]))


def support(rows):
    table = defaultdict(list)
    for r in rows:
        table[r.opening].append(r)
    print("uses",len(rows),"openings",len(table),"mixed",
          sum(len(set(r.y for r in v))>1 for v in table.values()),
          "discordant joins",sum(len(set(r.hit for r in v))>1 for v in table.values()))
    for y in [0,1]:
        for h in [0,1]:
            sizes = [sum(r.y==y and r.hit==h for r in v) for v in table.values()]
            print("mark hit",y,h,"multiplicity",sorted(Counter(x for x in sizes if x).items()))


def show(name,rows,feature="y",byday=False,unit=False,ref=None,report=True,detail=False):
    mult = Counter(r.opening for r in rows)
    tables = defaultdict(Counter)
    for r in rows:
        key = (r.key[0],r.key[1],r.step,r.day if byday else None)
        y = getattr(r,feature)
        tables[key][y,r.hit] += F(1,mult[r.opening] if unit else 1)
    total = Counter()
    step = defaultdict(Counter)
    rates = {}
    for key,t in sorted(tables.items()):
        a,b,c,d = [t[x] for x in [(1,1),(1,0),(0,1),(0,0)]]
        n1,n0 = a+b,c+d
        rate = F(a+c,n1+n0)
        rates[key] = rate
        rec = dict(n1=n1,n0=n0,h1=a,h0=c,e=rate*n1,sup=n1 if n0 else 0,
                   old=(ref[key] if ref is not None else rate)*n1)
        total.update(rec)
        step[key[2]].update(rec)
        if detail and n1 and n0<5:
            print("sparse: pos, flag, step, day",key,"A/N and C/N",a,n1,c,n0)
    if unit:
        assert total["n1"]+total["n0"]==len(mult)
    if detail:
        for j,t in sorted(step.items()):
            print("step",j,"A/N and C/N",float(t["h1"]),float(t["n1"]),
                  float(t["h0"]),float(t["n0"]),"E",round(float(t["e"]),6))
    res = total["h1"]-total["e"]
    if report:
        print(name,"exposed h/n control h/n supported E residual",
              *[round(float(total[k]),6) for k in ["h1","n1","h0","n0","sup","e"]],
              round(float(res),6))
        if ref is not None:
            print("at original rates",round(float(total["h1"]-total["old"]),6),
                  "change replacing rates",round(float(total["old"]-total["e"]),6))
    return res,rates


def run(path):
    raw,pub,allrows,_ = select(path)
    label(raw,allrows)
    support(pub)
    support(allrows)
    base,ref = show("published",pub)
    assert abs(float(base)-7.78602)<1e-5
    fractional = show("fractional",pub,unit=True,ref=ref,detail=True)[0]
    dedup = nearest(pub)
    closest = show("nearest published",dedup,ref=ref,detail=True)[0]
    assert abs(float(closest)-.09389)<1e-5
    choices = nearest(allrows)
    print("nearest all prior comparison available",sum(r.back_ok for r in choices),
          "author/back/ahead overlaps",sorted(Counter((r.y,r.back,r.ahead) for r in choices).items()))
    show("select then filter",[r for r in choices if r.pub])
    days = sorted(set(x["day"] for x in raw))
    size = Counter(x["book"] for x in raw)
    keep = {min({x["book"] for x in raw if x["day"]==d},key=lambda k:(-size[k],k)) for d in days}
    checks = [fractional>base/2,closest>base/2]
    for key in ["y","back","ahead"]:
        show("nearest all "+key,choices,key)
        z = show("add date "+key,choices,key,byday=True)[0]
        if key=="ahead":
            continue
        checks.append(z>0)
        for dev in [True,False]:
            q = [r for r in choices if (r.day<="2015-03-31")==dev]
            checks.append(show("dev "+str(dev),q,key)[0]>0)
        show("one view",[r for r in choices if r.book in keep],key)
        skip = [show("",[r for r in choices if r.day!=d],key,report=False)[0] for d in days]
        print("omissions",round(float(min(skip)),6),round(float(max(skip)),6))
    print("criteria",checks,"retains",all(checks))


if __name__=="__main__":
    run(Path(sys.argv[1]))
