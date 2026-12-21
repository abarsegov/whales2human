"""Metadata only. Usage: python -I attachment_origin.py S19A.csv S81A.xlsx [S06]"""
import csv
from collections import Counter,defaultdict
import hashlib
from pathlib import Path
import re
import sys

import openpyxl

HASHES = ["17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
          "88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d"]
S06 = {
    "sw16_133aprh10.mat":"06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261",
    "sw16_133bprh13.mat":"83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3"
}


def pin(path,digest):
    with path.open("rb") as stream:
        assert hashlib.file_digest(stream,"sha256").hexdigest()==digest


def inventory(label,rows):
    data = defaultdict(Counter)
    for tag,date,time in rows:
        if tag is None:
            continue
        data[str(tag).lower().strip()][str(date),str(time).strip()] += 1
    print(label,"tag strings",len(data))
    for tag,values in sorted(data.items()):
        if "133" in tag or any("2016-05-12" in d or "12/05/2016" in d for d,_ in values):
            print(label,tag,"unique date / TagOnTime",len(values),values.most_common(3))
    return data


def audit(a,b):
    pin(a,HASHES[0])
    pin(b,HASHES[1])
    with a.open(encoding="utf-8-sig") as stream:
        rows = csv.DictReader(stream)
        first = inventory("S19A",((r["Tag"],r["Date"],r["TagOnTime"]) for r in rows))
    book = openpyxl.load_workbook(b,read_only=True,data_only=False)
    print("S81A sheets",[(s.title,s.sheet_state) for s in book])
    rows = book["AllCodas"].iter_rows(values_only=True)
    head = next(rows)
    print("S81A columns",[(k,v) for k,v in enumerate(head) if re.search("time|date|tag|clock",str(v),re.I)])
    indices = [head.index(k) for k in ("Tag","Date","TagOnTime")]
    values = [tuple(r[j] for j in indices) for r in rows]
    formulas = sum(str(v).startswith("=") for tag,day,v in values)
    assert not formulas
    second = inventory("S81A",values)
    print("common tags",len(set(first)&set(second)))
    book.close()


def sensors(folder):
    from scipy.io import whosmat
    for name,digest in S06.items():
        path = folder/name
        pin(path,digest)
        fields = whosmat(path)
        print(name,[key for key,_,_ in fields])


if __name__=="__main__":
    audit(*map(Path,sys.argv[1:3]))
    if len(sys.argv)>3:
        sensors(Path(sys.argv[3]))
