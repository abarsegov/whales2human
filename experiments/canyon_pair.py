"""RH-06. Compare two frozen S6 patterns to the same nominal time on four channels."""
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
from scipy.signal import butter, sosfiltfilt

RATE = 9766
STEP = 5
GRID = RATE/STEP
T0 = 60 - .978 + 3.969286
SEP = 9.866498 - 3.969286
GAPS = ([.08118,.11413,.07297], [.100908,.104678,.070376])
MULT = np.array([0,1,3,4])
SLOPES = np.arange(-35,36)
HALF = int(.1*GRID)
PIN = 'acd077446614eb30435d7bb09dc08055801c835d2ea0d9138ce0aa8e5b801b2b'


def load(path):
    a = np.load(path,allow_pickle=False)
    assert a.shape==(137*RATE,4) and sha256(a.tobytes()).hexdigest()==PIN
    return a.astype(float)/2**31


def envelope(x, band):
    filt = butter(4,band,btype='bandpass',fs=RATE,output='sos')
    z = sosfiltfilt(filt,x,axis=0)
    power = uniform_filter1d(z*z,11,axis=0)[::STEP].copy()
    for k in range(len(x)//RATE):
        l,r = [(j*RATE + STEP-1)//STEP for j in (k,k+1)]
        power[l:r] /= np.median(power[l:r],axis=0)
    assert np.isfinite(power).all() and power.min()>0
    return 10*np.log10(power)


def offsets(gaps):
    return np.rint(GRID*np.cumsum([0,*gaps])).astype(int)


def third(a,b,c,d):
    # Second smallest of four. Works elementwise across time.
    lo = np.maximum(np.minimum(a,b), np.minimum(c,d))
    hi = np.minimum(np.maximum(a,b), np.maximum(c,d))
    return np.minimum(lo,hi)


def align(w, slope):
    # Values outside the recording never enter any search.
    return third(*(np.roll(w[:,i],-int(k*slope)) for i,k in enumerate(MULT)))


def group(signal,start,n,offset):
    return third(*(signal[start+p:start+p+n] for p in offset))


def alignment(e, slope, first, second):
    levels = []
    for start,gaps in zip([first,second],GAPS):
        for i in start+offsets(gaps):
            by_channel = [max(e[i+slope*k-5:i+slope*k+6,c]) for c,k in enumerate(MULT)]
            levels.append(sorted(by_channel)[1])
    return np.array(levels)


def pair_search(e):
    x = maximum_filter1d(e,size=11,axis=0)
    rng = np.random.default_rng(706)
    wrong = SEP + rng.choice([-1,1],199)*rng.uniform(1,40,199)
    delta = np.rint(np.r_[SEP,wrong]*GRID).astype(int)
    lo, last = int(np.ceil((T0-10)*GRID)), int(np.floor((T0+10)*GRID))
    n = last-lo+1
    assert lo+min(delta)-HALF-140-5 > 0
    assert last+max(delta)+HALF+140+5+int(.4*GRID) < len(e)
    variants = [[offsets(p) for p in permutations(g)] for g in GAPS]
    order = np.full((6,6),-np.inf)
    delayed = np.full(len(delta),-np.inf)
    profile = np.full(n,-np.inf)
    best = -np.inf
    shift = delta[0]
    for slope in SLOPES:
        trace = align(x,slope)
        first = [group(trace,lo,n,off) for off in variants[0]]
        full = group(trace,0,len(trace)-max(variants[1][0]),variants[1][0])
        anywhere = maximum_filter1d(full,size=2*HALF+1)
        second = [anywhere[lo+shift:lo+shift+n]]
        for off in variants[1][1:]:
            series = group(trace,lo+shift-HALF,n+2*HALF,off)
            second.append(maximum_filter1d(series,2*HALF+1)[HALF:HALF+n])
        for i,u in enumerate(first):
            for j,v in enumerate(second):
                val = np.minimum(u,v).max()
                order[i,j] = max(order[i,j],val)
        # Full lag and slope selection repeated for all wrong spacings.
        for k,d in enumerate(delta):
            value = np.minimum(first[0], anywhere[lo+d:lo+d+n]).max()
            delayed[k] = max(delayed[k],value)
        curve = np.minimum(first[0],second[0])
        np.maximum(profile,curve,out=profile)
        t = int(curve.argmax())
        if curve[t] > best:
            best = curve[t]
            start = lo+t
            left = start+shift-HALF
            end = left + int(np.argmax(full[left:left+2*HALF+1]))
            winner = int(slope),start,end
    assert best==delayed[0]==order[0,0]==profile.max()
    slope,start,end = winner
    single = alignment(e,*winner)
    reconstructed = min(sorted(s)[1] for s in single.reshape(2,4))
    assert abs(best-reconstructed) < 1e-8
    other = profile[np.abs(np.arange(lo,lo+n)-start)>GRID].max()
    count = int(sum(delayed[1:]>=best))
    rank = int(np.sum(order>=best))
    passed = best>=9 and rank==1 and count<=9 and best-other>=1
    print('best %.4f dB slope %.4f ms/25 m' % (best,1000*slope/GRID))
    print('grid',start,end,'lags relative to S6, s %+.6f %+.6f' %
          (start/GRID-T0,end/GRID-T0-SEP))
    print('third channel levels', ' '.join('%.3f' % x for x in single))
    print('order ties or better incl actual',rank,'/ 36 maximum %.4f' % order.max())
    print('displaced ties or better',count,'/ 199 median %.4f max %.4f' %
          (np.median(delayed[1:]),max(delayed[1:])))
    print('distant %.4f lead %.4f pass' % (other,best-other),bool(passed))
    return bool(passed)


def main(path):
    if not __debug__:
        raise ValueError('assertions required')
    x = load(path)
    result = []
    for band in [(1800,4200),(1000,3400)]:
        print('band Hz',band)
        result.append(pair_search(envelope(x,band)))
    print('timing anchor accepted',all(result))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
