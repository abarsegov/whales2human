"""Test the separation of wearer labels after inferring listeners without those labels."""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from statistics import median
import subprocess
import sys

import numpy as np
from scipy.signal import butter,find_peaks,hilbert,sosfiltfilt
import xlrd

PINS = {
    "inputs.sha256":"1adef0b722b52b61235717c3a09cc25107e02c18f135b1fc55a821721643c78b",
    "sensor-shape.sha256":"bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac",
    "may-audio.sha256":"79b905ad4ea01a7eb9f2bc1d3777592b3ef12242848f2f08089458058c8f8a86",
}
CLIPS = {"140a":(2,3,15,16),"140b":(11,12,13,14,25,27),"143a":range(1,10)}
RATE = 60000


def sources(folder):
    hashes = {}
    for name,d in PINS.items():
        content = (folder/name).read_bytes()
        assert sha256(content).hexdigest()==d
        for line in content.decode().splitlines():
            h,file = line.split()
            key = Path(file).name
            assert hashes.setdefault(key,h)==h
    return hashes


def read(folder,hashes,name):
    xls = folder/(name+".xls")
    flac = folder/(name+".flac")
    for path in (xls,flac):
        assert sha256(path.read_bytes()).hexdigest()==hashes[path.name]
    fmt = subprocess.check_output(["ffprobe","-v","error","-select_streams","a:0",
        "-show_entries","stream=codec_name,sample_rate,channels,bits_per_raw_sample",
        "-of","csv=p=0",str(flac)],text=True).strip()
    assert fmt=="flac,60000,1,16",fmt
    raw = subprocess.check_output(["ffmpeg","-nostdin","-v","error","-i",str(flac),"-f","s16le","-"])
    sig = np.frombuffer(raw,dtype="<i2").astype(float)
    sos = butter(4,[2000,24000],btype="bandpass",fs=RATE,output="sos")
    signal = sosfiltfilt(sos,sig)
    sheet = xlrd.open_workbook(file_contents=xls.read_bytes()).sheet_by_index(0)
    times = {}
    for j in range(1,sheet.nrows):
        marks = [float(x) for x in sheet.row_values(j)[4:] if x!=""]
        if len(marks)>=2:
            times[j+1] = marks
    return signal,times,sheet


def peak(x):
    loc = find_peaks(x)[0]
    loc = loc[(loc>=108)&(loc<=300)]
    if not len(loc):
        return None
    k = int(loc[x[loc].argmax()])
    a,b,c = x[k-1:k+2]
    offset = .5*(a-c)/(a-2*b+c) if a-2*b+c else 0
    assert abs(offset)<=.500001
    return float(k+offset)/60


def measure(x,times,alternative):
    if any(b<=a for a,b in pairwise(times)):
        return None
    curves = []
    for time in times:
        t = round(time*RATE)
        start,end = t-120,t+240+int(alternative)
        if start<0 or end>len(x):
            return None
        at = start+np.argmax(abs(x[start:end]))
        a,b = at-30,at+480+int(alternative)
        if a<0 or b>len(x):
            return None
        env = abs(hilbert(x[a:b]))
        y = env-np.median(env)
        c = np.correlate(y,y,"full")[len(y)-1:]
        if c[0]<=0:
            return None
        verify = np.fft.irfft(abs(np.fft.rfft(y,n=1024))**2,n=1024)[:len(y)]
        assert max(abs(verify-c))/c[0]<1e-10
        curves.append(c/c[0])
    ac = np.array(curves)
    p = peak(ac.mean(0))
    if p is None or len(times)<4:
        return None
    peaks = [peak(c) for c in curves] if alternative else (ac[:,108:301].argmax(1)+108)/60
    agree = sum(v is not None and abs(p-v)<=.05 for v in peaks)
    if 5*agree<3*len(times):
        return None
    precision = None
    if len(times)>=6:
        odd,even = peak(ac[::2].mean(0)),peak(ac[1::2].mean(0))
        if odd is not None and even is not None:
            precision = abs(odd-even)
    return p,precision


@dataclass
class Listener:
    center: float
    own: set
    cue: set


