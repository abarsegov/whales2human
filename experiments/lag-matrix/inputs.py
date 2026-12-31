"""Read pinned public tables and reproduce the detector-accounting checks."""
from collections import Counter
import csv
import gzip
import hashlib
import io
import os
from pathlib import Path
import subprocess

HEAD = "2935cd68a729b66480849bfe5d0221db525d3970"
IDS = {
    "cases.csv": "50d2944ab7ce4a238927f3cb63c81079fbd8d2ed",
    "plants-near.csv.gz": "646af2ddb6977e669966161de010812c3fbe2809",
    "near-replay.csv.gz": "a91a69247606822bef31ff56f528fb6c5c03bd7c",
}


def read(name):
    cache = os.environ.get("LAG_INPUTS")
    if cache:
        buf = (Path(cache)/name).read_bytes()
    else:
        buf = subprocess.check_output(["git","show",HEAD+":experiments/near-starts/"+name],
                                      cwd=Path(__file__).resolve().parent, timeout=45)
    if hashlib.sha1(b"blob "+str(len(buf)).encode()+b"\0"+buf).hexdigest()!=IDS[name]:
        raise ValueError(name)
    if name.endswith(".gz"):
        buf = gzip.decompress(buf)
    return list(csv.DictReader(io.StringIO(buf.decode("utf-8-sig"))))


def checked(verbose=False):
    assert __debug__
    old, new = read("plants-near.csv.gz"),read("near-replay.csv.gz")
    assert len(old)==len(new)==5000
    plants = []
    order, changed, rounded = 0,0,0
    for a,b in zip(old,new,strict=True):
        assert (a["encounter"],a["lag"]) == (b["encounter"],b["lag"])
        assert int(a["earlier_found"]) == bool(b["row_first"])
        assert int(a["later_found"]) == bool(b["row_planted"])
        pair = b["pair"] == "1"  # same rule as replay.read
        assert int(a["told_apart"]) == pair
        lag = round(float(b["lag"])*10000)
        found = -1
        if pair:
            recovered = round(float(b["lag_found"])*10000)
            found = min(3,abs(recovered)//10000)
            order += recovered < 0
            changed += found != min(2,lag//10000)
            end = b["end"].split(", ")[-1]
            printed = ["0 to 1 s","1 to 2 s","2 to 3 s","later"].index(end)
            rounded += found != printed
        plants.append((int(b["encounter"]),lag,found))
    denom = [sum(min(t//10000,2)==j for _,t,_ in plants) for j in range(3)]
    counts = [sum(f==j for _,_,f in plants) for j in range(4)]
    assert denom==[1704,1625,1671] and sum(counts)==1019
    assert len(set(e for e,_,_ in plants))==12 and (changed,order)==(59,29)
    if verbose:
        print("inputs",denom,"outputs including outside",counts)
        print("different second, reversed, printed vs category mismatch",changed,order,rounded)
    assert not rounded
    field = read("cases.csv")
    keys = set()
    boundary, records = [], []
    for r in field:
        key=(int(r["encounter"]),r["recorder"],r["recording"],r["later"])
        keys.add(key)
        lag=round(float(r["lag"])*1000)
        if lag in (0,1000,2000,3000):
            boundary.append(lag)
        if 0<=lag<3000:
            records.append((*key,lag//1000))
    ids = sorted({s[0] for s in keys})
    assert (len(field),len(keys),len(ids))==(108,81,17)
    cells = sorted(set(records))
    y = counts3(cells)
    assert y[0]==8 and sum(y[1:])==12
    r=(counts[0]/denom[0])/(sum(counts[1:3])/sum(denom[1:]))
    baseline = 2*y[0]/sum(y[1:])/r
    assert round(baseline,2)==3.04
    if verbose:
        print("field rows, distinct later, encounters, boundaries",len(field),len(keys),len(ids),boundary)
        print("output cells",y,"raw",counts3(records),"multiplicities",sorted(Counter(Counter(records).values()).items()))
        print("recovered relative rate and ratio",f"{r:.9f}",f"{baseline:.9f}")
    assert not boundary
    return plants,ids,cells,records


def counts3(rows):
    return tuple(sum(s[-1]==j for s in rows) for j in range(3))


if __name__ == "__main__":
    checked(True)
