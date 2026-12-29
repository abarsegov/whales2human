"""Independent check by workbook coordinates with a second reader, in nanoseconds."""
import csv
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys
import openpyxl

dialogue,book=map(Path,sys.argv[1:])
assert sha256(book.read_bytes()).hexdigest()=="88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d"
assert sha256(dialogue.read_bytes()).hexdigest()=="1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
with dialogue.open(encoding="utf-8-sig",newline="") as f:
    raw=list(csv.DictReader(f))
def ns(v):
    return round(Decimal(str(v))*10**9)
wb=openpyxl.load_workbook(book,read_only=True,data_only=True,keep_links=False)
wanted={3255:((3132,0,0),(3134,9,647976100),(3135,16,647938000)),
        3242:((3133,0,0),),3243:((3136,0,0),)}
active=[]
for n,row in enumerate(wb["AllCodas"].iter_rows(min_row=2,max_col=58,values_only=True),2):
    if row[56]!=raw[3131]["REC"][:6]:
        continue
    if str(row[53]) in ("2","2.0") and row[55] is not None:
        active.append(ns(row[55]))
    if n not in wanted:
        continue
    tests=wanted.pop(n)
    assert int(row[2])==sum(int(raw[j-2]["nClicks"]) for j,_,_ in tests)
    for j,offset,expected in tests:
        call=raw[j-2]
        assert int(row[53])==int(call["Whale"])
        start=ns(row[55])+sum(ns(v) for v in row[4:4+offset])
        delta=ns(call["TsTo"])-start
        assert abs(delta-expected)<=10
        for i in range(1,int(call["nClicks"])):
            assert abs(ns(row[3+offset+i])-ns(call[f"ICI{i}"]))<=1
        print(n,j,delta,"ns")
wb.close()
assert not wanted
for j,shift in ((3134,647976100),(3135,647938000)):
    onset=ns(raw[j-2]["TsTo"])
    for alt in (onset,onset-shift):
        assert active and min(abs(t-alt) for t in active)>2_000_000
print("two shifted parts, no separate workbook starts at either placement")
