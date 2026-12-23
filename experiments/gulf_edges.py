"""GI-03. python -I gulf_edges.py PATH_TO_GULF_TABLES CACHE"""
from collections import Counter
from itertools import accumulate
from pathlib import Path
import sys

import numpy as np
from scipy.signal.windows import tukey
sys.path.insert(0,str(Path(__file__).resolve().parent))
from gulf_pulse import TARGETS,load
from gulf_interleaving import rows,ticks

N = 4096


def features(x,rate,t,lo,hi):
    shift = np.r_[0,np.arange(-30,0),np.arange(1,31)]
    offs = np.arange(-round(.001*rate),round(.011*rate))
    assert np.diff(np.sort(t)).min()>=len(offs)
    ids = t[None,:,None]+shift[:,None,None]*rate+offs
    assert 0<=ids.min() and ids.max()<len(x)
    windows = x[ids].astype(float)
    windows = (windows-windows.mean(axis=-1,keepdims=True))*tukey(len(offs),.2)
    z = np.fft.rfft(windows,N,axis=-1)
    freq = np.fft.rfftfreq(N,1/rate)
    band = [np.flatnonzero((freq>=k*1000)&(freq<(k+1)*1000)) for k in range(lo,hi)]
    def summarize(power):
        assert np.all(power>0)
        level = 10*np.log10(power.sum(-1))
        log = 10*np.log10(power)
        norm = log-log.mean(axis=-1,keepdims=True)
        unit = norm/np.linalg.norm(norm,axis=-1,keepdims=True)
        return level,unit
    level,unit = summarize(np.stack([(abs(z[...,b])**2).mean(-1) for b in band],axis=-1))
    if lo==26:
        power = []
        for b in band:
            w = np.exp((-2j*np.pi/N)*np.outer(np.arange(len(offs)),b))
            power.append(np.mean(abs(windows[0]@w)**2,axis=-1))
        val,vec = summarize(np.stack(power,axis=-1))
        assert np.max(abs(val-level[0]))<1e-7 and np.max(abs(vec-unit[0]))<1e-7
        print('direct Fourier sums checked')
    return level,unit


def evaluate(x,rate,t,labels,lo,hi):
    print('kHz',lo,hi)
    edges = [np.flatnonzero((labels==0)&(t<min(t[labels==1]))),
             np.flatnonzero((labels==1)&(t>max(t[labels==0])))]
    inner = np.setdiff1d(np.arange(len(t)),np.concatenate(edges))
    assert [len(a) for a in edges]==[3,2] and np.bincount(labels[inner]).tolist()==[3,3]
    level,vec = features(x,rate,t,lo,hi)
    excess = level[0]-np.median(level[1:],axis=0)
    signal = excess>=6
    cnt = [int(signal[group].sum()) for group in edges]
    seen = np.bincount(labels[inner[signal[inner]]],minlength=2)
    supported = min(cnt)>=2 and sum(seen)>=5 and min(seen)>=2
    print('outer A B and inner A B above 6 dB',*cnt,*seen,'support',supported)
    print('dB above median displaced, in A then B order',*np.round(excess,3))
    sim = [np.einsum('sik,sk->si',vec[:,inner,:],vec[:,e,:].mean(1)) for e in edges]
    margin = (sim[0]-sim[1])*(1-2*labels[inner])
    hits = (margin>0).sum(1)
    def nearer(v):
        d = [np.min(abs(v[inner,None]-v[e][None,:]),axis=1) for e in edges]
        return ((d[1]-d[0])*(1-2*labels[inner])>0).sum()
    time,energy = nearer(t),nearer(level[0])
    count = int(sum(hits[1:]>=hits[0]))
    print('correct-group cosine advantage by interior click',*np.round(margin[0],5))
    print('shape / time / level / controls >= observed',hits[0],time,energy,count)
    print('control counts',sorted(Counter(map(int,hits[1:])).items()))
    passed = hits[0]>=5 and hits[0]>max(time,energy) and count<=3
    print('result','unsupported' if not supported else 'pass' if passed else 'fail')


def main(root,cache):
    g,x = load(root,cache)
    times,labels = [],[]
    for i,r in enumerate(rows(root,'gulf-codas.csv'),2):
        if i in TARGETS:
            clicks = list(accumulate([ticks(m,10) for m in r['gaps_ms'].split()],
                                     initial=ticks(r['start'],10000)))
            times.extend(round(c*g.RATE/10000) for c in clicks)
            labels.extend([TARGETS.index(i)]*len(clicks))
    t,labels = np.array(times),np.array(labels)
    assert np.bincount(labels).tolist()==[6,5]
    for lo,hi in [(26,42),(3,15)]:
        evaluate(x,g.RATE,t,labels,lo,hi)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
