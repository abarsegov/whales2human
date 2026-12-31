"""FL121. Local peaks and exact wait sensitivity of the selected B25 pair."""
from dataclasses import replace
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import cdf
import later
import parts
from support import load_inputs

CLIP = 'sw140b_Coda_25'
HZ = 60000
MOVES = (-3000,-1500,1500,3000)


def pcm(root):
    import soundfile as sf
    p = root/'S04'/(CLIP+'.flac')
    assert sha256(p.read_bytes()).hexdigest()=='554f19d76e826bab028887259e0635f820003c9a0448b669b9bdefdfbe552087'
    assert sha256(p.with_suffix('.xls').read_bytes()).hexdigest()=='2a489f2ffd3d7c7cb9cd58c4973347c8ffc4e1fcac8d5d63cb8699febf0cd7cb'
    with sf.SoundFile(str(p)) as f:
        assert (f.samplerate,f.channels,f.subtype,f.format)==(HZ,1,'PCM_16','FLAC')
        audio = f.read(dtype='int16').astype(np.int64)
        assert len(audio)==f.frames
    print('verified S04 waveform frames',len(audio))
    return audio


def peak(x,n):
    assert 132<=n<len(x)-132
    v = np.diff(x[n-132:n+133])**2
    sums = np.r_[0,np.cumsum(v)]
    energies = sums[24:]-sums[:-24]
    j = int(np.argmax(energies))
    direct = [sum(int(u) for u in v[i:i+24]) for i in range(241)]
    assert direct==list(energies) and j==direct.index(max(direct))
    return n+j-120,direct[j]


def audio(s,clip,bad,issued,c,x):
    who = {r.line:r for r in clip}
    b,a = who[c.b],who[c.a]
    y = D(c.t)
    targets = sorted((t,r.line,i) for r in clip if r.role==1
                     for i,t in enumerate(r.times) if y<t<y+s.HORIZON)
    assert (float(targets[0][0]-y) if targets else .6)==c.y
    marks = [('B',b.line,j) for j in range(c.k)]+[('A',a.line,j) for j in range(c.h)]
    if targets:
        first = targets[0][0]
        marks += [('next',r,j) for t,r,j in targets if t==first]
    hits,shifts,rails,offsets,near = [],[],[],[],[]
    changed = {r.line:list(r.times) for r in (a,b)}
    for label,i,j in marks:
        t = who[i].times[j]
        n = round(t*HZ)
        center,energy = peak(x,n)
        shifts.append([int(energy>peak(x,n+delta)[1]) for delta in MOVES])
        rails.append(any(int(z) in (-32768,32767) for z in x[center-12:center+13]))
        hits.append(center)
        offsets.append(abs(center-n))
        near.append(any(abs(t-v)<=D('.002') for r in clip if r.line!=i for v in r.times))
        if label!='next':
            changed[i][j] = D(center)/HZ
        if rails[-1] or not all(shifts[-1]) or near[-1]:
            print('local warning',label,'rank',j+1,'rail',rails[-1],'other row',near[-1],
                  'stronger than displaced',*shifts[-1])
    print('prefix ranks B A, next marks',c.k,c.h,len(marks)-c.h-c.k)
    print('marks, all shifts beaten, rail hits, reused peak, near another row, max unsigned frames',
          len(hits),sum(map(all,shifts)),sum(rails),len(hits)-len(set(hits)),sum(near),max(offsets))
    print('controls beaten separately',*map(sum,zip(*shifts)))
    print('local pass',len(set(hits))==len(hits) and not any(rails) and all(map(all,shifts)))
    for label,bt,at in [('sheet',b.times,a.times),('maxima',changed[b.line],changed[a.line])]:
        t,u,v = at[c.h-3:c.h]
        delta = (v-u)-(u-t)
        lead = bt[c.k-1]-v
        print(label,'gap change and lead ms',round(float(delta*1000),5),round(float(lead*1000),5))
        if label=='sheet':
            print('robust under +/-2 ms sign, lead, latest A after prior B',
                  abs(delta)>D('.008'),lead>=D('.029'),v-bt[c.k-2]>D('.004'))
    adjusted = [replace(r,times=changed[r.line]) if r.line in changed else r for r in clip]
    if any(any(v<=u for u,v in zip(r.times,r.times[1:])) for r in adjusted):
        print('peak revision invalid order')
        return
    current = s.opportunities([adjusted],set(),bad)
    def keys(seq):
        return {(u.b,u.a,u.k,u.h) for u in seq if u.y is not None}
    def states(seq):
        return {(u.b,u.a,u.k,u.h,u.state) for u in seq}
    def bins(seq):
        return {(u.b,u.features[5:7]) for u in seq if u.features is not None}
    print('changed scored keys, issued states, bins',
          len(keys(issued)^keys(current)),len(states(issued)^states(current)),len(bins(issued)^bins(current)))
    print('selected peak-clock states',[(r.state,r.a==c.a,r.k,r.h) for r in current if r.b==c.b])


