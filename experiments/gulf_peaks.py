"""GF-06 | python -IB gulf_peaks.py PRIVATE_CACHE/s6.npy"""
from pathlib import Path
import sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import hilbert

sys.path.insert(0,str(Path(__file__).resolve().parent))
from gulf_views import EARLY,GROUPS,GRID,MARKS,anchors,band,envelope,ms,power,read

TICKS = np.rint(GRID*100).astype(int)


def shape(x):
    e = np.abs(hilbert(x))
    lag = np.array([ms(v) for v in GRID])
    dot = np.correlate(e,e,'full')[len(e)-1+lag]
    q = np.r_[0.,np.cumsum(e*e)]
    return dot/np.sqrt(q[len(e)-lag]*(q[-1]-q[lag]))


def pair(values,sigma):
    z = gaussian_filter1d(values,sigma,mode='reflect',truncate=4)
    local = 1+np.flatnonzero((z[1:-1]>z[:-2])&(z[1:-1]>z[2:]))
    def peak(lo,hi):
        a = local[(TICKS[local]>=lo)&(TICKS[local]<=hi)]
        return int(a[z[a].argmax()]) if len(a) else None
    a,b = peak(290,305),peak(310,325)
    depth = min(z[a],z[b])-min(z[a:b+1]) if a is not None and b is not None else 0.
    pos = [TICKS[i] if i is not None else 0 for i in [a,b]]
    return bool(depth>=.01),pos,depth,TICKS[z.argmax()]


def calibrate(x,ix,width,sigma):
    h = ms(width/2)
    true = false = 0
    for i in ix:
        w = ms(.25)
        p = i-w+np.argmax(abs(x[i-w:i+w+1]))
        wave = np.hanning(2*h+1)*x[p-h:p+h+1]
        for shifts in [[298],[318],[298,318]]:
            y = np.zeros(ms(1)+ms(11))
            for t in [0]+shifts:
                j = ms(1)+ms(t/100)
                y[j-h:j+h+1] += wave*(.5 if t else 1.)
            yes,(a,b),_,_ = pair(shape(y),sigma)
            if len(shifts)==1:
                false += int(yes)
            else:
                true += int(yes and abs(a-298)<=5 and abs(b-318)<=5)
    print('control width sigma',width,sigma,'recovered of 26',true,'false of 52',false)
    return true>=21 and false<=2


def run(raw):
    rows = [g for p in zip(EARLY,GROUPS) for g in p]
    calibration = []
    passed = {}
    for lo,hi in [(3000,16000),(5000,20000)]:
        x = band(raw,lo,hi)
        p = power(x)
        ix = [anchors(row,p) for row in rows]
        print('group band',lo,hi)
        for sigma in [2,5]:
            for width in [.4,.8]:
                ok = calibrate(x,np.concatenate(ix),width,sigma)
                if sigma==2 and width==.4:
                    calibration.append(ok)
            for tag,anchors0 in zip(MARKS,ix):
                found = []
                for i in anchors0:
                    cut = x[i-ms(1):i+ms(11)]
                    v = shape(cut)
                    np.testing.assert_allclose(gaussian_filter1d(v,5),envelope(cut),atol=1e-10,rtol=0)
                    yes,(a,b),depth,win = pair(v,sigma)
                    found.append(yes)
                    print('peak',lo,sigma,tag,len(found),'short long depth winner resolved',
                          a or '-',b or '-',f'{depth:.5f}',win,yes)
                passed[lo,sigma,tag] = np.array(found)
    for tag in MARKS:
        joint = passed[3000,2,tag]&passed[5000,2,tag]
        heavy = passed[3000,5,tag]&passed[5000,5,tag]
        print('summary',tag,'both bands',sum(joint),'heavy',sum(heavy),'all settings',sum(joint&heavy),'n',len(joint))
        if len(joint)==5:
            print('decision',tag,'calibrated',all(calibration),'four or more',bool(sum(joint)>=4))
    print('check normalized curves agree with GF-05 at 0.05 ms smoothing')


if __name__=='__main__':
    run(read(Path(sys.argv[1])))
