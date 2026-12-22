"""RH-04. Python 3.12, NumPy and SciPy. Input is RH-00 s6.npy."""
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import rockhopper_delay as rd

MS = rd.MS
H = round(.5*MS)
LAGS = np.arange(int(np.ceil(12*MS)),int(np.floor(12.6*MS))+1)
RADIUS = np.arange(-H,H+1)
W = len(RADIUS)
DELTA = np.arange(LAGS[0]-H,LAGS[-1]+H+1)
N = 1000


def extrema(template,segments):
    # One correlation for each allowable discrete lag. Sliding sums give
    # mean-removed target energy. Cross-products use a centred template.
    x = template - template.mean()
    def rolling(u):
        v = np.pad(u.cumsum(axis=1),((0,0),(1,0)))
        return v[:,W:]-v[:,:-W]
    e = rolling(segments**2) - rolling(segments)**2/W
    dots = np.stack([np.correlate(y,x,mode='valid') for y in segments])
    assert (e>0).all() and dots.shape==(len(segments),len(LAGS))
    corr = dots / np.sqrt(e*(x@x))
    k = abs(corr).argmax(axis=1)
    return corr[np.arange(len(k)),k], LAGS[k]


def recovered(r,lag,sign):
    good = np.zeros(len(r),bool)
    for subset in combinations(range(4),3):
        good |= ((r[:,subset]*sign>=.6).all(axis=1) &
                 (np.ptp(lag[:,subset],axis=1)<=.25*MS))
    return good


def evaluate(z,idx,times,planted,title):
    rows = []
    for k,p in enumerate(idx):
        template = z[p+RADIUS]
        observed = z[p+DELTA]
        r,t = extrema(template,observed[None,:])
        ref = rd.search(z,p,p,12.3,1)
        assert np.isclose(r[0],ref[0],atol=1e-10,rtol=0) and t[0]==round(ref[1]*MS)
        # Each sampled centre is the nominal location of the delayed copy.
        background = z[times[:,k,None]+DELTA[None,:]-round(12.3*MS)]
        signal = z[p+DELTA[None,:]-planted[:,k,None]]
        rows.append((template,background,signal))
    print(title, 'independent agreement 4/4')
    for level in (0,.04,-.04,.08,-.08):
        response = [extrema(x,noise+level*signal) for x,noise,signal in rows]
        r,t = (np.stack(v,axis=1) for v in zip(*response))
        split = (np.sum(r>=.6,axis=1)==2)&(np.sum(r<=-.6,axis=1)==2)
        pos = recovered(r,t,1)
        neg = recovered(r,t,-1)
        assert not (pos&neg).any()
        if not level:
            print('background either',int((pos|neg).sum()),'split',int(split.sum()))
        else:
            sign_ok = np.sign(r)==np.sign(level)
            lag_ok = abs(t-planted)<=.03*MS
            n = int((pos if level>0 else neg).sum())
            print('%+.2f'%level,'recovered',n,'split',int(split.sum()),
                  'correct sign',int(sign_ok.sum()),'sign and lag',int((sign_ok&lag_ok).sum()),
                  '>=900',n>=900)


def main(path):
    audio = rd.rt.read(path)
    early,loud,_ = rd.centers(audio)
    z = rd.rt.band(audio,3000,16000)
    rng = np.random.default_rng(1062)
    times = rng.integers(int(np.ceil(.1*rd.rt.FS)),int(np.floor(16.9*rd.rt.FS))+1,size=(N,4))
    lags = np.rint((12.3+rng.uniform(-.05,.05,size=(N,4)))*MS).astype(int)
    print(N,'sets of four, pulse denominator',4*N,'per level and group')
    for idx,name in [(loud,'overlap'),(early,'earlier')]:
        evaluate(z,idx,times,lags,name)


if __name__=='__main__':
    main(sys.argv[1])
