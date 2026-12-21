"""Decompose #1034's position-adjusted count. See ornament-residual-plan.md."""
from collections import Counter,defaultdict
import csv
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha256
from math import comb
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace

OUTCOMES = ("end","same","by_end","later")


def read(folder,csvpath,binary):
    p = folder/"ornament_change.py"
    if sha256(p.read_bytes()).hexdigest()!="e46dd4c12f8ea9086dd07fc77fd09bb7f300eee520e7a57991e4b322eb80a308":
        raise ValueError("scorer")
    api = SimpleNamespace(**runpy.run_path(str(p)))
    if api.sha256(csvpath)!=api.SHA_DIALOGUES or api.sha256(binary)!=api.SHA_ORNAMENTS:
        raise ValueError("S01")
    rows = api.load_dialogues(csvpath)
    labels = api.load_labels(binary)  # opcode allowlist only
    with csvpath.open(encoding="utf8",newline="") as f:
        raw = list(csv.DictReader(f))
    assert len(rows)==len(raw)==len(labels) and sum(labels)==151
    blocks = api.file_blocks(rows)
    print("rows",len(raw),"ornaments",sum(labels),"blocks",len(blocks))
    return api,raw,labels,rows,blocks


def independent(api,raw,labels,rows,blocks,different):
    # Trace the first flag change in CSV order, including #1034's
    # exclusion of the final index from the search and control slices.
    base = api.records(rows,labels,blocks,two_roles=different)
    lookup = {r.idx:r for r in base}
    history = defaultdict(list)
    for x in raw:
        history[x["REC"][:6],int(x["Whale"])].append((D(x["TsTo"]),int(x["nClicks"])))
    seq = []
    for i,r in enumerate(raw):
        if (not i or r["REC"][:6]!=raw[i-1]["REC"][:6]
                or float(r["TsTo"])-float(raw[i-1]["TsTo"])>=12):
            seq.append([])
        seq[-1].append(i)
    assert seq==blocks
    cases = []
    for block in seq:
        if D(raw[block[-1]]["TsTo"])==D(raw[block[0]]["TsTo"]):
            continue
        n = len(block)
        paired = [0]*n
        for j,(u,v) in enumerate(zip(block,block[1:])):
            if paired[j] or (different and raw[u]["Whale"]==raw[v]["Whale"]):
                continue
            if float(raw[v]["TsTo"])-float(raw[u]["TsTo"])<2:
                paired[j:j+2] = [1,1]
        for j,i in enumerate(block):
            z = raw[i]
            book,role = z["REC"][:6],int(z["Whale"])
            t,duration = D(z["TsTo"]),D(z["Duration"])
            count = int(z["nClicks"])
            orn = bool(labels[i])
            near = [labels[b] for k,b in enumerate(block) if k<n-1 and -4<=k-j<=3]
            present = orn or (bool(near) and sum(near)==0)
            past = orn or not any(labels[b] for b in block[max(0,j-4):j])
            pos = ("first" if not j else "last" if j==n-1 else "early" if j<4
                   else "late" if n-j<=5 else "middle")
            flips = [v for v in range(j+1,min(j+5,n-1)) if paired[v]!=paired[j]]
            kind = "end" if j==n-1 else "none"
            lag,alt,target,other_rec = None,None,None,False
            if flips:
                target = block[flips[0]]
                nextrow = raw[target]
                other_rec = nextrow["REC"]!=z["REC"]
                if int(nextrow["Whale"])==role:
                    kind = "same"
                else:
                    delta = D(nextrow["TsTo"])-t
                    lag = delta-duration
                    kind = "later" if lag>0 else "by_end"
                    gaps = [D(z[f"ICI{k}"]) for k in range(1,count)]
                    if all(g.is_finite() and g>0 for g in gaps):
                        alt = delta-sum(gaps)
            assert present==(i in lookup)
            if present:
                r = lookup[i]
                assert (r.orn,r.flag,r.pos,r.final,r.change)==(
                    orn,paired[j],pos,j==n-1,kind!="none")
            compatible = any(0<t-s<=10 and nc==count-1 for s,nc in history[book,role])
            cases.append(SimpleNamespace(idx=i,target=target,orn=orn,book=book,day=api.DATES[book],
                    pos=pos,flag=paired[j],published=present,past=past,kind=kind,lag=lag,
                    alt=alt,cross=other_rec,compatible=compatible))
    assert sum(r.published for r in cases)==len(lookup)==len(base)
    if not different:
        assert api.table(base)==(93,57,1524,1461)
    return cases


