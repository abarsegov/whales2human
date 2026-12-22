"""T-1362: pressure on the second tag at the first recorded search click."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import file_digest
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
MAT = {
    "sw14_119a": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "sw14_119b": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "sw15_061b": "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "sw15_061c": "be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2",
    "sw15_078a": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "sw15_078b": "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
    "sw15_078c": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "sw15_090a": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "sw15_090b": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "sw15_091a": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "sw15_091b": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
}
RELEASE = {"061b": 26830, "078a": 35600, "090b": 32485, "119a": 33470, "119b": 31620}
# Nominal time shifts used by #1362. Two nonoverlapping configurations on 078.
SETS = [
    ("119", "sw14_", "ab", [0,1870.17]),
    ("061", "sw15_", "bc", [0,3833.84]),
    ("078", "sw15_", "abc", [0,1224.22,2466.84]),
    ("078", "sw15_", "cd", [2466.84,3053.39]),
    ("090", "sw15_", "ab", [0,1449.72]),
    ("091", "sw15_", "ab", [0,2011.47]),
    ("140", "sw18_", "ab", [0,2093.46]),
    ("215", "sw21_", "ab", [0,13570.05]),
    ("254", "sw02_", "abc", [40164,37731,38055]),
    ("241", "sw19_", "ab", [0,4230]),
]
EXPECTED = dict(zip("119 061 078 090 091 140 215 254 241".split(), [1,3,4,4,4,5,1,10,6]))
GROUPS = [(day,{prefix+day+letter:v for letter,v in zip(letters,offsets)})
          for day,prefix,letters,offsets in SETS]


def checked(path, sha):
    with path.open("rb") as f:
        assert file_digest(f, "sha256").hexdigest() == sha


def read(path):
    checked(path,CLICKS)
    want = {('"'+tag+'"').encode():tag for _,g in GROUPS for tag in g}
    clicks = defaultdict(dict)
    with path.open("rb") as f:
        next(f)
        for line in f:
            _, stamp, tag, depth = line.split()
            if tag in want:
                clicks[want[tag]].setdefault(float(stamp), np.nan if depth == b"NA" else float(depth))
    return {tag:np.array(sorted(items.items())).T for tag,items in clicks.items()}


def pressure(roots):
    out = {}
    for tag,sha in MAT.items():
        fn = tag+"prh10.mat"
        path = next(d/fn for d in roots if (d/fn).is_file())
        checked(path,sha)
        obj = loadmat(path, squeeze_me=True, variable_names=["p","fs"])
        assert obj["fs"] == 10 and obj["p"].ndim == 1
        out[tag] = np.asarray(obj["p"],float)
    return out


def common_near(a,b,when):
    # Only inspect five-mark runs that could put a mark of a within 60 s.
    # Same candidate band as companion_stop.shared, #1229.
    ga,gb = np.diff(a),np.diff(b)
    idx = np.flatnonzero(abs(a-when)<60)
    first = np.unique((idx[:,None] - np.arange(5)).ravel())
    first = first[(first>=0)&(first+4<len(a))]
    nearest = np.searchsorted(b, a[first])
    for offset in range(-9,10):
        other = nearest+offset
        use = (other>=0)&(other+4<len(b))
        i,j = first[use],other[use]
        ok = abs(a[i]-b[j])<2.5
        for k in range(4):
            ok &= abs(ga[i+k]-gb[j+k])<.002
        if ok.any():
            return True
    return False


@dataclass
class Event:
    day: str
    first: str
    second: str
    t0: float
    t1: float
    z: float
    shared: bool

    def gone(self,speed=2):
        return self.z/speed > self.t1-self.t0


def opportunities(clicks):
    events = []
    for day,g in GROUPS:
        for pair in combinations(g,2):
            t, z, trains = {}, {}, []
            for tag in pair:
                ts, dz = clicks[tag]
                select = np.ones(len(ts),bool)
                if tag == "sw15_078c":
                    select = ts<=16316 if len(g)==3 else ts>=16376
                if day == "254":
                    select = ts+g[tag]>=55200
                t[tag],z[tag] = ts[select]+g[tag],dz[select]
                q = t[tag]
                idx = np.r_[0,np.flatnonzero(np.diff(q)>300)+1]
                for i in idx:
                    if i+9<len(q) and q[i+9] < q[i]+60:
                        trains.append((q[i],tag,i))
            start = max(t[tag][0] for tag in pair)
            trains.sort()
            used = set()
            for left,right in zip(trains,trains[1:]):
                a,x,i = left
                b,y,j = right
                if left in used or x==y or a-300<start or b-a>600:
                    continue
                if np.searchsorted(t[y],a-300) != np.searchsorted(t[y],a-3):
                    continue
                used.update([left,right])
                shared = common_near(t[y],t[x],b)
                events.append(Event(day,x,y,a-g[y],b-g[y],z[y][j],shared))
    assert len(events)==38 and all(np.isfinite(e.z) for e in events)
    assert Counter(e.day for e in events)==EXPECTED
    counts = [sum(e.gone(v) for e in events) for v in (2,3)]
    counts += [sum(e.shared for e in events),sum(e.shared and e.gone() for e in events)]
    assert counts == [14,12,13,9],counts
    return events


def classify(e, traces):
    tag = e.second
    if tag not in traces:
        return "missing",None
    a,b = e.t0,e.t1
    lo,hi = a-15.5,max(a+15.5,b+10.5)
    if tag=="sw15_078c" and hi>=16346.25:
        return "skip",None
    if tag=="sw15_091a" and hi>=6432:
        if lo<=6443.23:
            return "skip",None
        a,b,lo,hi = (x-11.23 for x in (a,b,lo,hi))
    if hi>=RELEASE.get(tag[-4:],np.inf)-30:
        return "release",None
    p = traces[tag]
    left,right = int(np.ceil(10*lo-1e-7)), int(np.ceil(10*hi-1e-7))
    if lo<0 or hi>len(p)/10 or not np.isfinite(p[left:right]).all():
        return "coverage",None

    def depth(t):
        # Half-open one second, round only numerical noise at exact tenths.
        start = np.ceil(np.asarray(t)*10-5-1e-7).astype(int)
        return np.median(p[start[...,None]+np.arange(10)],axis=-1)

    last = float(depth(b))
    err = abs(last-e.z)
    if err>5:
        return "discordant",err
    offsets = np.arange(-15,max(15,int(np.floor(b-a+1e-8)))+1)
    series = depth(a+offsets)
    def wet(w,level):
        band = series[abs(offsets)<=w]
        path = series[(offsets>w)&(offsets<=b-a+1e-8)]
        return min(band)>=level and (path>=5).all() and last>=5
    if wet(5,10):
        return ("robust" if wet(15,20) else "underwater"),err
    if max(series[abs(offsets)<=5])<=5 and b-a>5 and last>=10:
        return "surface",err
    return "indeterminate",err


def unique(rows):
    return len({(e.second,round(e.t1,6)) for e,_,_ in rows})


def run(path, *roots):
    events = opportunities(read(Path(path)))
    print("Reproduced all 38 across nine dates, 14/12 by 2/3 m/s, shared 13 with 9 already flagged")
    traces = pressure([Path(folder) for folder in roots])
    rows = [(e,*classify(e,traces)) for e in events]
    print("Eleven pressure hashes and 10 Hz verified, distinct second starts",unique(rows))
    err = [v for _,_,v in rows if v is not None]
    if err:
        print(f"t1 calibration n={len(err)}, median absolute error {np.median(err):.3f} m, within 5 m {sum(x<=5 for x in err)}")
    for flag in (False,True):
        group = [r for r in rows if r[0].gone()==flag]
        good = [r for r in group if r[1] in ["robust","underwater","surface","indeterminate"]]
        print("Original", "flagged" if flag else "unresolved", len(group),
              "distinct",unique(group),"pressure usable",len(good),"distinct",unique(good),
              "dates",len({e.day for e,_,_ in good}))
        print("  exclusions",dict(sorted(Counter(r[1] for r in group if r[1] not in
                                                ["robust","underwater","surface","indeterminate"]).items())))
        for shared in (False,True):
            part = [r for r in good if r[0].shared == shared]
            print("  shared",shared,"pairs",len(part),"underwater incl robust",
                  sum(v in ["robust","underwater"] for _,v,_ in part),
                  "robust",sum(v=="robust" for _,v,_ in part),
                  "surface",sum(v=="surface" for _,v,_ in part),
                  "indeterminate",sum(v=="indeterminate" for _,v,_ in part))
        extra = [r for r in good if r[1]=="robust"]
        print("  robust distinct events",unique(extra),"dates",len({e.day for e,_,_ in extra}))


if __name__ == "__main__":
    run(*sys.argv[1:])
