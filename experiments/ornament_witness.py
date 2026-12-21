"""Which label closes a new pair? Standard library. No pickle execution."""
import csv
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import pickletools
import sys

DAYS = {"106":"2014-04-16","114":"2014-04-24","119":"2014-04-29",
        "061":"2015-03-02","078":"2015-03-19","085":"2015-03-26","090":"2015-03-31",
        "091":"2015-04-01","097":"2015-04-07","100":"2015-04-10",
        "115":"2016-04-24","133":"2016-05-12","134":"2016-05-13"}
KIND = ["terminal","index_solo","other_solo","index_opens","other_opens",
        "other_pair","same_label"]
MORE = ["any","renat","other_after","summed","rec_duration","rec_summed",
        "both_after","candidate","spaced","other_already"]


def load(folder):
    x = folder/"sperm-whale-dialogues.csv"
    p = folder/"ornaments.p"
    assert sha256(x.read_bytes()).hexdigest()=="1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    assert sha256(p.read_bytes()).hexdigest()=="8e37ba3e6ee9938286cc255be0a5fd07067fd8aa4b0393c8978e9968c1655f1d"
    labels = []
    safe = {"PROTO","FRAME","EMPTY_LIST","BINPUT","LONG_BINPUT","MEMOIZE","MARK","APPENDS","APPEND","STOP"}
    for op,arg,_ in pickletools.genops(p.read_bytes()):
        if op.name=="BININT1" and arg in (0,1):
            labels.append(arg)
        elif op.name not in safe:
            raise ValueError("not an allowed simple list")
    with x.open(encoding="utf8",newline="") as f:
        rows = list(csv.DictReader(f))
    for line,(r,y) in enumerate(zip(rows,labels,strict=True),2):
        r.update(orn=y,line=line,role=int(r["Whale"]),book=r["REC"][:6],
                 day=DAYS[r["REC"][2:5]],time=Fraction(r["TsTo"]))
        r["end"] = r["time"]+Fraction(r["Duration"])
        r["alt"] = r["time"]+sum(Fraction(r["ICI"+str(k)]) for k in range(1,int(r["nClicks"])))
    assert len(rows)==3840 and sum(labels)==151
    return rows


def blocks(rows):
    for _,part in groupby(rows,key=lambda r:r["book"]):
        block = []
        for r in part:
            if block and r["time"]-block[-1]["time"]>=12:
                yield block
                block = []
            block.append(r)
        yield block


def ledger(rows,distinct):
    out = []
    for block in blocks(rows):
        n = len(block)
        if block[-1]["time"]==block[0]["time"]:
            continue
        # Partner index for each member. No partner is recorded as None.
        mate = [None]*n
        cursor = 0
        while cursor+1<n:
            a,b = block[cursor:cursor+2]
            if b["time"]-a["time"]<2 and (not distinct or a["role"]!=b["role"]):
                mate[cursor],mate[cursor+1] = cursor+1,cursor
                cursor += 2
            else:
                cursor += 1
        # Mark the control rows excluded by each nonterminal ornament.
        excluded = set()
        for pos,z in enumerate(block[:-1]):
            if z["orn"]:
                excluded.update(range(pos-3,pos+5))
        for j,c in enumerate(block):
            if not c["orn"] and j in excluded:
                continue
            start = mate[j] is not None
            pos = 0 if j==0 else 1 if j==n-1 else 2 if j<4 else 3 if n-j<=5 else 4
            flags = set()
            flip = next((k for k in range(j+1,n-1)
                         if k-j<=4 and (mate[k] is not None)!=start),None)
            if j==n-1:
                flags.add("terminal")
            if flip is not None:
                a = block[flip]
                orig = c["role"]
                same = a["role"]==orig
                if not distinct and same and c["REC"]!=a["REC"]:
                    print("same-label REC exception",c["line"],a["line"],"label",c["orn"])
                if not same:
                    gap = a["time"]-c["end"]
                    alt = a["time"]-c["alt"]
                    rec = c["REC"]==a["REC"]
                    if gap>0:
                        flags.add("other_after")
                        if rec:
                            flags.add("rec_duration")
                    if alt>0:
                        flags.add("summed")
                        if rec:
                            flags.add("rec_summed")
                    if not distinct and ((alt>0)!=(gap>0) or not rec):
                        print("exception lines",c["line"],a["line"],"label",c["orn"],
                              "same REC",rec,"relative to end s",float(gap),float(alt))
                if start:
                    assert mate[flip] is None
                    flags.add("index_solo" if same else "other_solo")
                else:
                    assert mate[flip]==flip+1
                    b = block[flip+1]
                    if a["role"]==b["role"]:
                        flags.add("same_label")
                    elif orig not in (a["role"],b["role"]):
                        flags.add("other_pair")
                    else:
                        flags.add("renat")
                        flags.add("index_opens" if same else "other_opens")
                        if (b if same else a)["time"]<=c["end"]:
                            flags.add("other_already")
                        if min(a["time"],b["time"])>c["end"]:
                            flags.add("both_after")
                            if (same and c["REC"]==a["REC"]==b["REC"]
                                    and b["time"]-c["end"]>=Fraction(1,4)):
                                flags.add("candidate")
                                if b["time"]-a["time"]>=Fraction(1,4):
                                    flags.add("spaced")
            assert len(flags.intersection(KIND))==int(flip is not None or j==n-1)
            if flags:
                flags.add("any")
            out.append((c["day"],(pos,start),c["orn"],flags))
    return out

def scores(data):
    size = Counter(g for d,g,y,f in data)
    marks = Counter(g for d,g,y,f in data if y)
    observed,controls,expected = Counter(),Counter(),Counter()
    for d,g,y,flags in data:
        (observed if y else controls).update(flags)
        for name in flags:
            expected[name] += Fraction(marks[g],size[g])
    for vector in (observed,controls,expected):
        assert sum(vector[k] for k in KIND)==vector["any"]
        assert vector["renat"]==vector["index_opens"]+vector["other_opens"]
    residual = {k:observed[k]-expected[k] for k in KIND+MORE}
    return observed,controls,expected,residual


def run(folder):
    rows = load(folder)
    for distinct in [False,True]:
        q = ledger(rows,distinct)
        assert len(q)==3135 and sum(y for d,g,y,f in q)==150
        o,c,e,r = scores(q)
        if not distinct:
            assert (o["any"],c["any"],o["other_after"],c["other_after"])==(93,1524,28,692)
            assert (o["renat"],c["renat"])==(25,433)
            assert abs(float(r["any"])-13.12042)<.00001 and abs(float(r["other_after"])+4.82495)<.00001
        print("distinct",distinct,"O C E residual")
        for k in KIND+MORE:
            print(k,o[k],c[k],round(float(e[k]),6),round(float(r[k]),6))
        split = []
        for v in (True,False):
            part = [row for row in q if (row[0]<="2015-03-31")==v]
            obs,ctrl,ex,ad = scores(part)
            split.append(ad["candidate"])
            print("development",v,"candidate",obs["candidate"],ctrl["candidate"],
                  round(float(ex["candidate"]),6),"adjusted",round(float(ad["candidate"]),6))
        omissions = [scores([row for row in q if row[0]!=day])[3]["candidate"]
                     for day in sorted(set(row[0] for row in q))]
        print("deletions",float(min(omissions)),float(max(omissions)))
        print("passes",r["any"]>0 and 2*r["candidate"]>=r["any"]
              and min(split+omissions)>0)


if __name__=="__main__":
    run(Path(sys.argv[1]))
