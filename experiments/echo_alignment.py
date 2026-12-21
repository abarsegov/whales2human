"""Check the specific Addendum E alignment and a simple constant-delay replica."""
from fractions import Fraction as F
from itertools import pairwise
from math import prod
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0,str(Path(__file__).resolve().parent))
from remote_picks import load,marked


def triples(times):
    gaps = [b-a for a,b in pairwise(times)]
    return list(zip(gaps,gaps[1:],gaps[2:]))


def join(x,y):
    return [(i,j) for i,a in enumerate(triples(x)) for j,b in enumerate(triples(y))
            if max(abs(p-q) for p,q in zip(a,b))<=F(2,1000)]


def coverage(duration,spans,windows):
    # Atomic intervals integrate the union, never counting a repeated source twice.
    points = sorted({F(),duration}|{t for pair in spans+windows for t in pair if 0<t<duration})
    all_hits,free,free_hits = F(),F(),F()
    for a,b in pairwise(points):
        mid = (a+b)/2
        hit = any(start<mid<end for start,end in windows)
        clear = not any(start<mid<end for start,end in spans)
        all_hits += (b-a)*hit
        free += (b-a)*clear
        free_hits += (b-a)*clear*hit
    assert 0<=free_hits<=all_hits<=duration and free>0
    return all_hits/duration,free_hits/free


def opportunities(recs,extra,data):
    seen = []
    rates = []
    for name,groups in extra.items():
        info = sf.info(str(data/"Remote"/(name+".WAV")))
        length = F(info.frames,info.samplerate)
        for c in groups:
            x = c["times"]
            span = x[-1]-x[0]
            windows,mask = [],[]
            for r in recs[name]:
                y = r["times"]
                mask.append((y[0]-F(1,20)-span,y[-1]+F(1,20)))
                matches = join(x,y)
                if not matches:
                    continue
                windows.append((y[0]+F(1,100),y[0]+3))
                if F(1,100)<=x[0]-y[0]<=3:
                    for i,j in matches:
                        seen.append((name,c,r,i,j))
            assert all(not a<=x[0]<=b for a,b in mask)
            rate = coverage(length-span,mask,windows)
            rates.append(rate)
            print("opportunity",name,round(float(x[0]),3),len(windows),*map(float,rate))
    assert len(rates)==25
    for key,values in zip(("whole","free"),zip(*rates)):
        print("placement",key,sum(v>0 for v in values),float(sum(values)),float(1-prod(1-v for v in values)))
    assert {(n,round(float(c["times"][0]),3),r["row"]) for n,c,r,i,j in seen}=={("CETI23-222",182.108,84)}
    return seen


def peak(y,t,rate):
    i = round(float(t)*rate)
    a,b = i-round(.002*rate),i+round(.004*rate)
    assert a>=0 and b<len(y)
    return a+int(np.argmax(abs(y[a:b+1])))


def profile(y,a,b,rate):
    pre,post = round(.00025*rate),round(.00525*rate)
    w = pre+post
    assert 0<=a-pre and a+post<=len(y) and 0<=b[0]-pre and b[-1]+post<=len(y)
    u = y[a-pre:a+post].copy()
    u -= u.mean()
    v = np.lib.stride_tricks.sliding_window_view(y[b[0]-pre:b[-1]+post],w)
    assert len(v)==len(b) and np.all(np.diff(b)==1)
    v = v-v.mean(axis=1,keepdims=True)
    return v@u/(np.linalg.norm(u)*np.linalg.norm(v,axis=1))


def common(y,left,initial,rate):
    h = round(.008*rate)
    lags = np.arange(initial-h,initial+h+1)
    corr = np.array([profile(y,k,k+lags,rate) for k in left])
    scores = np.vstack([corr.min(axis=0),(-corr).min(axis=0)])
    sign,col = np.unravel_index(np.argmax(scores),scores.shape)
    return int(lags[col]),int(1-2*sign),float(scores[sign,col]),corr[:,col]


def planted():
    rate = 96000
    rng = np.random.default_rng(184)
    starts = np.arange(4)*4000+1200
    lag = 33000
    z = rng.normal(size=60000)
    for polarity,jitter in [(1,0),(-1,0),(1,96)]:
        y = z.copy()
        for k in starts:
            j = k+lag+(jitter if k==starts[-1] else 0)
            y[j-36:j+540] = polarity*.4*y[k-36:k+540]
        got,sign,score,_ = common(y,starts,lag-24,rate)
        print("plant",polarity,jitter,got,sign,score)
        if not jitter:
            assert got==lag and polarity==sign and score>.999999
        else:
            assert score<.5


def run(source,p465,data):
    planted()
    ph,oc,recs,names = load(source,p465,data)
    extra = marked(ph,oc,recs,names,data)
    for name,c,r,i,j in opportunities(recs,extra,data):
        y,rate = ph.rs.prep(data/"Remote"/(name+".WAV"))
        x = c["times"][i:i+4]
        z = r["times"][j:j+4]
        print("alignment",name,r["row"],"candidate",i+1,c["n"],"source",j+1,r["n"],
              "annotation_delay_ms",[round(float(a-b)*1000,5) for a,b in zip(x,z)])
        left = np.array([peak(y,t,rate) for t in z])
        right = np.array([peak(y,t,rate) for t in x])
        d = right-left
        width = np.ptp(d)*1000/rate
        print("peak_delays_ms",d*1000/rate,"spread",width)
        lag,sign,score,corr = common(y,left,round(float(x[0]-z[0])*rate),rate)
        print("shared",lag*1000/rate,sign,score,corr,"pass",width<=.2 and score>=.5)
        radius = round(.002*rate)
        for a,b in zip(left,right):
            loc = np.arange(b-radius,b+radius+1)
            curve = profile(y,a,loc,rate)
            k = np.argmax(abs(curve))
            print("separate",(loc[k]-a)*1000/rate,curve[k])


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
