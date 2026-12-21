"""Apply #1070's landmark and matching on other deployment dates."""
from collections import Counter,defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys

import xlrd

U = 1000000
EXTRA = ("091","097","100","103","115","133","134")
MAY = ("140","143")


def import_code(source):
    for f,d in [("inputs.sha256","1adef0b722b52b61235717c3a09cc25107e02c18f135b1fc55a821721643c78b"),
                ("masked.py","f36036750c6a4dcd8d44408b327ede3f1f626b4b608b943ee7f1e68a422ae590"),
                ("entry_deferral.py","ea2eb0ab5411afb4ff03c0acc6d2ae90f1bcccc8457729a7bf67c0e9e8d36623")]:
        assert sha256((source/f).read_bytes()).hexdigest()==d,f
    sys.path.insert(0,str(source.resolve()))
    import masked as m
    import entry_deferral as e
    assert e.T==U and set(m.DAYS).isdisjoint(EXTRA+MAY)
    return m,e


def raw_csv(file):
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def views_for(m,root,may):
    views = defaultdict(list)
    raw = {}
    source = m.checked(root,"Assayag/roles.csv")
    for i,r in enumerate(raw_csv(source),2):
        tag = r["Tag"]
        if tag[2:5] not in EXTRA:
            continue
        if tag=="sw133b":
            assert not r["Focal"].strip()
            continue
        assert r["REC"].startswith(tag)
        n = min(int(r["nClicks"])-1,40)
        ts = [round(U*float(r["TsTo"]))]
        for j in range(1,n+1):
            ts.append(ts[-1]+round(U*float(r[f"ICI{j}"])))
        role = int(float(r["Whale"]))
        ok = float(r["Focal"])==int(role==1)
        key = f"{tag}:{i}"
        views[tag].append((r["REC"],m.Call(key,role,tuple(ts),ok)))
        raw[key] = r["REC"],round(U*Decimal(r["TsTo"])),role==1
    # Compare the retag loader directly on every day without a missing focal flag.
    for rec,c in m.read_table(root,"Assayag/roles.csv","check",set(EXTRA)-{"133"},40):
        tag = rec[:6]
        selected = [x for rr,x in views[tag] if x.key.split(":")[1]==c.key.split(":")[1]]
        assert len(selected)==1
        x = selected[0]
        assert (c.role,c.us,c.good)==(x.role,x.us,x.good)

    files = sorted(k for k in m.PINS if k.startswith("S04/"))
    assert len(files)==27
    for key in files:
        p = m.checked(may,key)
        sheet = xlrd.open_workbook(str(p)).sheet_by_index(0)
        rows = []
        for j in range(1,sheet.nrows):
            v = sheet.row_values(j)
            ts = tuple(round(x*U) for x in v[4:4+int(v[0])])
            role = {1:1,0:2}.get(v[1],0)
            label = f"{p.stem}:{j+1}"
            rows.append((p.stem,m.Call(label,role,ts)))
            if ts:
                raw[label] = (p.stem,round(Decimal(str(sheet.cell_value(j,4)))*U),
                              sheet.cell_value(j,1)==1)
        if any(c.good for _,c in rows) and p.stem not in ("sw140b_Coda_27","sw143a_Coda_8"):
            views[p.stem[:6]].extend(rows)
    m.screen(views)
    return views,raw


def recordings(views,alternate):
    tags = []
    for day in EXTRA:
        group = sorted([t for t in views if t[2:5]==day],key=lambda t:(-len(views[t]),t))
        tags.append(group[-1 if alternate else 0])
    tags.extend(["sw140b","sw143a"])
    print("tags",tags)
    out = defaultdict(list)
    for tag in tags:
        assert views[tag]
        for r,c in views[tag]:
            out[tag[2:5],r].append(c)
    return {k:sorted(v,key=lambda x:(x.start,x.key)) for k,v in sorted(out.items())}


def verify_case(raw,c):
    rec,t,wear = zip(*(raw[k] for k in c.keys))
    a,b,z,d = t
    assert len(set(rec))==1 and wear==(True,True,False,True)
    assert U<=b-a<=6*U and b<z<=2*b-a<d
    assert (b-a,3*z>5*b-2*a,min(d-2*b+a,2*U))==(c.period,c.late,c.wait)


