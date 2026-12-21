"""Single-pulse visibility on sw061b. Run with assertions enabled.
python -I sw061b_visibility.py lead_placebo.py score.py S19A.csv DominicaCodas.csv S07
"""
import csv
import hashlib
import runpy
import shutil
import sys
import tempfile
import wave
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

import numpy as np

MS = 120
CENTER = 500 * MS
NEAR = (225,275,325,375)
LATE = tuple(range(525,976,50))
TAG = "sw061b"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def detector(path):
    raw = path.read_bytes()
    if digest(raw) != "85780131648b048e02add2d45338b75693f612b9865e15d2e79d5a7ba3554f93":
        raise ValueError("Expected #908 score.py at 4e5d97f2")
    code = raw.decode("utf-8")
    env = {"np":np, "MS":MS}
    # Only the three numerical functions. Time constants scale with MS.
    exec(compile(code[code.index("def detected("):code.index("def probes(")],
                 "score.py:detected,pulse,insert","exec"),env)
    return env["pulse"], env["insert"]


def events(lead,s19,s01):
    if digest(lead.read_bytes()) != "a15873890d4d11588d5b2f38499c1ccecc32c08920fcf6fd76f5e1b656cb533c":
        raise ValueError("Expected #865 lead_placebo.py at d42c70bf")
    api = runpy.run_path(str(lead))
    with tempfile.TemporaryDirectory() as d:
        for src,rel in [(s19,"S19A/dswp-2014-2016-retagged-maor-2025.csv"),
                        (s01,"S01/DominicaCodas.csv")]:
            dest = Path(d) / rel
            dest.parent.mkdir()
            shutil.copyfile(src,dest)
        rows,date = api["load"](d)
    api["flag_duplicates"](rows,date)
    iv,_ = api["build_intervals"](rows,date)
    unit = api["SEC"]
    tags = defaultdict(list)
    for w in rows:
        tags[w.tag].append(w)
    by_tag = {k:api["Tag"](v) for k,v in tags.items()}
    ncue = sum(api["ind"](by_tag[k].on,e+l,-1,0) for k,e,l,y,*_ in iv if y)
    assert (len(iv),sum(v[3] for v in iv),ncue) == (1002,959,262)
    tagged = tags[TAG]
    assert [w.line for w in tagged[:218]] == list(range(2,220))
    subjects = []
    for k,e,l,y,dur,*_ in iv:
        if k == TAG and y:
            w, = [r for r in tagged if r.focal == 1 and r.start == e+l]
            assert (w.end-w.start if w.complete else None) == dur
            if w.line <= 219:
                subjects.append(w)
    assert len(subjects) == len(set(w.line for w in subjects))
    print("all sw061b events",sum(k==TAG and y for k,e,l,y,*_ in iv),
          "mapped",len(subjects),"previous-second cue gate",ncue)
    return tagged,subjects,unit


def load_audio(s19,directory):
    with s19.open(encoding="utf-8-sig",newline="") as fh:
        first = list(csv.DictReader(fh))[:218]
    groups = defaultdict(list)
    for i,r in enumerate(first,2):
        groups[r["REC"]].append((int(r["Whale"]),i,r))
    order = [(i,r) for g in groups.values() for _,i,r in sorted(g)]
    audio,rec,hashes = {},{},[]
    for j,(i,r) in zip((v for v in range(1204,1423) if v != 1390),order,strict=True):
        path = directory / f"{j}.wav"
        hashes.append(digest(path.read_bytes()))
        with wave.open(str(path)) as wav:
            assert (wav.getframerate(),wav.getnchannels(),wav.getsampwidth()) == (120000,2,2)
            n = wav.getnframes()
            assert abs(n-(1+float(r["Duration"]))*120000) <= 2
            audio[i] = np.frombuffer(wav.readframes(n),"<i2").reshape(n,2)
        rec[i] = r["REC"]
    # SHA-256 of concatenated lowercase LFS SHA-256 strings from a2e5d6d.
    assert digest("".join(hashes).encode()) == "5b98f4119b7b42719441da4759657124b213eec8782d739a5f5f4f013a9c0d5f"
    return audio,rec

def place(x,t,donors,insert):
    if t < 75*MS+1 or t+25*MS >= len(x):
        return None
    hits,blocked,clips = insert(x,t,donors)
    mix = x[t-5*MS:t+5*MS+1]+donors
    clipped = ((mix > 32767) | (mix < -32768)).any(axis=1)
    assert clips == clipped.sum()
    return hits,clipped | bool(blocked),bool(blocked),clipped


