"""CY-02. python -IB canyon_rhythm.py PRIVATE_CACHE"""
from bisect import bisect_left,bisect_right
from hashlib import sha256
from itertools import product
from math import ceil,fsum
from pathlib import Path
from statistics import median
import sys

import numpy as np
from scipy.signal import butter,find_peaks,sosfiltfilt

RATE = 9766
FIRST = (100,110,80)
SECOND = (120,180,220)
BETWEEN = (-60,40,200)
DIGEST = '432c3c35b0da95f94faca2a541381e16389a77fd781a5d64c988354db418a840'


def read(root):
    pcm = np.load(root/'overlap.npy',allow_pickle=False)
    assert pcm.shape==(125*RATE,4) and pcm.dtype==np.dtype('<i4')
    assert sha256(pcm.tobytes()).hexdigest()==DIGEST
    return pcm.astype(float)/2**31


def band(v,low,high):
    return sosfiltfilt(butter(4,[low,high],fs=RATE,btype='bandpass',output='sos'),v,axis=0)


def levels(y):
    energy = np.convolve(y*y,np.ones(39)/39,mode='same')
    reference = np.median(energy.reshape(-1,RATE),axis=1)
    assert np.all(reference>0)
    return 10*np.log10(np.maximum(1e-30,energy)/np.repeat(reference,RATE))


def ms(x):
    return 1000*x/RATE


def fit(points,expected,errors):
    for i,g in enumerate(expected):
        errors.append((ms(points[i+1]-points[i])-g)/15)


def trains(ids,power,template):
    def grow(p):
        if len(p)==4:
            if median(power[k] for k in p)>=10:
                yield p
            return
        lag = template[len(p)-1]
        lo = bisect_left(ids,p[-1]+(lag-30)*RATE/1000)
        hi = bisect_right(ids,p[-1]+(lag+30)*RATE/1000)
        for x in ids[lo:hi]:
            yield from grow(p+(x,))
    for x in ids:
        yield from grow((x,))


def choices(ids,power):
    a,b = [list(trains(ids,power,k)) for k in (FIRST,SECOND)]
    slots = [[],[],[]]
    for x,y in product(a,b):
        if y[0]<=x[0] or not set(x).isdisjoint(y):
            continue
        shift = ms(y[0]-x[-1])
        for i,ref in enumerate(BETWEEN):
            if abs(shift-ref)>60:
                continue
            errors = [(shift-ref)/30]
            fit(x,FIRST,errors)
            fit(y,SECOND,errors)
            score = fsum(min(24,power[k]) for k in x+y)-fsum(r*r for r in errors)
            slots[i].append((score,x+y))
    return slots


def solve(slots):
    # Slots 1 and 2 span <1.2 s even at the widest permitted timing.
    states = [(v,(p,)) for v,p in slots[0]]
    def ranking(item):
        return -item[0],item[1]
    for group in slots[1:]:
        new = []
        for v,p in group:
            prior = [w for w in states if p[0]-w[1][-1][0]>=1.2*RATE]
            if prior:
                val,path = min(prior,key=ranking)
                new.append((val+v,path+(p,)))
        states = new
    return min(states,key=ranking) if states else (float('-inf'),None)


def verify(score,path,levels,start):
    assert len({x for p in path for x in p})==24
    check = 0.
    for k,p in enumerate(path):
        assert all(start*RATE<=i<(start+13)*RATE and levels[i]>=6 for i in p)
        assert all(np.median(levels[list(q)])>=10 for q in [p[:4],p[4:]])
        a = np.diff(p[:4])*1000/RATE-FIRST
        b = np.diff(p[4:])*1000/RATE-SECOND
        h = (p[4]-p[3])*1000/RATE-BETWEEN[k]
        assert max(abs(np.r_[a,b]))<=30 and abs(h)<=60
        check += np.minimum(levels[list(p)],24).sum()-(a@a+b@b)/225-h*h/900
    assert abs(check-score)<1e-8 and min(np.diff([p[0] for p in path]))>=1.2*RATE


def locate(signal,lo=1800,hi=4200,report=True):
    power = levels(band(signal,lo,hi))
    peaks = find_peaks(power,distance=ceil(.025*RATE),height=6)[0]
    results = []
    for start in [*range(0,91,13),102]:
        ids = peaks[(start*RATE<=peaks)&(peaks<(start+13)*RATE)].tolist()
        slots = choices(ids,power)
        score,path = solve(slots)
        if path:
            verify(score,path,power,start)
        results.append(score)
        if report:
            print('window',lo,hi,start,'peaks slots score',len(ids),*map(len,slots),f'{score:.5f}')
    if report and path:
        for k,p in enumerate(path):
            print('pair',lo,k+1,'offset_s',f'{p[0]/RATE:.5f}','A intervals, separation, B intervals ms',
                  *(f'{a:.2f}' for a in np.diff(p)*1000/RATE))
            print('peaks',lo,k+1,'dB',*(f'{power[i]:.1f}' for i in p))
    return path,bool(path and score>max(results[:-1]))


def main(root):
    first = read(root)[:,0]
    a,yes = locate(first)
    b,alt = locate(first,1200,3600)
    if a and b:
        print('check aligned within 15ms',np.sum(abs(np.array(a)-np.array(b))<=.015*RATE))
    print('decision primary',yes,'sensitivity',alt)


if __name__=='__main__':
    main(Path(sys.argv[1]))
