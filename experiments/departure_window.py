"""DW-01. Reconstruct rests and condition on both observed edge categories."""
from collections import defaultdict
import csv
import hashlib
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0,str(Path(__file__).resolve().parent))
from edge_check import validate

# From T-1606, experiments/deaf-minute/inputs.sha256, ab8003dd7.
PINS = """22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c  S06/sw14_106aprh10.mat
88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae  S06/sw14_106bprh10.mat
f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6  S06/sw14_114bprh10.mat
1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48  S06/sw14_119aprh10.mat
782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e  S06/sw14_119bprh10.mat
3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861  S06/sw15_061bprh10.mat
be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2  S06/sw15_061cprh10.mat
d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c  S06/sw15_078aprh10.mat
d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef  S06/sw15_078bprh10.mat
88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704  S06/sw15_078cprh10.mat
4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc  S06/sw15_085aprh10.mat
3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371  S06/sw15_090aprh10.mat
277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8  S06/sw15_090bprh10.mat
f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e  S06/sw15_091aprh10.mat
b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853  S06/sw15_091bprh10.mat
10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5  S06/sw15_097aprh10.mat
7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792  S06/sw15_100aprh10.mat
4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b  S06/sw15_100bprh10.mat
5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d  S06/sw16_103aprh10.mat
e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274  S06/sw16_115bprh10.mat
06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261  S06/sw16_133aprh10.mat
c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6  S06/sw16_134aprh13.mat
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  retag.csv"""
STATES = ('free','pre','post','both')


def check(path,sha):
    with path.open('rb') as src:
        if hashlib.file_digest(src,'sha256').hexdigest()!=sha:
            raise ValueError('wrong input '+path.name)


def data(table,folders):
    names = {s.split()[1]:s.split()[0] for s in PINS.splitlines()}
    check(table,names.pop('retag.csv'))
    calls = defaultdict(list)
    with table.open(encoding='utf-8-sig',newline='') as h:
        for r in csv.DictReader(h):
            if float(r['Focal'] or -1)==0:
                calls[r['Tag']].append(float(r['TsTo']))
    for name,sha in names.items():
        base = Path(name).name
        path = next((d/base for d in folders if (d/base).is_file()),None)
        if path is None:
            raise FileNotFoundError(name)
        check(path,sha)
        m = loadmat(path,variable_names=['p','fs'])
        p = m['p'].ravel().astype(float)
        hz = float(m['fs'].ravel()[0])
        tag = 'sw'+base[5:9]
        n = int((p.size-1)/hz)
        if tag=='sw078c':
            n = min(n,16346)
        depth = np.nan_to_num(p[np.rint(np.arange(n)*hz).astype(int)])
        yield tag,depth,np.sort(calls[tag])


def rests(D,top):
    for tag,z,c in D:
        submerged = np.flatnonzero(z>=10)
        stretches = np.split(submerged,np.flatnonzero(np.diff(submerged)>1)+1)
        deep = [g for g in stretches if g.size and z[g].max()>=200]
        for g,h in zip(deep,deep[1:]):
            i,j = int(g[-1])+1,int(h[0])
            if top==2:
                s = np.flatnonzero(z[i:j]<2)
                if not s.size:
                    continue
                i,j = i+int(s[0]),i+int(s[-1])+1
            if j-i<=60:
                continue
            t = c[(c>=i)&(c<j)]-i
            if len(t):
                yield tag,i,z[i:j],t


def probabilities(times,weights):
    n = len(weights)
    clock = np.r_[0,np.cumsum(weights)]
    total = clock[-1]
    v = np.interp(times,np.arange(n+1),clock)
    room = total-(v[-1]-v[0])
    # y is the time from the last start to departure, on the transformed clock.
    left = clock[min(n,300)]
    lower = total-clock[max(0,n-300)]
    upper = total-clock[max(0,n-600)]
    gaps = np.diff(np.r_[v,v[0]+total])
    circ = np.maximum(0,np.minimum(gaps,upper)-lower).sum()/total
    limits = {}
    for mode in STATES:
        a,b = 0.,room
        if mode in ('pre','both'):
            if times[0]>300:
                b = min(b,room-left)
            else:
                a = max(a,room-left)
        if mode in ('post','both'):
            if n-times[-1]>300:
                a = max(a,lower)
            else:
                b = min(b,lower)
        assert b>a and a-1e-7 <= total-v[-1] <= b+1e-7
        lo,hi = np.clip((np.array([lower,upper])-a)/(b-a),0,1)
        limits[mode] = float(lo),float(hi)
    probs = {k:b-a for k,(a,b) in limits.items()}
    err = validate(n,times,weights,probs)
    return limits,circ,err


