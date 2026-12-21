"""Known-pulse and within-call controls, using the same inputs as sw061b_visibility.py."""
import runpy
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

import numpy as np

base = runpy.run_path(str(Path(__file__).with_name("sw061b_visibility.py")))
MS, CENTER = base["MS"],base["CENTER"]
N = 2**11
W = 10*MS


def direct(signal,template):
    """Slow independent check using each complete 10 ms window."""
    d = np.diff(signal.astype(float))
    v = np.diff(template.astype(float))
    a = np.lib.stride_tricks.sliding_window_view(d,W)
    den = np.linalg.norm(a,axis=1)*np.linalg.norm(v)
    val = np.abs(np.einsum("ij,j->i",a,v))
    return np.max(np.divide(val,den,out=np.zeros_like(val),where=den>0))


def prepare(templates):
    v = np.diff(templates.astype(float),axis=-1)
    return np.conj(np.fft.rfft(v,n=N)),np.sqrt(np.sum(v*v,axis=-1))


def score(sites,spec,norm):
    # Shape of sites is (1 or donor count, 12*MS+1).
    # spec indexes both the template method and the donor.
    d = np.diff(sites.astype(float),axis=-1)
    cross = np.fft.irfft(np.fft.rfft(d,n=N)*spec,n=N)[...,:2*MS+1]
    cs = np.pad((d*d).cumsum(axis=-1),((0,0),(1,0)))
    den = np.sqrt(cs[:,W:]-cs[:,:-W])*norm[...,None]
    return np.max(np.divide(abs(cross),den,out=np.zeros_like(cross),where=den>0),axis=-1)


def observations(lead,code,s19,s01,directory):
    pulse,insert = base["detector"](code)
    rows,targets,unit = base["events"](lead,s19,s01)
    audio,rec = base["load_audio"](s19,directory)
    clicks = [t for w in rows for t in w.clicks]
    own = [t for w in rows if w.focal==1 for t in w.clicks]
    bank = {}
    for w in rows:
        if w.line not in audio or w.focal!=0 or w.flag or len(w.clicks)<2:
            continue
        if any(sum(abs(t-v)<=unit//40 for t in clicks)!=1 for v in w.clicks[:2]):
            continue
        second = CENTER+round((w.clicks[1]-w.start)*120000/unit)
        x = audio[w.line][:,0].astype(np.int32)
        if second+5*MS<len(x):
            bank[w] = [pulse(x,CENTER),pulse(x,second)]
    print("two-pulse bank",len(bank),flush=True)
    out,checked = [],0
    for j,w in enumerate(targets):
        i = w.line
        x = audio[i][:,0].astype(np.int32)
        available = [p for u,p in bank.items() if rec[u.line]!=rec[i] and abs(u.start-w.start)>11*unit//10]
        if not available:
            continue
        templates = np.rint(np.array(available).transpose(1,0,2)).astype(np.int32)
        donors = templates[0]
        spec,norm = prepare(templates)
        for ms in base["NEAR"]:
            close = any(abs(abs(t-w.start)-ms*unit//1000)<=unit//40 for t in own)
            sides = []
            for sign in (-1,1):
                t = CENTER+sign*ms*MS
                ref = insert(x,t,donors)[0]
                raw = x[None,t-6*MS:t+6*MS+1]
                mixed = np.tile(raw,(len(donors),1))
                mixed[:,MS:-MS] += donors
                np.clip(mixed,-32768,32767,out=mixed)
                parts = [ref]
                for sites in (raw,mixed):
                    scores = score(sites,spec,norm)
                    assert np.isfinite(scores).all() and scores.max()<=1+1e-9
                    if j%10==0:
                        for k in range(2):
                            idx = (j+ms)%len(donors)
                            v = direct(sites[idx%len(sites)],templates[k,idx])
                            assert abs(v-scores[k,idx])<1e-9
                            checked += 1
                    parts.extend(scores)
                # reference, oracle blank, second blank, oracle injected, second injected
                sides.append(np.stack(parts))
            out.append((rec[i],i,ms,close,np.stack(sides)))
    print("waveform score checks",checked)
    return out

def calibrate(rows):
    byrec = defaultdict(list)
    for rec,i,ms,close,a in rows:
        byrec[rec].append(a[:,1:3,:].transpose(1,0,2).reshape(2,-1))
    thresholds = {}
    for rec in sorted(byrec):
        negatives = np.concatenate([a for r,v in byrec.items() if r!=rec for a in v],axis=1)
        q = np.quantile(negatives,.95,axis=1,method="higher")
        for k in (0,1):
            b = sorted(negatives[k].tolist())
            assert b[(95*(len(b)-1)+99)//100] == q[k]
        thresholds[rec] = q
        print("held out",rec,"oracle second cutoffs",np.round(q,6))
    return thresholds


def report(rows,thresholds,name):
    per_event,groups,independent = defaultdict(list),{},defaultdict(list)
    n = 0
    for rec,i,ms,close,a in rows:
        th = thresholds[rec]
        flags = np.concatenate([a[:,:1,:],a[:,1:,:]>np.tile(th,2)[None,:,None]],axis=1)
        groups[i] = rec
        per_event[i].append(flags.mean(axis=2))
        n += a.shape[2]
        independent[i].append([[sum(v)/len(v) if j==0 else
                                sum(float(z)>th[(j-1)%2] for z in v)/len(v)
                                for j,v in enumerate(side)] for side in a])
    if not per_event:
        print(name,"empty")
        return
    events = sorted(per_event)
    recs = sorted(set(groups.values()))
    print(name,"events",len(events),"RECs",len(recs),"lags",len(rows),"trials per side",n)
    values = np.array([np.mean(per_event[i],axis=0) for i in events])
    avg = values.mean(axis=0)
    for s in range(2):
        for k in range(5):
            check = mean(mean(x[s][k] for x in parts) for parts in independent.values())
            assert abs(check-avg[s,k]) < 1e-12
    ref = values[:,0,0]-values[:,1,0]
    print("reference before after gap",np.round([*avg[:,0],ref.mean()],7))
    for j,det in enumerate(["oracle","second"]):
        net = values[:,:,j+3]-values[:,:,j+1]
        gap = net[:,0]-net[:,1]
        print(det,"blank",np.round(avg[:,j+1],7),"inserted",np.round(avg[:,j+3],7),
              "net",np.round(net.mean(axis=0),7),"gap",round(gap.mean(),7))
        if len(recs)>1:
            margins = []
            for rec in recs:
                subset = np.array([groups[i]!=rec for i in events])
                margins.append(.5*ref[subset].mean()-abs(gap[subset].mean()))
            print("omission margins",np.round(margins,6))
        if name=="all":
            for r in recs:
                g = [groups[i]==r for i in events]
                print(r,det,"gap",round(gap[g].mean(),5))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    rows = observations(*map(Path,sys.argv[1:]))
    cutoffs = calibrate(rows)
    report(rows,cutoffs,"all")
    report([r for r in rows if r[3]],cutoffs,"collision")
    report([r for r in rows if not r[3]],cutoffs,"clear")
