"""GF-01. Targeted check for an unlisted final click in the July 9 S6 example."""
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfiltfilt, fftconvolve

FS = 197368
START = 262
DIGEST = '4d1855589d90c09c6e5d21db998d61d6a93a7b8eb9767b7ebca3f5ec7feff744'
GROUPS = [(280.7191,101.1,84.9,90.6), (285.4855,92.6,88.1,95.4),
          (289.7028,92.7,80.8,None)]


def read(path):
    if not __debug__:
        raise RuntimeError('requires assertions')
    a = np.load(path, allow_pickle=False)
    assert a.shape == (48*FS,) and a.dtype == np.dtype('<i4')
    assert sha256(a.tobytes()).hexdigest() == DIGEST
    return a.astype(float)/2**31


def ms(t):
    return round(t*FS/1000)


def band(a,low,high):
    return sosfiltfilt(butter(4,[low,high],fs=FS,btype='bandpass',output='sos'),a)


def power(x):
    return uniform_filter1d(x*x,ms(.5))


def center(p,t):
    k = round((t-START)*FS)
    left = k-ms(1.5)
    return left + int(np.argmax(p[left:k+ms(1.5)+1]))


PRE,POST,SHIFT = ms(1),ms(9),ms(.8)


def scan(x,ref,noise,lo,hi,add=None,scale=1.):
    # Only this local copy may change for injections.
    origin = lo-PRE-SHIFT
    w = x[origin:hi+POST+SHIFT].copy()
    if add is not None:
        pos = (lo+hi)//2-origin
        w[pos-PRE:pos+POST] += add*scale
    db = 10*np.log10(np.maximum(1e-30,power(w)[lo-origin:hi-origin+1])/noise)
    L = PRE+POST
    sq = np.r_[0.,np.cumsum(w*w)]
    norms = np.sqrt(np.maximum(1e-30,sq[L:]-sq[:-L]))
    curves = []
    for r in ref:
        dots = fftconvolve(w,r[::-1],mode='valid')
        cc = np.abs(dots)/(norms*np.linalg.norm(r))
        assert cc.max() <= 1+1e-6
        curves.append(maximum_filter1d(cc,2*SHIFT+1)[SHIFT:-SHIFT])
    score = np.median(curves,axis=0) if len(ref)==3 else np.minimum(*curves)
    assert len(score)==len(db)==hi-lo+1
    ok = np.where(db>=11,score,-1.)
    i = int(np.argmax(ok))
    return float(ok[i]),lo+i,float(db[i]),float(db.max())


def show(name,vals,origin):
    v,i,db,peak = vals
    found = 'no center above floor' if v<0 else ('score %.5f dt_ms %.3f dB %.2f' %
                                                  (v,1000*(i-origin)/FS,db))
    print(name,found,'strongest dB %.2f' % peak)


def injection(x,r,noise,centers):
    counts = []
    for db in (None,-6,-12):
        found = 0
        for h in range(3):
            ref = [w for i,w in enumerate(r) if i != h]
            for u in centers:
                add = None if db is None else r[h]
                v,k,_,_ = scan(x,ref,noise,u-ms(15),u+ms(15),add,10**((db or 0)/20))
                found += int(v>=.60 and abs(k-u)/FS<=.003)
        print('placed dB',db,'recovered',found,'of 90')
        counts.append(found)
    return counts[1]


def run(a,low,high,primary):
    x = band(a,low,high)
    p = power(x)
    noise = np.median(p)
    print('band',low,high)
    positives = []
    for i,(t,g,h,final) in enumerate(GROUPS):
        times = [t,t+g/1000,t+(g+h)/1000]
        loc = [center(p,u) for u in times]
        levels = 10*np.log10(p[loc]/noise)
        print('group',i+1,'anchor levels',' '.join('%.2f' % e for e in levels))
        if primary:
            assert min(levels)>=11
        r = [x[k-PRE:k+POST] for k in loc]
        target = scan(x,r,noise,loc[-1]+ms(78),loc[-1]+ms(108))
        show('ending',target,loc[-1])
        show('before',scan(x,r,noise,loc[0]-ms(112),loc[0]-ms(82)),loc[0])
        centers = [loc[-1]+ms(450+50*j) for j in range(30)]
        if final is not None:
            err = abs(target[1]/FS+START-(times[-1]+final/1000))
            positives.append(target[0]>=.60 and err<=.003)
        controls = np.array([scan(x,r,noise,u-ms(15),u+ms(15))[0] for u in centers])
        hits = int((controls>=.60).sum())
        print('controls matched',hits,'highest %.5f' % controls.max(),
              'scores >= target',np.count_nonzero(controls>=target[0]) if target[0]>=0 else 'n/a')
        if primary and final is None:
            recovered = injection(x,r,noise,centers)
            decision = 'inconclusive'
            if all(positives) and hits<=1:
                if target[0]>=.60:
                    decision = 'supported'
                elif recovered>=72:
                    decision = 'failed at -6 dB'
            print('primary',decision)
    print('positive controls',positives)


if __name__ == '__main__':
    wave = read(Path(sys.argv[1]))
    run(wave,3000,16000,True)
    run(wave,5000,20000,False)