def exact(tables):
    # Integer convolution. All counts of label allocations are equiprobable
    # conditional on the margins *under this reference model only*.
    ways = [1]
    total,obs,expected = 1,0,F(0)
    for a,b,c,d in tables:
        m,k,n = a+c,a+b,a+b+c+d
        obs += a
        expected += F(k*m,n)
        add = [comb(m,j)*comb(n-m,k-j) for j in range(k+1)]
        assert sum(add)==comb(n,k)
        both = [0]*(len(ways)+k)
        for i,q in enumerate(ways):
            for j,p in enumerate(add):
                both[i+j] += p*q
        total *= sum(add)
        ways = both
    assert total==sum(ways)
    assert F(sum(j*p for j,p in enumerate(ways)),total)==expected
    distance = abs(obs-expected)
    return F(sum(v for j,v in enumerate(ways) if abs(j-expected)>=distance),total)


def compute(rows,day=False):
    groups = defaultdict(list)
    for r in rows:
        groups[(r.pos,r.flag,r.day if day else "")].append(r)
    ans = {}
    for field in (*OUTCOMES,"any","guard"):
        tables = []
        num,den,exp = F(0),F(0),F(0)
        contribution = [F(0),F(0)]
        for group in groups.values():
            flags = [r.kind!="none" if field=="any" else
                     r.lag is not None and r.lag>=D(".25") if field=="guard" else r.kind==field
                     for r in group]
            a = sum(r.orn and f for r,f in zip(group,flags))
            n,k,m = len(group),sum(r.orn for r in group),sum(flags)
            b,c,d = k-a,m-a,n-k-m+a
            tables.append((a,b,c,d))
            num += F(a*d,n)
            den += F(b*c,n)
            exp += F(k*m,n)
            for r,hit in zip(group,flags):
                if r.orn:
                    contribution[int(r.compatible)] += int(hit)-F(m,n)
        x = sum(t[0] for t in tables)
        assert sum(contribution)==x-exp
        ans[field] = SimpleNamespace(o=x,c=sum(t[2] for t in tables),e=exp,res=x-exp,
                         odds=float(num/den) if den else None,parts=contribution,tables=tables)
    for name in ["o","c","e","res"]:
        assert sum(getattr(ans[k],name) for k in OUTCOMES)==getattr(ans["any"],name)
    return ans

def show(title,rows,day=False,detail=False):
    s = compute(rows,day)
    print(title,"labels",sum(r.orn for r in rows),"n",len(rows),
          "residual end,same,by_end,later,total,guard",
          *(round(float(s[k].res),5) for k in (*OUTCOMES,"any","guard")),
          "later MH",s["later"].odds)
    if detail:
        for f,v in s.items():
            print(f,"O/C",v.o,v.c,"E",round(float(v.e),5),"MH",v.odds,
                  "parts unsupported vs compatible",*[round(float(x),5) for x in v.parts])
            if f in ("later","any"):
                print("exact",f,round(float(exact(v.tables)),8))
    return s


def run(*args):
    api,raw,labels,rows,blocks = read(*args)
    data = independent(api,raw,labels,rows,blocks,False)
    pub = [r for r in data if r.published]
    subset = [r for r in pub if r.orn]
    assert len(subset)==150
    for flag in [True,False]:
        q = [r for r in pub if r.orn==flag]
        lag = [r for r in q if r.lag is not None]
        print("ornament",flag,"changes across REC",sum(r.cross for r in q),
              "ties",sum(r.lag==0 for r in lag),"0 to <.25",sum(0<r.lag<D(".25") for r in lag),
              "ICI missing",sum(r.alt is None for r in lag),
              "order differences",sum((r.lag>0)!=(r.alt>0) for r in lag if r.alt is not None))
    print("labels without earlier one fewer",sum(not r.compatible for r in subset))
    print("counterexamples (CSV line, first changed line, lag)",
          [(r.idx+2,r.target+2,str(r.lag)) for r in subset if r.kind=="by_end"][:6])
    v = show("published",pub,detail=True)
    assert v["end"].o==15 and v["same"].o==48 and v["by_end"].o+v["later"].o==30
    dates = sorted({r.day for r in pub})
    assert len(dates)==13
    dev = show("early",[r for r in pub if r.day in api.DEVELOPMENT])
    later = show("later dates",[r for r in pub if r.day not in api.DEVELOPMENT])
    size = Counter(r.book for r in rows)
    keep = {min((b for b in size if api.DATES[b]==d),key=lambda b:(-size[b],b)) for d in dates}
    show("one view",[r for r in pub if r.book in keep])
    show("also stratify date",pub,day=True)
    show("all controls",data)
    show("past exclusion",[r for r in data if r.past])
    both = independent(api,raw,labels,rows,blocks,True)
    show("pairs of two roles",[r for r in both if r.published])
    omit = []
    for d in dates:
        minus = compute([r for r in pub if r.day!=d])
        print("omit",d,"total later",round(float(minus["any"].res),5),
              round(float(minus["later"].res),5))
        omit.append(minus["later"].res)
    checks = [v["any"].res>0 and 2*v["later"].res>=v["any"].res,
              dev["later"].res>0,later["later"].res>0,min(omit)>0,v["guard"].res>0]
    print("criteria",checks,"retains",all(checks))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
