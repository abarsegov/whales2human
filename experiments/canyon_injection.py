"""RH-07. Assess timing recovery and the order control on synthetic arrivals."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import permutations
from pathlib import Path
import re
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import canyon_pair as p

TRIALS = [(-5.,-22,.020),(-1.5,-6,-.040),(2.,11,.055),(5.5,24,-.010)]
BANDS = [(1800,4200),(1000,3400)]


def ties():
    totals = []
    for gaps in p.GAPS:
        exact = p.offsets(gaps)
        scores = np.zeros(max(exact)+12)
        scores[exact] = 15
        peaks = p.maximum_filter1d(scores,11)
        values = [p.group(peaks,0,1,p.offsets(order))[0] for order in permutations(gaps)]
        assert values[0]==15
        totals.append(int(sum(x==15 for x in values)))
    print('noiseless passing orders per group',totals,'tied pairs',np.prod(totals),'of 36')


def smoothed(x):
    sos = p.butter(4,BANDS[0],btype='bandpass',fs=p.RATE,output='sos')
    z = p.sosfiltfilt(sos,x,axis=0)
    return p.uniform_filter1d(z*z,11,axis=0)


def pulse():
    t = np.arange(-int(.004*p.RATE),int(.004*p.RATE)+1)/p.RATE
    w = np.cos(2*np.pi*2800*t)*np.exp(-.5*(t/.00030)**2)
    pad = np.pad(w,500)
    return w/np.sqrt(smoothed(pad)[len(pad)//2])


def inject(x,bg,db,trial):
    lag,slope,change = trial
    starts = np.rint(p.GRID*np.array([p.T0+lag,p.T0+lag+p.SEP+change])).astype(int)
    y = x.copy()
    w = pulse()
    for t,gaps in zip(starts,p.GAPS):
        for i in t+p.offsets(gaps):
            for c,m in enumerate(p.MULT):
                sample = p.STEP*(i+m*slope)
                k = sample//p.RATE
                l,r = [(j*p.RATE+p.STEP-1)//p.STEP for j in (k,k+1)]
                power = np.median(bg[l:r,c])*10**(db/10)
                begin = sample-len(w)//2
                y[begin:begin+len(w),c] += np.sqrt(power)*w
    return y, starts, slope


def check(x,band,truth=None):
    out = StringIO()
    with redirect_stdout(out):
        passed = p.pair_search(p.envelope(x,band))
    text = out.getvalue()
    score,slope_ms = map(float,re.search(r'best ([.\d]+) dB slope ([-.\d]+)',text).groups())
    first,last = map(int,re.search(r'grid (\d+) (\d+)',text).groups())
    order,wrong = [int(y) for y in re.findall(r'(?:actual|better) (\d+) /',text)]
    if truth is None:
        assert text.strip() in (Path(__file__).with_name('canyon-pair-output.txt')
                              .read_text(encoding='utf-8').replace('\r',''))
        print('original',band,score,order,wrong)
        return
    at,slope = truth
    err = 1000*(np.array([first,last])-at)/p.GRID
    delta = round(slope_ms*p.GRID/1000)-slope
    hit = bool(np.max(abs(err))<=5 and abs(delta)<=3)
    print('%4d %7.3f %+8.3f %+8.3f %+3d %2d %3d' %
          (band[0],score,*err,delta,order,wrong),hit,passed)
    return hit,passed


def main(path):
    if not __debug__:
        raise ValueError('assertions required')
    x = p.load(path)
    ties()
    for band in BANDS:
        check(x,band)
    bg = smoothed(x)[::p.STEP]
    print('Hz, score dB, first and second errors ms, slope error in steps, order rank,')
    print('displaced ties or better, located, accepted')
    for db in (15,8):
        trials = []
        for trial in TRIALS:
            print('dB',db,'trial',trial)
            y, starts, slope = inject(x,bg,db,trial)
            trials.append([check(y,b,(starts,slope)) for b in BANDS])
        a = np.asarray(trials)
        joint = int(a.all(axis=(1,2)).sum())
        print(db,'dB located / accepted per band',a.sum(axis=0).tolist(),
              'both located and accepted',joint,'of 4')
        if db==15:
            print('strong criterion',joint>=3)


if __name__=='__main__':
    main(Path(sys.argv[1]))