def independent(cases):
    pairs = []
    used = set()
    while True:
        best = None
        for a in cases:
            if not a.late or a in used:
                continue
            for b in cases:
                if b.late or b in used or a.activity!=b.activity:
                    continue
                ratio = Fraction(max(a.period,b.period),min(a.period,b.period))
                if ratio>Fraction(5,4):
                    continue
                key = ratio,a.keys[1],b.keys[1]
                if best is None or key<best[0]:
                    best = key,a,b
        if best is None:
            return pairs
        _,a,b = best
        pairs.append((a,b))
        used.update([a,b])


def collect(e,recordings,raw,local=False):
    pools = defaultdict(list)
    counts = Counter()
    output = defaultdict(list)
    for (day,rec),seq in recordings.items():
        cases = list(e.opportunities(seq,counts))
        for c in cases:
            verify_case(raw,c)
        pools[day,rec if local else ""].extend(cases)
    for (day,rec),cases in pools.items():
        matched = list(e.match(cases))
        assert matched==independent(cases)
        output[day].extend(matched)
        if not local:
            nlate = sum(x.late for x in cases)
            print("counts",day,nlate,len(cases)-nlate,len(matched))
    print("exclusions",counts)
    return output


def no_shared_rows(pairs):
    out = defaultdict(list)
    used = set()
    for day,group in sorted(pairs.items()):
        for a,b in group:
            keys = set(a.keys+b.keys)
            if len(keys)==8 and keys.isdisjoint(used):
                used.update(keys)
                out[day].append((a,b))
    return out

def summary(label,pairs,dates,detail=False):
    v = []
    by = {}
    for day in dates:
        d = []
        for a,b in pairs.get(day,[]):
            d.append(a.wait-b.wait)
            if detail:
                print("pair",label,day,*a.keys,*b.keys,a.wait,b.wait,d[-1])
        if d:
            by[day] = sum(d),len(d)
            if detail:
                print("date",label,day,len(d),sum(z<0 for z in d),sum(z==0 for z in d),sum(d))
        v.extend(d)
    n = len(v)
    if not n:
        print("result",label,"empty")
        return
    mean = sum(v)/n/U
    omit = [(sum(v)-s)/(n-k)/U for s,k in by.values() if k<n]
    tail = sum(sum(a*b for a,(b,_) in zip(signs,by.values()))<=sum(v)
               for signs in product((-1,1),repeat=len(by)))/2**len(by)
    status = "insufficient" if n<15 or len(by)<4 else (
        "passes" if mean<=-.1 and max(omit)<0 and tail<=.1 else "fails")
    print("result",label,n,len(by),sum(t<0 for t in v),sum(t==0 for t in v),
          mean,min(omit,default=None),max(omit,default=None),tail,status,flush=True)


def run(source,root,may):
    m,e = import_code(source)
    dev = m.data(root,False)
    assert (len(dev),sum(map(len,dev.values())))==(103,2491)
    raw = {f"S01:{i}":(r["REC"],round(U*Decimal(r["TsTo"])),int(float(r["Whale"]))==1)
           for i,r in enumerate(raw_csv(root/"S01/sperm-whale-dialogues.csv"),2)}
    base = collect(e,dev,raw)
    pairs = [pair for v in base.values() for pair in v]
    sums = len(pairs),sum(a.wait for a,b in pairs),sum(b.wait for a,b in pairs)
    print("development totals",sums,flush=True)
    assert sums==(40,28393400,37446300)
    summary("dev",base,m.DAYS)
    views,raw = views_for(m,root,may)
    main = recordings(views,False)
    dates = EXTRA+MAY
    assert {d for d,_ in main}==set(dates)
    test = collect(e,main,raw)
    summary("transfer",test,dates,True)
    summary("S19A",test,EXTRA)
    summary("S04",test,MAY)
    summary("same-REC",collect(e,main,raw,True),dates)
    summary("alternate",collect(e,recordings(views,True),raw),dates)
    summary("disjoint",no_shared_rows(test),dates)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
