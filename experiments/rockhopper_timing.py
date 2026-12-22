"""RH-01. python -I rockhopper_timing.py /outside/git/s6.npy"""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, find_peaks, sosfiltfilt

FS = 197368
DIGEST = 'dc3f7fa93bd8c22c0e76025e739018dbbec0b18bb7b77e82c1b4c1a2ad055ede'
BANDS = [(3000,16000,8),(5000,20000,8),(2000,12000,8),(3000,16000,10)]
TEMPLATES = {'L':(80,110,70), 'F':(110,110,110)}


def read(path):
    if not __debug__:
        raise RuntimeError('requires assertions')
    x = np.load(path, allow_pickle=False)
    assert x.dtype == np.dtype('<i4') and x.shape==(17*FS,)
    assert sha256(x.tobytes()).hexdigest()==DIGEST
    return x.astype(float)/2**31


def band(x,low,high):
    return sosfiltfilt(butter(4, [low,high], btype='bandpass',fs=FS,output='sos'), x)


def detect(x,low,high,limit):
    z = band(x,low,high)
    power = uniform_filter1d(z*z,round(.0005*FS))
    med = np.median(power)
    loc,_ = find_peaks(power, height=med*10**(limit/10), distance=.008*FS)
    db = 10*np.log10(power[loc]/med)
    return loc,db


@dataclass
class Run:
    tag: str
    cost: float
    loc: np.ndarray
    db: np.ndarray

    @property
    def t(self):
        return self.loc / FS

    def matches(self,other):
        return self.tag==other.tag and abs(self.t[0]-other.t[0])<=.015


def runs(loc,db):
    times = loc*(1000/FS)
    def extend(idx,tag):
        if len(idx)==4:
            z = db[idx]
            middle = np.median(z)
            if np.ptp(z)>14 or (tag=='L')!=(middle>=20):
                return
            delta = np.diff(times[idx])-TEMPLATES[tag]
            cost = np.sum((delta/18)**2)+np.sum(((z-middle)/10)**2)
            yield Run(tag,cost,loc[idx],z)
            return
        center = times[idx[-1]]+TEMPLATES[tag][len(idx)-1]
        a = int(times.searchsorted(center-18))
        b = int(times.searchsorted(center+18,side='right'))
        for other in range(a,b):
            yield from extend(idx+[other],tag)
    all_runs = [r for tag in TEMPLATES for i in np.flatnonzero((loc>=3*FS)&(loc<14*FS))
                for r in extend([i],tag)]
    kept = []
    used = set()
    for r in sorted(all_runs,key=lambda r:(r.cost,r.loc[0])):
        if used.intersection(r.loc):
            continue
        if any(s.tag==r.tag and abs(s.t[0]-r.t[0])<.35 for s in kept):
            continue
        used.update(r.loc)
        kept.append(r)
    return sorted(kept,key=lambda r:r.loc[0]),Counter(r.tag for r in all_runs)


def pairs(kept):
    return [(f,l) for f in kept for l in kept if f.tag=='F' and l.tag=='L' and
            .05 <= l.t[0]-f.t[0] <= .15 and l.t[0]<f.t[-1]]


def summarize(x,params):
    loc,db = detect(x,*params)
    kept,count = runs(loc,db)
    print('Hz, dB',params,'peaks in 17 s',len(loc),'candidates L F',count['L'],count['F'])
    for r in kept:
        print(r.tag,'start %.6f gaps ms'%r.t[0],*('%.2f'%v for v in 1000*np.diff(r.t)),
              'dB',*('%.2f'%z for z in r.db),'cost %.4f'%r.cost)
    lev = {tag:[d for r in kept if r.tag==tag for d in r.db] for tag in TEMPLATES}
    sep = np.median(lev['L'])-np.median(lev['F']) if all(lev.values()) else np.nan
    ok = len(lev['L'])>=8 and len(lev['F'])>=12 and len(pairs(kept))>=1 and sep>=8
    print('L F',len(lev['L'])//4,len(lev['F'])//4,'difference %.2f'%sep,'overlaps',
          len(pairs(kept)),'criterion',bool(ok))
    return kept


def main(path):
    x = read(path)
    primary,*others = [summarize(x,p) for p in BANDS]
    for r in primary:
        print('matched starts',r.tag,'%.6f'%r.t[0],
              *(int(any(r.matches(k) for k in run)) for run in others))
    for f,l in pairs(primary):
        matched = [any(f.matches(a) and l.matches(b) for a,b in pairs(other)) for other in others]
        print('overlap F L start %.6f %.6f lead %.3f ms'%(f.t[0],l.t[0],1000*(l.t[0]-f.t[0])),
              'repeats',sum(matched),'of 3', 'passes',sum(matched)>=2)


if __name__=='__main__':
    main(Path(sys.argv[1]))
