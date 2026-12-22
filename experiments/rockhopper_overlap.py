"""RH-02. python -I rockhopper_overlap.py /outside/git/s6.npy"""
from itertools import combinations,product
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import find_peaks

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rockhopper_timing as rt

RATE = rt.FS
WINDOW = (9.74,10.17)
CENTRES = {'L':9.884698,'F':9.770125}


def independently(z,minimum):
    n = round(.0005*RATE)
    power = np.convolve(z*z,np.ones(n)/n,mode='same')
    floor = np.median(power)*10**.8
    pk = 1+np.flatnonzero((power[1:-1]>power[:-2]) & (power[1:-1]>power[2:]) &
                          (power[1:-1]>=floor))
    marked = np.zeros(len(z),bool)
    marks = []
    width = int(np.ceil(minimum*RATE))
    for i in pk[np.argsort(-power[pk])]:
        if not marked[i]:
            marked[max(0,i-width+1):i+width] = True
            if WINDOW[0]*RATE <= i <= WINDOW[1]*RATE:
                marks.append(i)
    return sorted(marks)


def enumerate_runs(loc,tag):
    choices = []
    for ids in combinations(range(len(loc)),4):
        points = loc[list(ids)]
        if abs(points[0]/RATE-CENTRES[tag])>.020:
            continue
        if np.all(np.abs(np.diff(points)*1000/RATE-rt.TEMPLATES[tag])<=18):
            choices.append(ids)
    return choices


def check(z,params,ms):
    p = uniform_filter1d(z*z,round(.0005*RATE))
    mid = np.median(p)
    loc,_ = find_peaks(p,height=mid*10**(params[2]/10),distance=ms*RATE/1000)
    loc = loc[(loc>=WINDOW[0]*RATE)&(loc<=WINDOW[1]*RATE)]
    db = 10*np.log10(p[loc]/mid)
    if params==rt.BANDS[0]:
        assert list(loc)==independently(z,ms/1000)
        print('independent peak positions match',len(loc))
    print('band threshold suppression',*params,ms)
    print('peaks',*('%.6f/%.2f'%(t/RATE,d) for t,d in zip(loc,db)))
    f = enumerate_runs(loc,'F')
    l = enumerate_runs(loc,'L')
    pairs = [(i,j) for i,j in product(f,l) if .05<=(loc[j[0]]-loc[i[0]])/RATE<=.15]
    shared = [(i,j) for i,j in pairs if len(set(i)&set(j))==1]
    print('runs F L',len(f),len(l),'one shared timing',len(shared))
    vals = []
    for i,j in pairs:
        if set(i)&set(j):
            continue
        a,b = db[list(i)],db[list(j)]
        spread = max(np.ptp(a),np.ptp(b))<=14
        level = np.median(a)<20<=np.median(b)
        x,y = loc[list(i)]*1000/RATE,loc[list(j)]*1000/RATE
        sep = np.min(abs(x[:,None]-y))
        gap = np.max(abs(np.diff(x)-np.diff(y)))
        mismatch = np.ptp(y-x)/2
        vals.append((i,j,spread,level,sep,gap,mismatch))
    print('disjoint timing spread median both',len(vals),sum(int(z[2]) for z in vals),
          sum(int(z[3]) for z in vals),sum(int(z[2] and z[3]) for z in vals))
    for i,j,s,m,sep,gap,mismatch in vals:
        print('  F',*i,'L',*j,'spread',int(s),'median',int(m),
              'sep, gap, best fixed-delay max error ms %.3f %.3f %.3f'%(sep,gap,mismatch))
    for title,group in [('timing',vals),('full',[u for u in vals if u[2] and u[3]])]:
        if group:
            print(title,'max separation %.3f min worst gap difference %.3f min fixed error %.3f ms'%
                  (max(z[4] for z in group),min(z[5] for z in group),min(z[6] for z in group)))
    for i,j in shared:
        print('  shared F',*i,'L',*j)


if __name__=='__main__':
    audio = rt.read(sys.argv[1])
    for config in rt.BANDS:
        filt = rt.band(audio,*config[:2])
        for distance in (8,2):
            check(filt,config,distance)