class Rates:
    """Average within lag, then across available lags per event, then across events."""
    def __init__(self):
        self.measures = defaultdict(lambda: defaultdict(list))
        self.totals = defaultdict(Counter)

    def pair(self,name,line,a,b):
        if not len(a):
            return
        self.measures[name][line].append([a.mean(),b.mean()])
        self.totals[name].update(n=len(a),pre=int(a.sum()),post=int(b.sum()),
                                 preonly=int((a & ~b).sum()),postonly=int((b & ~a).sum()))

    def report(self,name,rec):
        d = {i:np.mean(v,axis=0) for i,v in self.measures[name].items()}
        if not d:
            print(name,"empty")
            return
        g = sorted({rec[i] for i in d})
        a,b = np.mean(list(d.values()),axis=0)
        print(name,"events",len(d),"REC",len(g),"lags",sum(map(len,self.measures[name].values())),
              dict(self.totals[name]),"pre post gap",np.round([a,b,a-b],7))
        if name == "near" and len(g)>1:
            omissions = {k:mean(x-y for i,(x,y) in d.items() if rec[i] != k) for k in g}
            print("omission min max",min(omissions.values()),max(omissions.values()),
                  "positive",sum(z>0 for z in omissions.values()),"of",len(g))
            print("by REC",[(k,sum(rec[i]==k for i in d),
                             round(mean(x-y for i,(x,y) in d.items() if rec[i]==k),5)) for k in g])


def late_report(late):
    for name in ["short","long"]:
        rows = late[name]
        if not rows:
            print("late",name,"empty")
            continue
        ref,lo,hi,seen,known = np.mean(rows,axis=0)
        print("late",name,"events",len(rows),"known ends",sum(int(v[4]) for v in rows),
              "sites",sum(int(v[3]) for v in rows),"/",len(rows)*len(LATE),
              "pre low high",np.round([ref,lo,hi],7),
              "relative",np.round([lo/ref,hi/ref],7) if ref else "undefined")

def evaluate(rows,targets,unit,audio,rec,pulse,insert,ch,gain):
    print("channel",ch+1,"gain",gain,flush=True)
    clicks = [t for w in rows for t in w.clicks]
    own = [t for w in rows if w.focal == 1 for t in w.clicks]
    bank = {w:pulse(audio[w.line][:,ch].astype(np.int32),CENTER) for w in rows
            if w.line in audio and w.focal == 0 and not w.flag
            and sum(abs(t-w.start)<=unit//40 for t in clicks)==1}
    counts,late,s = Counter(),defaultdict(list),Rates()
    for w in targets:
        i = w.line
        x = audio[i][:,ch].astype(np.int32)
        choices = [v for u,v in bank.items() if rec[u.line]!=rec[i] and abs(u.start-w.start)>11*unit//10]
        if not choices:
            counts["no_donor"] += 1
            continue
        donors = np.rint(np.array(choices)*gain).astype(np.int32)
        pre = []
        for ms in NEAR:
            a,b = [place(x,CENTER+sign*ms*MS,donors,insert) for sign in [-1,1]]
            assert a is not None and b is not None
            pre.append(a[0].mean())
            s.pair("near",i,a[0],b[0])
            clean = ~(a[1] | b[1])
            s.pair("clean",i,a[0][clean],b[0][clean])
            counts.update(blocked_pre=int(a[2]),blocked_post=int(b[2]),
                          clip_pre=int(a[3].sum()),clip_post=int(b[3].sum()))
            collision = any(abs(abs(t-w.start)-ms*unit//1000) <= unit//40 for t in own)
            s.pair("collision" if collision else "clear",i,a[0],b[0])
            if w.complete:
                t = CENTER+round((w.end-w.start)*120000/unit)+ms*MS
                after = place(x,t,donors,insert)
                if after is not None:
                    s.pair("after_end",i,a[0],after[0])
                else:
                    counts["no_end_site"] += 1
        if ch==0 and gain==1:
            group = ("long" if not w.complete or w.end-w.start>unit else
                     "short" if w.end-w.start<=unit//2 else None)
            if group:
                available = [place(x,CENTER+ms*MS,donors,insert) for ms in LATE]
                hits = [v[0].mean() for v in available if v is not None]
                n = len(LATE)
                late[group].append((mean(pre),sum(hits)/n,(sum(hits)+n-len(hits))/n,
                                    len(hits),w.complete))
    print("targets",len(targets),"isolated donors",len(bank),dict(counts))
    for k in ("near","clean","collision","clear","after_end"):
        s.report(k,rec)
    if ch==0 and gain==1:
        late_report(late)


def run(lead,code,s19,s01,directory):
    if not __debug__:
        raise RuntimeError("Assertions required")
    pulse,insert = detector(code)
    rows,targets,unit = events(lead,s19,s01)
    audio,rec = load_audio(s19,directory)
    for ch in (0,1):
        for gain in (1,.5):
            evaluate(rows,targets,unit,audio,rec,pulse,insert,ch,gain)


if __name__ == "__main__":
    run(*map(Path,sys.argv[1:]))
