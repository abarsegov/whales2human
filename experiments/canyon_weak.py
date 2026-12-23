"""CY-03. python -IB canyon_weak.py PRIVATE_CACHE"""
from bisect import bisect_left,bisect_right
from hashlib import sha256
from math import ceil
from pathlib import Path
import sys
import numpy as np
from scipy.signal import find_peaks

sys.path.insert(0,str(Path(__file__).resolve().parent))
from canyon_rhythm import RATE,FIRST,SECOND,BETWEEN,read,band,levels,solve,ms,choices


def paths(ids,power,gaps,mid):
    def more(p,score):
        if len(p)==4:
            if mid is None or sum(sorted(power[i] for i in p)[1:3])>=2*mid:
                yield p,score
            return
        g = gaps[len(p)-1]
        a = bisect_left(ids,p[-1]+(g-30)*RATE/1000)
        b = bisect_right(ids,p[-1]+(g+30)*RATE/1000)
        for j in ids[a:b]:
            err = (ms(j-p[-1])-g)/15
            yield from more(p+(j,),score+min(24,power[j])-err**2)
    for i in ids:
        yield from more((i,),min(24,power[i]))


def generate(ids,power,mid):
    later = list(paths(ids,power,SECOND,mid))
    start = [p[0] for p,_ in later]
    assert start==sorted(start)
    best = [{} for _ in BETWEEN]
    for a,v in paths(ids,power,FIRST,mid):
        for i,shift in enumerate(BETWEEN):
            low = bisect_left(start,a[3]+(shift-60)*RATE/1000)
            high = bisect_right(start,a[3]+(shift+60)*RATE/1000)
            for b,w in later[low:high]:
                if b[0]<=a[0] or not set(a).isdisjoint(b):
                    continue
                err = (ms(b[0]-a[3])-shift)/30
                item = (-(v+w-err*err),a+b)
                # Feasibility between slots depends only on A's start.
                if a[0] not in best[i] or item<best[i][a[0]]:
                    best[i][a[0]] = item
    return [[(-v,p) for v,p in part.values()] for part in best]


def check(score,triplet,slots,power):
    possible = []
    for mid,p in slots[1]:
        left = [s for s,a in slots[0] if ms(p[0]-a[0])>=1200]
        right = [s for s,b in slots[2] if ms(b[0]-p[0])>=1200]
        if left and right:
            possible.append(max(left)+mid+max(right))
    if not triplet:
        assert not possible
        return
    assert abs(max(possible)-score)<1e-7
    a = np.asarray(triplet)
    assert len(np.unique(a))==24 and min(np.diff(a[:,0]))>=1.2*RATE
    gaps = np.diff(a,axis=1)*1000/RATE
    expected = np.array([[*FIRST,d,*SECOND] for d in BETWEEN])
    scale = np.array([15,15,15,30,15,15,15])
    err = (gaps-expected)/scale
    assert np.max(abs(err))<=2
    assert abs(np.minimum(power[a],24).sum()-(err*err).sum()-score)<1e-7


def find(signal,lo,hi,screen=False,verbose=True):
    z = levels(band(signal,lo,hi))
    peaks = find_peaks(z,distance=ceil(.025*RATE),height=3 if screen else None)[0]
    out = []
    for start in [*range(0,91,13),102]:
        ids = peaks[(peaks>=start*RATE)&(peaks<(start+13)*RATE)].tolist()
        if start==102 and verbose and lo==1800 and not screen:
            original = choices([p for p in ids if z[p]>=6],z)
            for i,s in enumerate(original):
                for _,a in s:
                    print('old slot start_s separation_ms',i+1,f'{a[0]/RATE:.6f}',f'{ms(a[4]-a[3]):+.2f}')
        slots = generate(ids,z,6 if screen else None)
        score,p = solve(slots)
        check(score,p,slots,z)
        out.append(score)
    if verbose:
        print('scores',lo,screen,'controls and target',*(f'{a:.3f}' for a in out))
    return p,z,out[-1]-max(out[:-1]) if p else float('-inf')


def analyze(root,verbose=True):
    x = read(root)[:,0]
    p,z,margin = find(x,1800,4200,False,verbose)
    q,_,_ = find(x,1200,3600,False,verbose)
    r,_,_ = find(x,1800,4200,True,verbose)
    if p is None:
        print('decision no path')
        return
    a = np.asarray(p,dtype='<i8')
    def matching(path):
        return np.abs(a-np.asarray(path))<=.015*RATE if path else np.zeros_like(a,bool)
    stable = matching(q)
    strong = z[a]>=6
    support = strong.reshape(-1,4).sum(1)
    passed = margin>=24 and strong.sum()>=18 and min(support)>=2 and stable.sum()>=18
    if verbose:
        for i,b in enumerate(a):
            print('pair',i+1,'start',f'{b[0]/RATE:.5f}','intervals and separation',
                  *(f'{x:.2f}' for x in np.diff(b)*1000/RATE))
            print('levels',i+1,*(f'{x:.1f}' for x in z[b]),
                  'medians',*(f'{x:.1f}' for x in np.median(z[b].reshape(2,4),axis=1)))
        print('check support',*support,'stable and strong',*(stable&strong).reshape(-1,4).sum(1))
        print('check s64le indices',sha256(a.tobytes()).hexdigest())
        print('decision',bool(passed),'margin',f'{margin:.4f}','strong',strong.sum(),
              'band matches',stable.sum(),'intermediate matches',matching(r).sum())
    return a,strong,stable


if __name__=='__main__':
    analyze(Path(sys.argv[1]))