def listeners(estimates,strict):
    mad,need,radius = (.02,15,.03) if strict else (.035,8,.05)
    groups = []
    for p in sorted(estimates.values()):
        if not groups or p-groups[-1][-1]>.04:
            groups.append([])
        groups[-1].append(p)
    voices = [g for g in groups if len(g)>=8]
    centers = [median(g) for g in voices]
    out = []
    for i,(group,mu) in enumerate(zip(voices,centers)):
        if median(abs(p-mu) for p in group)>mad:
            continue
        if any(abs(x-mu)<.10 for j,x in enumerate(centers) if i!=j):
            continue
        own = {r for r,p in estimates.items() if abs(p-mu)<=radius}
        cue = {r for r,p in estimates.items() if abs(p-mu)>=.10}
        assert not own & cue
        if len(own)>=need:
            out.append(Listener(mu,own,cue))
    return out


def audit(groups,labels,times,info):
    yes = {r for r,v in labels.items() if v==1}
    no = {r for r,v in labels.items() if v==0}
    total = Counter(files=1,rows=len(labels),wearer=len(yes),no_label=len(labels)-len(yes)-len(no),
                    listeners=len(groups),files_with=int(bool(groups)))
    pairs,recent,covered = set(),set(),set()
    for i,g in enumerate(groups):
        o,c = g.own & yes,g.cue & yes
        covered.update(g.own|g.cue)
        total["own"] += len(g.own)
        total["cue"] += len(g.cue)
        total["unknown"] += len(times)-len(g.own)-len(g.cue)
        total["exposed"] += bool(o and g.cue)
        total["split"] += bool(o and c)
        total["mixed"] += bool(o and g.own & no)
        for x in o:
            for y in c:
                pairs.add(tuple(sorted((x,y))))
                if 0<times[x][0]-times[y][-1]<=2:
                    recent.add((x,y))
        print("listener",info,i,round(g.center,6),"own_w other cue_w other",
              len(o),len(g.own & no),len(c),len(g.cue & no))
        if o and c:
            print("split",info,i,"own",sorted(o),"cue",sorted(c))
    total.update(dict(pairs=len(pairs),recent=len(recent),split_files=int(bool(pairs)),
                      evaluated=len(covered & (yes|no))))
    # Omit a row only once even if several listener decisions conflict with it.
    costs = []
    for w in range(-1,len(groups)):
        drop = set()
        for i,g in enumerate(groups):
            if i==w:
                drop.update((g.own & no)|(g.cue & yes))
            else:
                drop.update(g.own & yes)
        costs.append(len(drop))
    # Independently intersect possible wearer assignments for each row.
    masks = []
    for r in (yes|no):
        allowed = set(range(-1,len(groups)))
        for i,g in enumerate(groups):
            if r in g.own:
                if r in yes:
                    allowed.intersection_update({i})
                else:
                    allowed.discard(i)
            if r in yes and r in g.cue:
                allowed.discard(i)
        masks.append(allowed)
    assert costs==[sum(w not in mask for mask in masks) for w in range(-1,len(groups))]
    total["incompatible"] = min(costs)
    print("file",info,"rows wearer missing",len(labels),len(yes),total["no_label"],
          "listeners",len(groups),"pairs",len(pairs),"recent",sorted(recent),"costs",costs)
    return total


def run(pins,folder):
    roster = sources(pins)
    results = {}
    for tag in CLIPS:
        for number in CLIPS[tag]:
            name = f"sw{tag}_Coda_{number}"
            signal,times,sheet = read(folder,roster,name)
            candidates,precision = {},{}
            for alt in (False,True):
                measured = {r:measure(signal,t,alt) for r,t in times.items()}
                ipi = {r:v[0] for r,v in measured.items() if v is not None}
                errors = [v[1] for v in measured.values() if v and v[1] is not None]
                for strict in (False,True):
                    mode = ("closed" if alt else "primary")+("-strict" if strict else "")
                    candidates[mode] = listeners(ipi,strict),len(ipi)
                    precision[mode] = errors
            labels = {r:sheet.cell_value(r-1,1) for r in times}
            for mode,(voices,n) in candidates.items():
                total = audit(voices,labels,times,mode+" "+name)
                total["reliable"] = n
                results[mode,tag,number] = total,precision[mode]
    for mode in ["primary","primary-strict","closed","closed-strict"]:
        for identify in ["140a","140b","143a","140","all"]:
            subset = [v for (k,t,i),v in results.items() if k==mode and (t.startswith(identify) or identify=="all")]
            total = Counter()
            diffs = []
            for counts,err in subset:
                total.update(counts)
                diffs.extend(err)
            if identify=="all":
                assert total["files"]==19
            print("summary",mode,identify,"precision",len(diffs),round(median(diffs),7) if diffs else None,
                  dict(total))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
