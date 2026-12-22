"""RD-01. Run with Python -I opening_audio.py ROOT. See opening-audio-plan.md."""
import csv
import hashlib
import json
import sys
import wave
from collections import Counter, defaultdict
from decimal import Decimal as D
from functools import lru_cache
from itertools import accumulate
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

root = Path(sys.argv[1])
assert __debug__
if not __debug__:
    raise RuntimeError("Run with assertions")
CUES = {166:166, 552:558, 883:893, 1194:1207, 1206:1219}
LIMIT = D('.001')
PAD = D('.5')
MARGIN = D('.002')
ZERO = D(0)


def rows(path, sha):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == sha
    with path.open(encoding='utf-8-sig', newline='') as f:
        return dict(enumerate(csv.DictReader(f), 2))


def key(x):
    return x.get('Tag') or x['REC'][:6], D(x['TsTo'])


def gaps(x):
    return [D(x['ICI'+str(k)]) for k in range(1, int(x['nClicks']))]


def vector(g):
    return list(accumulate(g, initial=ZERO))


a = rows(root/'alternate/assayag.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
b = rows(root/'S01/sperm-whale-dialogues.csv','1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
ca, cb = [Counter(map(key, x.values())) for x in (a,b)]
clocks, disputed = {}, {}
for i,j in CUES.items():
    k = key(a[i])
    assert k == key(b[j]) and ca[k] == cb[k] == 1 and a[i]['Whale'] == b[j]['Whale']
    g,h = gaps(a[i]),gaps(b[j])
    assert min(g+h)>0
    pos = [p for p,s in enumerate(g,1) if s<=LIMIT]
    assert pos
    disputed[i] = pos
    marks = vector(g)
    clocks[i] = ([t for p,t in enumerate(marks) if p not in pos], vector(h))
    resid = [D(x['Duration']) - sum(y) for x,y in [(a[i],g),(b[j],h)]]
    print('cue',i,j,'short positions',pos,'deletion exact',[s for s in g if s>LIMIT]==h,
          'duration minus sum us',*[float(r*10**6) for r in resid])
    for p in pos:
        assert 0 < g[p-1] <= LIMIT and g[p-1] == marks[p]-marks[p-1]
        print('gap',p,'us',float(10**6*g[p-1]),'reference samples',float(120000*g[p-1]),
              'larger than abs residuals',*[g[p-1]>abs(r) for r in resid])

meta = json.loads((root/'hf7.json').read_bytes())
assert meta['sha']=='a2e5d6dd02fc60343e1288c33314e14e8b7aa5be'
hashes = {r['rfilename']:r['lfs']['sha256'] for r in meta['siblings'] if r['rfilename'].endswith('.wav')}
assert len(hashes)==1501
info = {}
def wav(c):
    return str(root/'S07'/f'{c}.wav')


for c in range(1,1502):
    assert hashlib.sha256(Path(wav(c)).read_bytes()).hexdigest()==hashes[f'{c}.wav']
    with wave.open(wav(c)) as f:
        assert f.getsampwidth()==2 and f.getcomptype()=='NONE'
        info[c] = f.getframerate(), f.getnchannels(), f.getnframes()
print('hash verified',len(info),'Hz/channels',sorted(Counter(v[:2] for v in info.values()).items()))


def fits(c,x):
    hz,_,n = info[c]
    return abs((D(x['Duration'])+1)*hz-n)<=2


first = {}
for i in range(2,220):
    first.setdefault(a[i]['REC'],i)
order = sorted(range(2,220),key=lambda i:(first[a[i]['REC']],int(a[i]['Whale']),i))
cuts = [c for c in range(1204,1423) if c!=1390]
block = dict(zip(order,cuts,strict=True))
match = [sum(fits(c,a[order[(p+shift)%218]]) for p,c in enumerate(cuts)) for shift in (0,-1,1)]
print('length matches ordered / previous / next',*match)
assert match[0]==len(block)==218


@lru_cache(3)
def energy(c):
    hz,nch,n = info[c]
    with wave.open(wav(c)) as f:
        data = np.frombuffer(f.readframes(n),dtype='<i2').reshape(n,nch).astype(float)
    sos = butter(4,[2000,min(30000,.45*hz)],fs=hz,btype='bandpass',output='sos')
    p = sosfiltfilt(sos,data,axis=0)**2
    return p, np.median(p,axis=0)


def indices(c,base,marks):
    return np.array([round((base+t)*info[c][0]) for t in marks],dtype=int)


def measure(c,base,marks):
    p,med = energy(c)
    hz,nch,n = info[c]
    w = round(MARGIN*hz)
    idx = indices(c,base,marks)
    assert min(idx)>=w and max(idx)+w<n
    window = p[idx[:,None]+np.arange(-w,w+1)]
    off = np.argmax(window,axis=1)-w
    span = np.ptp(off,axis=0)
    weakest = np.min(window.max(axis=1),axis=0)
    accept = (med>0) & (weakest>=100*med) & (span<=hz*.001)
    ratio = np.divide(weakest,med,out=np.zeros_like(med),where=med>0)
    return accept,idx,idx[:,None]+off,span,ratio


def coverage(c,base,marks):
    hz,nch,n = info[c]
    w = round(MARGIN*hz)
    idx = indices(c,base,marks)
    return min(idx)>=w and max(idx)+w<n


def test(i,c,base,why):
    hz,nch,n = info[c]
    print('placement',i,c,why,'Hz/channels',hz,nch)
    full = vector(gaps(a[i]))
    if why=='direct':
        _,idx,peak,_,_ = measure(c,base,full)
        for k in disputed[i]:
            start = k-1
            while start in disputed[i]:
                start -= 1
            print('pair',k,'samples',float((full[k]-full[k-1])*hz),
                  'indices',idx[k-1]-idx[start],idx[k]-idx[start],
                  'peak distance',abs(peak[k]-peak[k-1]).tolist())
    result = []
    for label,marks in zip(['S19A','S01'],clocks[i]):
        if not coverage(c,base,marks):
            print(label,'incomplete train')
            result.append(False)
            continue
        g = [u-t for t,u in zip(marks,marks[1:])]
        passes = []
        for trial in (marks,vector(g[::-1]),vector(g[-1:]+g[:-1])):
            ok,_,_,span,ratio = measure(c,base,trial)
            if not passes:
                print(label,'marks',len(marks),'offset range samples',span.tolist(),
                      'min peak/median',np.round(ratio,2).tolist())
            passes.append(ok.tolist())
        eligible = nch==2 and len(marks)>=4 and min(g)>=D('.015')
        print('eligible',eligible,'forward reversed rotated',passes)
        result.append(eligible and all(passes[0]) and not any(passes[1]+passes[2]))
    return all(result)


accepted = []
for i,j in CUES.items():
    hit = [c for c in info if fits(c,a[i]) or fits(c,b[j])]
    print('central length candidates',i,hit)
    if i in block:
        assert block[i] in hit
    for c in hit:
        direct = block.get(i)==c
        ok = test(i,c,PAD,'direct' if direct else 'length only')
        if ok and direct:
            accepted.append(i)
        if not direct and ok:
            print('off target candidate only',i,c)
    full = vector(gaps(a[i]))
    for anchor,c in sorted(block.items()):
        if anchor==i or key(a[anchor])[0]!=key(a[i])[0]:
            continue
        base = PAD+key(a[i])[1]-key(a[anchor])[1]
        pairs = [k for k in disputed[i] if coverage(c,base,full[k-1:k+1])]
        if pairs:
            print('incidental pair',i,c,pairs)
            if all(coverage(c,base,m) for m in clocks[i]):
                print('incidental timing agreement',test(i,c,base,'incidental'))
print('secure direct placements',accepted)
if accepted:
    print('full sample or more among secure placements',
          [(i,k) for i in accepted for k in disputed[i] if gaps(a[i])[k-1]*info[block[i]][0]>=1])
