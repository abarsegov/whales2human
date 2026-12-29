"""Rebuild the 923 paired times and check the published movement comparison."""
import ast
from collections import Counter
import csv
from dataclasses import dataclass
from hashlib import sha256
import io
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit
import fit

ROOT = Path(__file__).resolve().parents[2]
PAIRS = [
    ("sw14_119a","sw14_119b",187017,301),
    ("sw15_078a","sw15_078c",246690,113),
    ("sw15_090a","sw15_090b",144972,266),
    ("sw15_091a","sw15_091b",201147,243),
]
WEAR = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
FILES = {
    "tools/s06.py":"0a6fc0e2dd61b680d58764960fd4912506855804",
    "experiments/behaviour-labels/inputs.sha256":"ba75fa00ff52f33f84a180628845c864930b138c",
    "experiments/nose-axis/stays.csv":"e7b6d9cfd95042b86cf9f62e65ba70e046f88e4f",
    "experiments/pressure-faults/faults.csv":"3b11840e853254cbca8036b6659231f5b099ae73",
}
REV = "837d2c08abc4e137cb29584dd59b7d261e6215c1"


def text(path):
    from hashlib import sha1
    local = ROOT/path
    b = (local.read_bytes() if local.is_file() else
         subprocess.check_output(["git","show",REV+":"+path],cwd=ROOT))
    b = b.replace(b"\r\n",b"\n")
    if path in FILES:
        assert sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==FILES[path],path
    else:
        assert sha256(b).hexdigest()==WEAR
    return b.decode("utf8")


def table(path):
    return list(csv.DictReader(io.StringIO(text("experiments/"+path))))


def inputs():
    lines = text("experiments/behaviour-labels/inputs.sha256").splitlines()
    pins = {row.split()[1]:row.split()[0] for row in lines}
    wear = {r["tag"]:r for r in table("behaviour-labels/deployments.csv")}
    stays = table("nose-axis/stays.csv")
    faults = table("pressure-faults/faults.csv")
    cfg = {}
    for statement in ast.parse(text("tools/s06.py")).body:
        if isinstance(statement,ast.Assign) and isinstance(statement.targets[0],ast.Name):
            key = statement.targets[0].id
            if key in {"FAULTS","END"}:
                cfg[key] = ast.literal_eval(statement.value)
    for tag,segments in cfg["FAULTS"].items():
        assert segments==[(float(r["start_s"]),float(r["end_s"])) for r in faults if r["tag"]==tag]
    return pins,wear,stays,cfg


@dataclass
class Block:
    signal: np.ndarray
    depth: np.ndarray
    radius: float


def dynamics(v):
    # Use sum of squared Cartesian differences and scalar lengths separately.
    lengths = np.sqrt(np.einsum("ij,ij->i",v,v))
    change = np.diff(v, axis=0)
    raw = np.square(change).sum()/len(change)
    radial = np.mean(np.diff(lengths)**2)
    observed = np.log(np.maximum(1e-12,10*np.sqrt([raw,radial])))
    assert observed[1]<=observed[0]+1e-10
    if np.max(np.abs(np.asarray(audit.dynamic(v))-observed))>1e-9:
        raise ValueError("two motion definitions differ")
    return observed


