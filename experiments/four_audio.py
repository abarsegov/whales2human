"""Arbitrary-position timing screen for 18 S19A views involved in #1050."""
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
from itertools import accumulate
from math import ceil
from pathlib import Path
import csv
import sys
import wave

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt

sys.path.insert(0,str(Path(__file__).resolve().parent))
from four_callers import gaps

S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
# SHA-256 of 1.wav, ..., 1501.wav LFS SHA-256 hex strings concatenated
# in number order, at orrp/DSWP a2e5d6dd02fc60343e1288c33314e14e8b7aa5be.
WAVS = "2f4772395931f7c1013a79bf73734c7f79a4e5a894b8afa891c80a0adddc4fc0"
TARGET = (337,338,339,340,466,468,487,488,492,493,3631,3632,3633,3634,3537,3538,3539,3540)


def signals(data):
    with wave.open(BytesIO(data)) as fh:
        hz,n,ch = fh.getframerate(),fh.getnframes(),fh.getnchannels()
        assert fh.getsampwidth()==2 and ch in (1,2)
        x = np.frombuffer(fh.readframes(n),"<i2").reshape(n,ch).astype(float)
    sos = butter(4,[2000,min(30000,.45*hz)],btype="bandpass",fs=hz,output="sos")
    power = sosfiltfilt(sos,x,axis=0)**2
    peaks = []
    for p in power.T:
        threshold = 100*np.median(p)
        ix = find_peaks(p,height=threshold,distance=ceil(.0005*hz))[0]
        peaks.append(ix[p[ix]>threshold])
    return hz,n,peaks


def screen(peaks,offsets,hz):
    # Return all possible starts with their largest nearest-click residual.
    if not len(peaks):
        return peaks,np.empty(0)
    pred = peaks[:,None]+offsets*hz
    at = np.searchsorted(peaks,pred)
    pad = np.r_[-np.inf,peaks,np.inf]
    worst = np.minimum(pred-pad[at],pad[at+1]-pred).max(axis=1)/hz
    return peaks,worst


def verify(peaks,offsets,hz,worst):
    # Interval intersection on raw sample indices, independent of the nearest-neighbor code.
    for tol in (.001,.00025):
        ok = np.ones(len(peaks),bool)
        for t in offsets:
            center = peaks+hz*t
            low = np.searchsorted(peaks,center-hz*(tol+1e-12))
            high = np.searchsorted(peaks,center+hz*(tol+1e-12),side="right")
            ok &= high>low
        assert np.array_equal(ok,worst<=tol+1e-12)
    # For every candidate independently find the closest measured peak
    # in seconds with a spatial index. Avoid repeated Python scans over
    # all peaks of the densest files.
    idx = np.flatnonzero(worst<=.001+1e-12)
    if len(idx):
        from scipy.spatial import cKDTree
        tree = cKDTree((peaks/hz).reshape(-1,1))
        target = peaks[idx,None]/hz+offsets
        dist,_ = tree.query(target.ravel()[:,None])
        direct = dist.reshape(target.shape).max(axis=1)
        assert np.max(abs(worst[idx]-direct))<1e-11


def starts(arrays,hz,tol):
    hits = [p[v<=tol+1e-12] for p,v in arrays]
    if len(hits)==1:
        return [(int(x),) for x in hits[0]]
    i,j = np.where(abs(hits[0][:,None]-hits[1][None,:])<=.002*hz)
    return list(zip(hits[0][i].tolist(),hits[1][j].tolist()))


def mapped(rows):
    groups = defaultdict(list)
    for i in range(2,220):
        r = rows[i]
        groups[r["REC"]].append((int(r["Whale"]),i))
    ordered = [i for group in groups.values() for _,i in sorted(group)]
    return dict(zip([j for j in range(1204,1423) if j!=1390],ordered,strict=True))


def run(s19,folder):
    if sha256(s19.read_bytes()).hexdigest()!=S19A:
        raise ValueError(s19)
    with s19.open(encoding="utf-8-sig",newline="") as f:
        rows = dict(enumerate(csv.DictReader(f),2))
    controls = mapped(rows)
    assert len(controls)==218
    table = {}
    for r in [*TARGET,*controls.values()]:
        h = gaps(rows[r])
        if r not in TARGET and (len(h)<4 or min(h)<.015):
            continue
        assert len(h)>=3 and min(h)>.001
        table[r] = [np.array(list(map(float,accumulate(v)))) for v in (h,h[::-1],h[-1:]+h[:-1])]
    hashes = []
    formats,candidates,test = Counter(),Counter(),Counter()
    found = defaultdict(list)
    for i in range(1,1502):
        data = (folder/f"{i}.wav").read_bytes()
        hashes.append(sha256(data).hexdigest())
        hz,n,peaks = signals(data)
        ch = len(peaks)
        formats[hz,ch] += 1
        if i in controls:
            assert (hz,ch)==(120000,2)
            assert abs(n-hz*(1+float(rows[controls[i]]["Duration"])))<=2
        ids = list(TARGET)
        if controls.get(i) in table:
            ids.append(controls[i])
            test["n"] += 1
        for r in ids:
            size = abs(n-hz*(1+table[r][0][-1]))<=2+1e-7
            if r in TARGET and size:
                print("length",r,i,hz,ch)
            for pattern,v in enumerate(table[r]):
                if v[-1]>(n-1)/hz+.001+1e-12:
                    continue
                channel = [screen(p,v,hz) for p in peaks]
                any_hit = any((w<=.001+1e-12).any() for _,w in channel)
                if r not in TARGET or any_hit:
                    for p,w in channel:
                        verify(p,v,hz,w)
                wide = starts(channel,hz,.001)
                tight = starts(channel,hz,.00025)
                def centered(events):
                    return [e for e in events if all(abs(x-hz*.5)<=.002*hz for x in e)]
                if r not in TARGET:
                    test[pattern,"anywhere"] += bool(wide)
                    test[pattern,"center"] += bool(centered(wide))
                    test[pattern,"tight"] += bool(centered(tight))
                    continue
                if any_hit:
                    candidates[pattern,ch,"any"] += 1
                if not wide:
                    continue
                candidates[pattern,ch,"wide"] += 1
                candidates[pattern,ch,"tight"] += bool(tight)
                candidates[pattern,ch,"margins"] += bool(centered(tight)) and size
                found[r,pattern].append((i,ch,len(wide),bool(centered(tight)) and size))
                print("placed",r,i,hz,ch,pattern,len(wide),len(tight),size,len(centered(tight)),
                      [tuple(round(x/hz,6) for x in a) for a in wide[:2]])
    assert sha256("".join(hashes).encode()).hexdigest()==WAVS
    print("verified",len(hashes),dict(formats))
    print("ordered",len(controls),"tested",test["n"],"recovery",test[0,"center"]/test["n"])
    for k in range(3):
        print("control",k,*(test[k,m] for m in ("anywhere","center","tight")))
        for ch in (1,2):
            print("target",k,ch,*(candidates[k,ch,m] for m in ("any","wide","tight","margins")))
    passed = []
    for r in TARGET:
        fwd = found[r,0]
        if len(fwd)==1 and len(table[r][0])>=4:
            i,ch,n,match = fwd[0]
            if ch==2 and n==1 and match and all(j!=i for j,*_ in found[r,1]+found[r,2]):
                passed.append((r,i))
    print("supported",passed)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
