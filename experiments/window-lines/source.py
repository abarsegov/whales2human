"""WLR29-06. Read only S01, S19A, S01 DominicaCodas and S91B XML."""
from pathlib import Path
from decimal import Decimal as D
from itertools import accumulate
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import hashlib
import csv
import sys


def checked(path,sha):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
    return path


def table(path,sha):
    with checked(path,sha).open(encoding="utf-8-sig",newline="") as f:
        return dict(enumerate(csv.DictReader(f),2))


def excel(path):
    ns="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    with ZipFile(path) as z:
        texts=["".join(v.itertext()) for v in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        with z.open("xl/worksheets/sheet1.xml") as f:
            for event,row in ET.iterparse(f):
                if row.tag!=ns+"row":
                    continue
                obj={}
                for c in row:
                    name=c.get("r").rstrip("0123456789")
                    val=c.findtext(ns+"v")
                    if val is not None:
                        obj[name]=texts[int(val)] if c.get("t")=="s" else val
                i=int(row.get("r"))
                if i==1:
                    keys=obj
                    assert [keys[k] for k in ("A","C","E","BB","BD","BE")]==[
                        "codaNUM2018","nClicks","ICI1","Whale","TsTo","Tag"]
                else:
                    yield i,{keys[k]:v for k,v in obj.items() if k in keys}
                row.clear()


def number(r):
    return int(D(r["nClicks"]))


def gaps(r):
    return [D(r["ICI"+str(k)]) for k in range(1,number(r))]


def clock(r):
    return list(accumulate(gaps(r),initial=D(r["TsTo"])))


def delta(a,b):
    assert len(a)==len(b)
    return max(abs(x-y) for x,y in zip(a,b))


def centered(x):
    return [t-x[0] for t in x]


def ms(t):
    return round(float(t*1000),5)


def match(r, t):
    return [(i,z) for i,z in relevant if D(z["Whale"])==D(r["Whale"])
            and abs(D(z["TsTo"])-t)<=D(".002")]


d,a,c,w=map(Path,sys.argv[1:])
dialogue=table(d,"1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
calls=table(a,"17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
catalog=table(c,"53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
work=checked(w,"88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d")
allrows=list(excel(work))
relevant=[(i,z) for i,z in allrows if z.get("Tag")==calls[3228]["Tag"] and z.get("TsTo") and z.get("Whale")]
for line in (3228,3229,3230):
    source=calls[line]
    time_matches=match(source,D(source["TsTo"]))
    key=D(source["codaNUM2018"])
    id_matches=[(i,z) for i,z in allrows if z.get("codaNUM2018") and z["codaNUM2018"].replace(".","").isdigit() and D(z["codaNUM2018"])==key]
    print("line",line,"workbook onsets",[i for i,_ in time_matches],"key",[i for i,_ in id_matches])
    if len(time_matches)!=1:
        print("abstain")
        continue
    i,r=time_matches[0]
    print("workbook count",number(r),"S19A count",number(source))
    if number(r)!=number(source): continue
    x,y=clock(r),clock(source)
    print("max absolute mark mismatch (ms)",ms(delta(x,y)))
    ref=[(i,z) for i,z in catalog.items() if z["codaNUM2018"] and D(z["codaNUM2018"])==key]
    print("catalog matches",[(j,number(z),ms(delta(gaps(z),gaps(r))) if number(z)==number(r) else None) for j,z in ref])
    if line==3228:
        parts=[(3132,x[:9]),(3134,x[9:16]),(3135,x[16:])]
    else:
        parts=[(3133 if line==3229 else 3136,x)]
    for label,part in parts:
        v=dialogue[label]
        assert v["REC"][:6]==r["Tag"] and D(v["Whale"])==D(r["Whale"])
        u=clock(v)
        per=[]
        for t in [part[0],u[0]]:
            hits=match(r,t)
            same=sum(number(z)==len(part) and delta(centered(clock(z)),centered(part))<=D(".002")
                     for _,z in hits)
            per.append((len(hits),same))
        print("dialogue",label,"start later ms",ms(u[0]-part[0]),"centered max ms",
              ms(delta(centered(u),centered(part))),"workbook (starts,whole parts)",per)
