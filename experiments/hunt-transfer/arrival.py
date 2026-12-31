"""FL131. What can a delayed observation stream certify?"""
from bisect import bisect_left, bisect_right
from collections import Counter
from math import inf, nextafter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import direct


def ends(t):
    # Independently list qualifying runs and merge before applying a time window.
    out = []
    i = 0
    for j in range(1,len(t)+1):
        if j<len(t) and t[j]-t[j-1]<.1:
            continue
        if j-i>=11:
            if out and t[i]-out[-1]<=1:
                out.pop()
            out.append(t[j-1])
        i = j
    return out


def risk(prefix,e,c):
    # First representable strictly later time. Equal times are in the prefix.
    nxt = nextafter(c,inf)
    if nxt-e<=1:
        return 'fresh'
    if nxt-prefix[-1]>=.1:
        return 'none'
    i = len(prefix)-1
    while i>0 and prefix[i]-prefix[i-1]<.1:
        i -= 1
    return 'tail' if prefix[i]-e<=1 else 'none'


def audit(t,g,e,c):
    # 3 spare seconds at the left suffice for the qualifying 10 gaps (<1 s)
    # of any run ending in the window. Joining only changes the earlier end.
    prefix = list(map(float,t[bisect_left(t,g-13):bisect_right(t,c)]))
    start = nextafter(c,inf)
    candidates = lambda v: [z for z in ends(v) if g-10<z<=g-5]
    observed = candidates(prefix)
    assert e in observed
    extensions = [[first+.04*i for i in range(11)] for first in (start,c+.11)]
    altered = [candidates(prefix+extra) for extra in extensions]
    uncertain = {z for z in observed if risk(prefix,z,c)!='none'}
    for z in observed:
        assert (z in uncertain)==any(z not in alt for alt in altered)
        if c-z>=2:
            assert z not in uncertain
    certified = bool(set(observed)-uncertain)
    assert certified==all(bool(alt) for alt in altered)
    near = min(abs(c-e-1),abs(c-prefix[-1]-.1))<=1e-9
    return risk(prefix,e,c),certified,near


def fixtures():
    tone = lambda e: [e-i*.04 for i in range(10,-1,-1)]
    for suffix,c,label in [([],10.,'fresh'),([],10.99,'fresh'),([],11.,'none'),
                           ([10.97,11.02],11.06,'tail'),([10.97],11.2,'none'),
                           ([11.01],11.02,'none'),([11.],11.05,'tail')]:
        g = c+5
        r,cert,_ = audit(tone(10.)+suffix,g,10.,c)
        assert (r,cert)==(label,label=='none')
    assert audit(tone(7.)+tone(10.),15.,10.,10.)[:2]==('fresh',True)
    assert ends(tone(9.)+tone(10.39))==[10.39]
    assert ends(tone(9.)+tone(10.41))==[9.,10.41]


def support(w,q,cut):
    i = bisect_right(w.t,q)-1
    assert 0<=i<len(w.t)-1
    future = w.t[i]<q and w.t[i+1]>cut
    return bool(future),bool(future and w.z[i]==w.z[i+1])


def cases(a,b,p):
    out = []
    for e in a.buzz[:,1]:
        j = bisect_left(p.g,e+5)
        if j<len(p.g) and 0<=p.g[j]-(e+5)<5:
            out.append((j,float(p.g[j]),float(e)))
    np.testing.assert_array_equal([j for j,g,e in out],p.at)
    return out


def collect(d,a,b,p):
    ret = []
    for j,g,e in cases(a,b,p):
        r,cert,near = audit(a.t,g,e,g-5)
        assert audit(a.t,g,e,g)[:2]==('none',True)
        features = ((a,g-5,g-5),(a,g-5,g),(b,g,g),(b,g-20,g),(b,g-60,g))
        left = [support(*arg) for arg in features]
        assert all(np.isfinite(w.depth(np.array([q]))[0]) for w,q,_ in features)
        h = float(b.hunt(np.array([g]))[0])
        short = (g-5-a.hunt(np.array([g-5]))[0]<600,g-h<600)
        ret.append((d,g,(d[:3],d[-1],h),r,cert,near,e==g-5,g-e>=7,left,short))
    return ret


def show(label,v):
    counts = Counter(x[3] for x in v)
    def size(rows):
        return (len(rows),len({x[:2] for x in rows}),len({x[2] for x in rows}))
    ok = [x for x in v if x[3]=='none']
    cue = [x for x in v if x[4]]
    print(label,*size(v),*size(ok),counts['fresh'],counts['tail'],*size(cue),
          sum(x[5] for x in v),sum(x[6] for x in v),sum(x[7] for x in v))
    return label+' '+' '.join(str(sum(x[8][j][k] for x in v))
                              for j in range(5) for k in range(2))+' '+' '.join(
        str(sum(int(x[9][j]) for x in v)) for j in range(2))


def main(path):
    fixtures()
    _,pairs = direct.load(path)
    print('case, distinct pair-tick, recipient hunt counts for total and certified ends,',
          'fresh, tail, three counts for certified presence, near boundary, e=cut, sufficient')
    details,all_rows = [],[]
    for d,(a,b,p) in pairs.items():
        rows = collect(d,a,b,p)
        all_rows.extend(rows)
        details.append(show(d,rows))
    assert len(all_rows)==440
    details.append(show('selected',[x for x in all_rows if x[0] in direct.SELECT]))
    details.append(show('all',all_rows))
    print('Future neighbor, of which equal depth, for A lagged, A central, B now,',
          'B -20 and B -60, then short A, short B')
    print(*details,sep='\n')
    print('all 440 known at source clock g, both suffix checks and fixtures passed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
