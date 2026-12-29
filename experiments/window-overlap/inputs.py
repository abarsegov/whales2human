"""Original bridge windows from S19A and the exact posted CSV. No audio."""
from collections import Counter
import csv
from decimal import Decimal as D
import hashlib
import io
from pathlib import Path
import sys

S = 10**9
SOURCE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
LIST = "46887e1800fd6233a613af8b96b793c1d9c9d0a7efbb923aa18d308b79cce9c8"
# ASCII comma-joined third fields, data lines 1..32 of #4932 check.txt.
WIDTHS = "55114c0b77516426a6649e11e5cf1e23b4e7301d5a0b55caaaddb3016fd20dce"
NEEDED = {2,5,8,9,12,13,16,18,19,20,21,22,23,24,29,30}


def ticks(s):
    k = D(s)*S
    assert k == int(k)
    return int(k)


def read(path,digest):
    raw = Path(path).read_bytes()
    if digest == LIST:
        raw = raw.replace(b"\r\n",b"\n").rstrip(b"\n")+b"\n"
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("input hash")
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))


def reconstruct(source):
    rows = [(ticks(r["TsTo"]),r["REC"],r["Focal"]) for r in read(source,SOURCE)
            if r["Tag"] == "sw061b"]
    freq = Counter(t for t,_,_ in rows)
    previous = None
    windows = {}
    valid = 0
    for u,rec,role in sorted(rows):
        if freq[u] != 1 or role not in ("0","1","0.0","1.0"):
            previous = None
            continue
        valid += 1
        if previous is not None:
            t,old = previous
            if rec == old and 10*S < u-t <= 20*S:
                windows[1+len(windows)] = (u-10*S,t+10*S,rec)
        previous = u,rec
    assert valid == 1266 and len(windows) == 32,(len(rows),valid,len(windows))
    widths = {i:b-a for i,(a,b,_) in windows.items()}
    assert all(z>0 for z in widths.values())
    assert all(windows[i][1] < windows[i+1][0] for i in range(1,32))
    report = ",".join(f"{D(z)/S:.4f}" for z in widths.values())
    assert hashlib.sha256(report.encode()).hexdigest() == WIDTHS
    assert sum(widths[i] for i in NEEDED) == ticks("99.8415")
    assert min(NEEDED,key=widths.get) == 9 and widths[9] == ticks("1.4731")
    return windows


def request(path):
    rows = read(path,LIST)
    assert len(rows)==68
    for col,n in [("B91",48),("pair465",28)]:
        tokens = [tok for row in rows for tok in row[col].split("|") if tok]
        assert len(tokens) == len(set(tokens)) == n
    assert all(r["B91"] or r["pair465"] for r in rows)
    assert all(ticks(r["start_s"]) < ticks(r["end_s"]) for r in rows)
    return rows


if __name__ == "__main__":
    win = reconstruct(sys.argv[1])
    req = request(sys.argv[2])
    print("S19A",SOURCE,"1266 retained starts",len(win),"gaps")
    print("Width signature",WIDTHS)
    print("Required",len(NEEDED),"seconds 99.8415 shortest rank 9 seconds 1.4731")
    print("Request",LIST,len(req),"excerpts 48 B91 28 pair465")