def panel(D,top,bydepth):
    rows = []
    for tag,start,z,t in rests(D,top):
        w = np.ones(len(z))
        if bydepth:
            w = np.select([z<.5,z<1,z<2],[.10,.50,.85],default=.96)
        intervals,circ,err = probabilities(t,w)
        rows.append(dict(tag=tag,date=tag[:-1],start=start,first=t[0],last=len(z)-t[-1],
                         intervals=intervals,circ=circ,err=err))
    return rows


def hit(r):
    return int(300<r['last']<=600)


def prob(r,mode):
    a,b = r['intervals'][mode]
    return b-a


def law(rows,mode,shared):
    # Uniform placement quantile. Sweep every boundary before convolution.
    groups = defaultdict(list)
    for i,r in enumerate(rows):
        groups[r['date'] if shared else i].append(r['intervals'][mode])
    dist = np.array([1.])
    for intervals in groups.values():
        bounds = sorted({0.,1.}.union(*intervals))
        d = np.zeros(len(intervals)+1)
        for a,b in zip(bounds,bounds[1:]):
            mid = (a+b)/2
            d[sum(lo<mid<hi for lo,hi in intervals)] += b-a
        dist = np.convolve(dist,d)
    assert abs(dist.sum()-1)<1e-10
    assert abs(dist@np.arange(len(dist))-sum(prob(r,mode) for r in rows))<1e-9
    return dist


def summarize(rows,mode):
    observed = sum(map(hit,rows))
    tails = [law(rows,mode,s)[observed:].sum() for s in [False,True]]
    avg = sum(prob(r,mode) for r in rows)
    print('%-5s n %2d hit %2d mean %7.4f excess %+.4f tails %.7f %.7f'%
          (mode,len(rows),observed,avg,observed-avg,*tails))
    return observed-avg,max(tails)


def flip(rows):
    diff = defaultdict(int)
    for r in rows:
        diff[r['date']] += hit(r)-int(300<r['first']<=600)
    observed = sum(diff.values())
    vals = list(diff.values())
    trials = [sum(a*b for a,b in zip(vals,v)) for v in product((-1,1),repeat=len(vals))]
    print('edge difference',observed,'date flip >= observed',sum(v>=observed for v in trials),
          'of',len(trials),'by date',dict(sorted(diff.items())))


def main(table,folders):
    if not __debug__:
        raise RuntimeError('requires assertions')
    D = list(data(table,folders))
    assert len(D)==22
    print('hashes matched, S06',len(D),'S19A 1')
    rows = panel(D,2,True)
    dates = sorted(set(r['date'] for r in rows))
    circ = sum(r['circ'] for r in rows)
    sizes = (len(rows),len(set(r['tag'] for r in rows)),len(dates),
             sum(r['last']<=60 for r in rows),sum(60<r['last']<=300 for r in rows),
             sum(map(hit,rows)),sum(300<r['first']<=600 for r in rows))
    print('rests tags dates last60 last60-300 last300-600 first300-600',*sizes)
    print('circular listing-clock mean %.5f'%circ)
    assert sizes==(19,11,9,0,3,12,8) and abs(circ-5.43)<.2
    flip(rows)
    ok = True
    for top in [2,10]:
        for depth in [True,False]:
            here = panel(D,top,depth)
            print('rest boundary',top,'clock','listing' if depth else 'seconds',
                  'inverse check max <1e-7',max(r['err'] for r in here)<1e-7)
            for mode in STATES:
                excess,tail = summarize(here,mode)
            fixed = sum(prob(r,'both')>1-1e-9 for r in here)
            never = sum(prob(r,'both')<1e-9 for r in here)
            active = {r['date'] for r in here if hit(r) and prob(r,'both')<1-1e-9}
            print('certain hits',fixed,'misses',never,'variable',len(here)-fixed-never,
                  'unforced hit dates',len(active))
            if top==2:
                ok &= excess>0 and tail<=.05 and len(active)>1
    print('primary, each date excluded with both edge conditions')
    for d in dates:
        print(d,end=' ')
        delta,_ = summarize([r for r in rows if r['date']!=d],'both')
        ok &= delta>0
    print('DW-01 all criteria',bool(ok))


if __name__=='__main__':
    main(Path(sys.argv[1]),list(map(Path,sys.argv[2:])))
