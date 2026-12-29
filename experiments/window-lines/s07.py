"""Single-file search. See s07-plan.md. Inputs: S01, S19A, mend.py, hf7.json, WAV directory."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from decimal import Decimal as D
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from tempfile import TemporaryDirectory
import io
import json
import runpy
import sys
import wave

import numpy as np

here = Path(__file__).resolve().parent
q = runpy.run_path(str(here / "public.py"))
s01, source, repair, meta, audio = map(Path,sys.argv[1:])
q["author_hash"](repair, "ef3cc9354ed76bdcd763c9cb080787f31c097dda4bcdad508271ac068c2aac17")
q["author_hash"](repair.with_name("rows.csv"),"cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494")
assert sha256(s01.read_bytes()).hexdigest()=="1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
original = q["load"](source, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
cuts = {int(r["line"]):len(r["clicks"].split()) for r in q["load"](repair.with_name("rows.csv"))}
meta=json.loads(meta.read_bytes())
assert meta["sha"]=="a2e5d6dd02fc60343e1288c33314e14e8b7aa5be"
hashes={r["rfilename"]:r["lfs"]["sha256"] for r in meta["siblings"] if r["rfilename"].endswith(".wav")}
assert set(hashes)=={f"{i}.wav" for i in range(1,1502)}
formats, rows = {}, {}
for i in range(1,1502):
    path=audio/f"{i}.wav"
    assert sha256(path.read_bytes()).hexdigest()==hashes[path.name]
    with wave.open(str(path)) as f:
        assert f.getsampwidth()==2 and f.getcomptype()=="NONE"
        formats[i]=f.getframerate(), f.getnchannels(), f.getnframes()
print("verified",len(formats),"files",sorted(Counter(x[:2] for x in formats.values()).items()))
recs = list(dict.fromkeys(r["REC"] for r in original[:218]))
ordered = sorted(range(218),key=lambda i:(recs.index(original[i]["REC"]),int(original[i]["Whale"]),i))
controls = {i:original[j] for i,j in zip((i for i in range(1204,1423) if i!=1390),ordered,strict=True)}
for i,row in controls.items():
    candidates = [r for r in original[:218] if abs((1+D(r["Duration"]))*formats[i][0]-formats[i][2])<=2]
    assert candidates == [row]
durations=sum(abs((1+D(r["Duration"]))*formats[i][0]-formats[i][2])<=2 for i,r in controls.items())
print("calibration durations within two samples",durations,"of",len(controls))
assert durations==218


def grid(t):
    return int(t*2000+D(".5"))


def train(row, kind):
    n, gaps, clicks = q["ticks"](row)
    assert len(clicks)==n
    if kind==1:
        gaps=gaps[::-1]
    if kind==2:
        gaps=gaps[-1:]+gaps[:-1]
    return tuple(accumulate(gaps,initial=clicks[0]))


def template(series):
    start=min(v[0] for v in series)
    final=grid(max(v[-1] for v in series)-start)
    groups=[]
    for i,marks in enumerate(series):
        keep=[grid(t-start) for t in marks if not any(
              abs(t-z)<=D(".002") for j,w in enumerate(series) if j!=i for z in w)]
        if len(keep)<5:
            return None
        groups.append(keep)
    return final, groups


with TemporaryDirectory(dir=repair.parent) as td:
    for mode in ("gaps","S01"):
        out=Path(td)/"parts.csv"
        with redirect_stdout(io.StringIO()):
            runpy.run_path(str(repair))["main"](source,out,s01=s01 if mode=="S01" else None)
        keys=[(i,1) for i in range(2,len(original)+2)]
        keys += [(i,k) for i,n in sorted(cuts.items()) for k in range(2,n+1)]
        data=dict(zip(keys,q["load"](out),strict=True))
        rows[mode] = dict(X=data[3228,1],Y=data[3228,2],Z=data[3228,3],
                          B=data[3229,1],C=data[3230,1])
for label in "XBC":
    assert rows["gaps"][label]==rows["S01"][label]
for label in "YZ":
    assert q["ticks"](rows["gaps"][label])[1]==q["ticks"](rows["S01"][label])[1]

patterns={}
for mode,tab in rows.items():
    for k in range(3):
        for x in "XBC":
            for y in "YZ":
                patterns[mode,x+y,k]=template([train(tab[x],k),train(tab[y],k)])
        if mode=="gaps":
            for x in "XYZBC":
                patterns["single",x,k]=template([train(tab[x],k)])


def impulses(signal, hz):
    a=np.abs(np.diff(signal.astype("int32")))
    selected=np.flatnonzero(a>12*max(1,np.median(a)))+1
    n=((len(signal)-1)*4000+hz)//(2*hz)+1
    mask=np.zeros(n,dtype=bool)
    mask[(selected*4000+hz)//(2*hz)]=True
    bits=int.from_bytes(np.packbits(mask,bitorder="little").tobytes(),"little")
    widened=bits | (bits<<1) | (bits>>1) | (bits<<2) | (bits>>2)
    return mask,widened


def placements(mask, bits, pattern):
    if not pattern or len(mask)<=pattern[0]:
        return 0
    last,parts=pattern
    allowed=(1<<(len(mask)-last))-1
    for group in parts:
        perfect=one=allowed
        for t in group:
            hit=bits>>t
            one=(one & hit) | perfect
            perfect &= hit
        allowed &= one
    # A second search computes the number of supported marks at every valid offset.
    nearby=np.convolve(mask.astype("int8"),np.ones(5,dtype="int8"),"same")>0
    width=len(mask)-last
    possible=np.ones(width,dtype=bool)
    for group in parts:
        count=np.zeros(width,dtype="int16")
        for t in group:
            count+=nearby[t:t+width]
        possible &= count>=len(group)-1
    assert int.from_bytes(np.packbits(possible,bitorder="little"),"little")==allowed
    # Validate every reported offset by direct array lookup, independent of shift logic.
    if allowed:
        starts=np.flatnonzero(np.unpackbits(np.frombuffer(
            allowed.to_bytes((len(mask)+7)//8,"little"),dtype="uint8"),bitorder="little"))
        assert starts[-1]+last < len(mask)
        for group in parts:
            idx=starts[:,None,None]+np.array(group)[None,:,None]+np.arange(-2,3)
            assert (mask[idx.clip(0,len(mask)-1)].any(axis=2).sum(axis=1)>=len(group)-1).all()
    return allowed


lengths=Counter()
hits=defaultdict(set)
cal=Counter()
for i,(hz,ch,n) in formats.items():
    with wave.open(str(audio/f"{i}.wav")) as f:
        pcm=np.frombuffer(f.readframes(n),dtype="<i2").reshape(n,ch)
    signals=[impulses(pcm[:,a],hz) for a in range(ch)]
    if i in controls:
        r=controls[i]
        count,gaps,clicks=q["ticks"](r)
        if count>=5 and len(clicks)==count and min(gaps)>=D(".015"):
            cal["eligible"]+=1
            for k in range(3):
                p=template([train(r,k)])
                if any(placements(m,b,p) & (511<<996) for m,b in signals):
                    cal[k]+=1
    for key,p in patterns.items():
        if not p or len(signals[0][0])<=p[0]:
            continue
        lengths[key]+=1
        if any(placements(m,b,p) for m,b in signals):
            hits[key].add(i)
print("near expected crop: eligible forward reversed rotated",cal["eligible"],*[cal[k] for k in range(3)])
ok=cal[0]>max(cal[1],cal[2])
for (mode,label,k),p in patterns.items():
    if k:continue
    matched=[hits[mode,label,r] for r in range(3)]
    line=[mode,label,"long enough",lengths[mode,label,0],"hits",*map(len,matched)]
    if mode!="single":
        other="S01" if mode=="gaps" else "gaps"
        unique=matched[0]-matched[1]-matched[2]-hits[other,label,0]
        line+=["candidate clips",sorted(unique) if ok else "failed calibration"]
    print(*line)