class Tag:
    def __init__(self,folder,name,offset,metadata):
        pins,wear,stays,cfg = metadata
        path = Path(folder)/(name+"prh10.mat")
        raw = path.read_bytes()
        assert sha256(raw).hexdigest()==pins[path.name],name
        d = loadmat(io.BytesIO(raw),variable_names=["p","A","fs"],squeeze_me=True)
        assert float(d["fs"]) == 10
        self.p = d["p"].astype(float)
        self.a = d["A"].astype(float)
        n = len(self.p)
        assert self.p.shape==(n,) and self.a.shape==(n,3)
        self.name = name
        # Centiseconds are exact on this native grid with these offsets.
        self.offset = offset
        self.times = np.arange(n,dtype=np.int64)*10 + offset
        if name=="sw15_091a":
            self.times[64320:] += 1123
        self.limit = min(n/10,16346 if name=="sw15_078c" else np.inf)
        entry = wear[name]
        on = float(entry["on_whale_s"])
        off = min(n/10,float(entry["off_whale_s"]),cfg["END"].get(name,np.inf))
        self.spans = [(max(on,float(r["from_s"]))+30,min(off,float(r["to_s"]))-30)
                      for r in stays if r["tag"]==name]
        self.bad = cfg["FAULTS"].get(name,[])

    def support(self,t):
        lo, hi = 100*(t-104),100*(t+20)
        skip = self.name=="sw15_091a"
        if skip and lo<644323 and hi>643200:
            return "skip"
        offset = self.offset + (1123 if skip and lo>=644323 else 0)
        a, b = (lo-offset)/100,(hi-offset)/100
        if a<0 or b>self.limit:
            return "extent"
        if not any(x<=a and b<=y for x,y in self.spans):
            return "wear/stay"
        if any(x-1<=b and a<=y+1 for x,y in self.bad):
            return "fault"
        i, j = self.times.searchsorted([lo,hi])
        assert j-i==1240
        if not (np.isfinite(self.a[i:j]).all() and np.isfinite(self.p[i:j]).all()):
            return "nonfinite"
        if self.p[j-800:j-200].min()<100:
            return "depth"
        return "ok"

    def block(self,t):
        # Six disjoint bins: five completed before t and one outcome.
        j = int(self.times.searchsorted(100*t))
        acc = self.a[j-1000:j+200].reshape(6,200,3)
        depths = self.p[j-600:j].reshape(3,200)
        x = (np.arange(200)-99.5)/10
        f = np.column_stack((depths.mean(axis=1), depths@x/(x@x))).ravel()
        radius = np.ptp(np.linalg.norm(acc[-1],axis=1))/2
        return Block(np.array([dynamics(q) for q in acc]),f,radius)


@dataclass
class Case:
    day: int
    t: int
    side: int
    a: Block
    b: Block

    def pressure(self):
        return np.r_[self.b.depth,self.a.depth,self.a.depth[-2]-self.b.depth[-2]]

    def outcome(self):
        return self.b.signal[5]-self.b.signal[4]


def observations(folder, verbose=True):
    metadata = inputs()
    rows = []
    total = 0
    for day,(first,second,offset,expected) in enumerate(PAIRS):
        tags = Tag(folder,first,0,metadata),Tag(folder,second,offset,metadata)
        schedule = range(0, min(int(v.times[-1])//100 for v in tags)+1,60)
        tab = [Counter(),Counter()]
        n = 0
        errors = []
        for t in schedule:
            status = [sensor.support(t) for sensor in tags]
            for log,key in zip(tab,status):
                log[key]+=1
            if status != ["ok","ok"]:
                continue
            x,y = (v.block(t) for v in tags)
            rows.extend((Case(day,t,0,x,y),Case(day,t,1,y,x)))
            errors.extend((y.radius,x.radius))
            n += 1
        total += len(schedule)
        if verbose:
            print(day,first,second,"scheduled",len(schedule),"paired",n,
                  "median tolerance g %.7f"%np.median(errors))
            for tag,log in zip(tags,tab):
                print(" ",tag.name,*("%s=%d"%v for v in sorted(log.items())))
        assert n==expected,(day,n,expected)
    assert total==2672 and len(rows)==1846
    return rows


def parent(rows,verbose=True):
    days = np.array([q.day for q in rows])
    x = np.array([np.r_[q.b.signal[2:5,0],q.a.signal[2:4,0],q.pressure()] for q in rows])
    recent = np.array([q.a.signal[4,0]-q.a.signal[3,0] for q in rows])
    delay = np.array([q.a.signal[1,0]-q.a.signal[0,0] for q in rows])
    y = np.array([q.outcome()[0] for q in rows])
    scores, losses = fit.estimate(x,recent,delay,y,days)
    if verbose:
        print("raw L, MSE order: history, recent, delayed. Gains relative to history")
        for d in range(4):
            fit.show(d,losses[days==d].mean(axis=0))
        fit.show("overall",scores)
    np.testing.assert_allclose(scores,[0.203153,0.202834,0.203199],atol=1e-6,rtol=0)
    if verbose:
        print("All 8 inputs and 923 paired times checked. Both prediction solvers agree.")


if __name__=="__main__":
    parent(observations(sys.argv[1]))
