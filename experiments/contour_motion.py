"""Pre-prefix pressure for #1039. No contour fitting. See contour-motion-plan.md."""
from collections import Counter
import csv
from fractions import Fraction as F
from hashlib import sha256
from math import ceil
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

PINS = {
    "sw15_090bprh10.mat":"277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "sw15_061bprh10.mat":"3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "sw15_085aprh10.mat":"4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc",
    "sw14_106bprh10.mat":"88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae",
    "sw15_078cprh10.mat":"88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "sw14_114bprh10.mat":"f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6",
    "sw14_119bprh10.mat":"782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
}
RELEASE = {"061b":26830,"085a":34260,"090b":32485,"106b":32175,"114b":23390,"119b":31620}
IDS = {"R035":(781,793),"R036":(921,935),"R087":(2498,2507)}
S = 10_000_000


def pinned(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path.name)


def reproduce(folder,dialogues,review):
    f = folder/"coda_exit_contour.py"
    pinned(f,"7d975553b8f27a85eeee9d883a94817776e0e74afe79ece5b24664bc3647b9be")
    api = runpy.run_path(str(f))
    tags,recs = api["read"](dialogues)
    flags = api["conflicts"](recs)
    mapped,_ = api["links"](tags,flags)
    pairs,n,_,_ = api["extract"](tags,recs,review,flags,mapped)
    assert n["eligible_windows"]==85 and len(pairs)==3 and n["two_tag"]==0
    assert {w["window"]:(w["far_row"],w["near_row"]) for w in pairs}==IDS
    with dialogues.open(newline="",encoding="utf8") as fp:
        marks = {i:r for i,r in enumerate(csv.DictReader(fp),2)}
    calls = {r.row:r for items in tags.values() for r in items}
    for w in pairs:
        for key in ["far","near"]:
            i = w[key+"_row"]
            r = marks[i]
            t = F(r["TsTo"])
            end = t+sum(F(r["ICI"+str(j)]) for j in range(1,5))
            assert calls[i].first==t*S and calls[i].fifth==end*S
            assert abs(float(w["exit_s"]-end)-w[key+"_lead"])<1e-7
    with review.open(newline="") as fp:
        cuts = [r for r in csv.DictReader(fp) if r["tag"] in api["DATES"]
                and r["check_tail"]=="0" and F(r["duration_seconds"])==210]
    assert len(cuts)==85
    print("pressure windows, pairs and stronger pairs",len(cuts),len(pairs),n["two_tag"],flush=True)
    return cuts,calls


def load(name,folders):
    path = next((folder/name for folder in folders if (folder/name).is_file()),None)
    if path is None:
        raise FileNotFoundError(name)
    pinned(path,PINS[name])
    d = loadmat(path,squeeze_me=True,variable_names=["p","pitch","fs"])
    fs = F(float(d["fs"]))
    assert fs in (10,F(25,2))
    tag = name[5:9]
    length = int((RELEASE[tag]-30)*fs) if tag in RELEASE else len(d["p"])
    p = d["p"][:length].copy()
    pitch = np.degrees(d["pitch"][:len(p)])
    p[0] = p[1]
    z = median_filter(p,size=5,origin=2,mode="nearest")
    for i in np.flatnonzero(~np.isfinite(p)):
        z[i:i+5] = np.nan
    z[:4] = np.nan
    # Reconstruct every threshold run independently of the indexed times.
    median = np.median(np.lib.stride_tricks.sliding_window_view(p,5),axis=1)
    contaminated = (~np.isfinite(np.lib.stride_tricks.sliding_window_view(p,5))).any(1)
    median[contaminated] = np.nan
    np.testing.assert_allclose(z[4:],median,rtol=0,atol=0,equal_nan=True)
    edges = np.diff(np.r_[0,(z<=10).astype(int),0])
    starts,stops = np.flatnonzero(edges==1),np.flatnonzero(edges==-1)
    exits = {int(b) for a,b in zip(starts,stops,strict=True)
             if b-a>=ceil(5*fs) and b<len(z) and z[b]>10}
    return p,z,pitch,fs,exits


def verify(cuts,folders):
    traces = {}
    times = {}
    assert set(w["sensor_file"] for w in cuts)==set(PINS)
    for name in PINS:
        track = load(name,folders)
        p,z,pitch,fs,exits = track
        count = 0
        for row in cuts:
            if row["sensor_file"]!=name:
                continue
            tag = row["tag"]
            assert name[5:9]==tag
            t = F(row["start_seconds"])+90
            assert F(row["end_seconds_exclusive"])==t+120
            k = round(t*fs)
            assert t*fs==k and k in exits
            assert z[k]>10 and max(z[k-ceil(5*fs):k])<=10
            a,b = int((t-90)*fs),int((t+120)*fs)
            assert 0<=a<b<min(len(z),len(pitch))
            assert np.isfinite(z[a:b+1]).all() and np.isfinite(pitch[a:b+1]).all()
            times[row["window_id"]] = tag,t
            count += 1
        traces[tag] = track
        print(name,"fs",float(fs),"verified",count,flush=True)
    assert len(times)==85
    return times,traces


def movement(track,t):
    p,z,pitch,fs,_ = track
    cuts = (t-11,t-6,t-1)
    a,b,c = (ceil(x*fs) for x in cuts)
    assert 0<=a<b<c<=len(z)
    for lo,hi,i,j in zip(cuts,cuts[1:],(a,b),(b,c)):
        assert list(range(i,j))==[k for k in range(i-2,j+2) if lo<=F(k)/fs<hi]

    def med(x):
        assert np.isfinite(x[a:c]).all()
        return float(np.median(x[a:b])),float(np.median(x[b:c]))

    d1,d2 = med(z)
    r1,r2 = med(p)
    q1,q2 = med(pitch)
    x = np.arange(c-b)/float(fs)
    y = z[b:c].astype(float)
    slope = np.dot(x-x.mean(),y-y.mean())/sum((x-x.mean())**2)
    np.testing.assert_allclose(slope,np.polyfit(x,y,1)[0],atol=1e-9)
    return d1,d2,d2-d1,r2-r1,slope,q1,q2


def run(folder,dialogues,review,*folders):
    cuts,calls = reproduce(folder,dialogues,review)
    times,traces = verify(cuts,folders)
    print("window row band click seconds lead shift depth1 depth2 delta raw_delta m/s pitch1 pitch2 meets raw_meets")
    near = Counter()
    robust = []
    for w,ids in IDS.items():
        tag,exit_time = times[w]
        for band,i in zip(("far","near"),ids,strict=True):
            for click,ticks in [("first",calls[i].first),("fifth",calls[i].fifth)]:
                t = F(ticks,S)
                both = []
                for shift in (-1,0,1):
                    depth = movement(traces[tag],t+shift)
                    hit,raw = depth[2]>=1,depth[3]>=1
                    print(w,i,band,click,f"{float(t):.7f}",f"{float(exit_time-t):.7f}",shift,
                          *(f"{v:.5f}" for v in depth),int(hit),int(raw))
                    both.append(hit and raw)
                    if band=="near":
                        near[click,shift] += int(hit)
                if band=="near" and click=="first" and all(both):
                    robust.append(w)
    print("near filtered by click and shift",dict(near),"robust before first",robust)
    print("tag windows above37 above10 raw37 raw10")
    for code in sorted(traces)+["all"]:
        subset = [(tag,t) for tag,t in times.values() if code in ("all",tag)]
        print(code,len(subset),*(sum(movement(traces[tag],t-offset)[index]>=1 for tag,t in subset)
                                  for index in (2,3) for offset in (37,10)))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
