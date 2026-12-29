"""Independently rebuild H at the recorded zero origins, without behavioral outcomes."""
from collections import Counter, defaultdict, namedtuple
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import median
import sys

ROOT = Path(__file__).resolve().parents[2]
INPUTS = """61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b tools/coda-pairs.csv
16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21 tools/encounters.csv
826b24fde0244b9e4bc4c07f80227a5f502defa029cb77f2ea3e5c84cc825d60 experiments/far-groups-codas.csv
409be613487d068e3df89e9aa156f5d630ae8c0ab3b3c8f34e5eeec9b285d553 experiments/hawaii-within-group-ipis.csv
4aed2b4d6570f1e2328151f8f8ffb25e5e4bc0dec31cf6278c756431cd355820 experiments/hawaii-within-group-join.sha256"""
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
REPAIRS = "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494"
Call = namedtuple("Call", "uid start tail role x y")
Stream = namedtuple("Stream", "day origin bounds calls")
# T-1475 limits in minutes after midnight, converted exactly once.
MINUTES = {"1": (37.6, 44.2), "2": (46, 51), "3": (52, 56), "4": (59, 68), "5a": (86, 96), "5b": (96, 106), "5c": (106, 117)}
LEGS = {k:tuple(F(str(v))*60 for v in pair) for k,pair in MINUTES.items()}
LAND = "2017-07-19"


def inputs(source, repair):
    data = {}
    pairs = [(ROOT/name, digest) for digest,name in
             (line.split() for line in INPUTS.splitlines())]
    pairs.extend([(source,S19A),(repair,REPAIRS)])
    for path,digest in pairs:
        content = path.read_bytes()
        if sha256(content).hexdigest()!=digest:
            content = content.replace(b"\r\n",b"\n")
        assert sha256(content).hexdigest()==digest, path.name
        rows = content.decode("utf-8-sig").splitlines()
        data[digest if digest in (S19A,REPAIRS) else path.name] = (
            rows if path.suffix==".sha256" else list(csv.DictReader(rows)))
    return data


def pulse(row):
    readings = [float(row["IPI"+str(i)] or 0) for i in range(1,41)]
    ok = [v for v in readings if 0<v<65535]
    return median(ok) if len(ok)>=3 else None


def tags(data,mode="original",verbose=False):
    dates = {v[5:]: r["date"] for r in data["encounters.csv"]
             for v in r["views"].split() if v.startswith("S19A:")}
    rows = dict(enumerate(data[S19A],2))
    day = {i: dates[r["Tag"][2:]] for i,r in rows.items()}
    links = [(int(z["line"]),int(z["other_line"]),int(z["part"]))
             for z in data["coda-pairs.csv"] if z["table"]=="S19A"]
    degree = Counter(k for i,j,_ in links for k in (i,j))
    bad = {int(z["line"]) for z in data[REPAIRS]}
    assert len(bad)==76
    stops = {"sw106a":30625,"sw091a":6432,"sw078c":16346}
    def clean(k):
        r = rows[k]
        return (k not in bad and F(r["TsTo"])+F(r["Duration"])+2 <
                stops.get(r["Tag"],10**10))
    out = defaultdict(list)
    full = credited = matched = 0
    for u,v,part in links:
        if part or max(degree[u],degree[v])>1:
            continue
        i,j = sorted((u,v))
        a,b = rows[i],rows[j]
        assert a["Tag"]<b["Tag"] and day[i]==day[j]
        full += 1
        if {v["Focal"] for v in (a,b)}!={"0.0","1.0"}:
            continue
        credited += 1
        x,y = pulse(a),pulse(b)
        if (x is None or y is None or abs(x-y)>.1 or a["nClicks"]!=b["nClicks"]
            or not a["REC"] or not b["REC"] or float(a["Duration"])<=0
            or abs(float(a["Duration"])-float(b["Duration"]))>.005):
            continue
        matched += 1
        if mode=="screen" and not (clean(i) and clean(j)):
            continue
        d = b if mode=="other" else a
        start = F(d["TsTo"])
        tail = start+F(d["Duration"])+2
        assert tail>start
        key = day[i],a["Tag"],b["Tag"],a["REC"],b["REC"]
        out[key].append(Call(i,start,tail,a["Focal"],x,y))
    counts = len(rows),len(set(day.values())),len(links),full,credited,matched
    if verbose:
        print("S19A rows dates links unique opposite matched",*counts)
    assert counts==(3933,14,461,445,213,159), counts
    return [Stream(k[0],F(0),None,items) for k,items in out.items()]