def possible(e,left,right,wait,other):
    def total(t):
        return other+parts.crps(e,left,t)-parts.crps(e,right,t)
    g = [total(t) for t in e]
    result = []
    for x,y,u,v in zip(e,e[1:],g,g[1:]):
        assert abs(total((x+y)/2)-(u+v)/2)<1e-9
        assert abs(v-u-2*(left[np.searchsorted(e,x)]-right[np.searchsorted(e,x)])*(y-x))<1e-9
        if max(u,v)<0:
            continue
        if min(u,v)<0:
            z = x-u*(y-x)/(v-u)
            assert abs(total(z))<1e-9
            if u<0:
                x = z
            else:
                y = z
        if result and result[-1][1]==x:
            result[-1] = (result[-1][0],y)
        else:
            result.append((x,y))
    print('day mean at observed, min, max ms',*('%.8f'%(1000*z/11) for z in (total(wait),min(g),max(g))))
    for h in (1.,.002,.004):
        seq = [(max(x,wait-h),min(y,wait+h)) for x,y in result if x<=wait+h and y>=wait-h]
        print('nonnegative ms',('all' if h==1 else '+/-'+str(round(1000*h))),
              [(round(float(x)*1000,5),round(float(y)*1000,5)) for x,y in seq])
    return total(wait)


def main(args):
    if len(args)>5:
        sys.path[:0] = args[5:]
    s,_,_ = load_inputs(args[:3])
    train = cdf.panel(args[:3])
    root = Path(args[3])
    rows = later.sheets(root,Path(args[4]))
    clips,bad = later.convert(s,rows)
    prim = later.build(s,clips,bad,True)
    test = [r for _,_,r in prim if r.day=='140']
    issued = []
    lookup = []
    for name in sorted(clips):
        cases = s.opportunities([clips[name]],set(),bad)
        if name==CLIP:
            issued = cases
        lookup.extend(c for c in cases if c.y is not None and c.date=='140')
    assert len(test)==len(lookup)==11 and all(t.x==c.features for t,c in zip(test,lookup))
    i, = [j for j,c in enumerate(lookup)
          if c.rec==CLIP and (rows[c.b].line,rows[c.a].line)==(13,14)]
    c = lookup[i]
    print('original state',c.state,'capped wait ms',round(1000*c.y,5))
    audio(s,clips[CLIP],bad,issued,c,pcm(root))
    e,d = parts.predict(train,test,'D')
    e2,m = parts.predict(train,test,'S')
    e3,z = parts.predict(train,[replace(t,x=(*t.x[:-1],0.)) for t in test],'S')
    assert np.array_equal(e,e2) and np.array_equal(e,e3)
    print('observed predicted probabilities D Z S',*('%.8f'%f[i][-1] for f in (d,z,m)))
    for label,left,expect in [('D-S',d,-15.59683114),('Z-S',z,-16.99863058)]:
        other = sum(parts.crps(e,left[j],t.across)-parts.crps(e,m[j],t.across)
                    for j,t in enumerate(test) if i!=j)
        print(label,'other ten mean ms','%.8f'%(100*other))
        value = possible(e,left[i],m[i],test[i].across,other)
        assert abs(1000*value/11-expect)<1e-6
    print('original forecasts, direct peaks and all affine segments verified')


if __name__=='__main__':
    main(sys.argv[1:])