def array(data,verbose=False):
    starts = []
    for line in data["hawaii-within-group-join.sha256"]:
        if line.endswith(".flac"):
            _,date,t,ms = Path(line.split()[1]).stem.split("_")
            assert date=="20170719"
            starts.append(3600*int(t[:2])+60*int(t[2:4])+int(t[4:])+F(ms)/1000)
    assert len(starts)==len(set(starts))
    groups = defaultdict(list)
    seen = set()
    reliable = good = 0
    for z in data["hawaii-within-group-ipis.csv"]:
        i = int(z["row_idx"])
        assert i not in seen
        seen.add(i)
        if float(z["reliable"])!=1:
            continue
        reliable += 1
        row = data["far-groups-codas.csv"][i]
        l,r = F(row["start"]), F(row["end"])
        if i in {947,948,949,988,989} or r<=l:
            continue
        good += 1
        low,high = LEGS[z["leg"]]
        for f in starts:
            left,right = max(f,F(low)),min(f+60,F(high))
            if left<=l and r+2<=right:
                groups[z["group"],z["leg"],f,left,right].append(
                    Call(i,l,r+2,None,float(z["bearing_deg"]),float(z["ipi_34_ms"])))
    if verbose:
        print("S08 rows reliable after echo mask",len(seen),reliable,good)
    assert (len(seen),reliable,good)==(507,233,232)
    return [Stream(LAND,k[2],k[3:],items) for k,items in groups.items()]


def alike(i,j):
    dx,dy = abs(i.x-j.x),abs(i.y-j.y)
    if i.role is None:
        return dx<=1.2 and dy<=.2
    return i.role==j.role and max(dx,dy)<=.1


def apart(i,j,bearing=1.5):
    dx,dy = i.x-j.x, i.y-j.y
    if i.role is None:
        return abs(dx)>=bearing and abs(dy)>=.25
    return i.role!=j.role and (min(dx,dy)>=.15 or max(dx,dy)<=-.15)


def zero(streams,w):
    picked = set()
    cross = 0
    dates = Counter()
    for s in streams:
        bins = defaultdict(list)
        for c in s.calls:
            z = s.origin+w*((c.start-s.origin)//w)
            if s.bounds and (z<s.bounds[0] or z+w>s.bounds[1]):
                continue
            if c.tail<=z+w:
                assert c.uid not in picked
                picked.add(c.uid)
                bins[z].append(c)
        for block in bins.values():
            if any(apart(a,b) for a,b in combinations(block,2)):
                cross += 1
                twins = [(a,b) for a,b in combinations(block,2) if alike(a,b)]
                if any(all(apart(a,b) for a in p for b in q) for p,q in combinations(twins,2)):
                    dates[s.day] += 1
    return len(picked),cross,dict(sorted(dates.items()))


def checked(data,verbose=False):
    first,second = tags(data,verbose=verbose),array(data,verbose)
    for w in (30,60):
        ta,ha = zero(first,w),zero(second,w)
        if verbose:
            print("width",w,"S19A included/cross/repeated",ta,"S08",ha)
        assert ta[1:]==(7 if w==30 else 9,{"2015-03-31":2,"2015-04-01":3}),ta
        assert ha==((198,12,{}) if w==30 else (200,9,{LAND:2})),ha
    return first,second


if __name__=="__main__":
    checked(inputs(*map(Path,sys.argv[1:])),True)
