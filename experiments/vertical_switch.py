"""VR-01. Run python -I vertical_switch.py clall.txt. Standard library only."""
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import pairwise, permutations
from math import ceil, floor, fsum, isfinite
from pathlib import Path
from statistics import fmean
import sys

DATES = {'sw02_254':(40164,37731,38055),'sw03_253':(0,'582.55','2363.91'),
         'pm10_222':(44400,45360),'pm10_228':(36960,43560)}
EXPECTED = {0:(39,0,0,-1.00378),-60:(29,34,24,-.17223),60:(38,29,28,1.46630),
            -300:(34,35,30,-1.91645),300:(36,34,31,1.07743)}


class Series:
    def __init__(self,rows):
        self.times = sorted(rows)
        self.depth = [rows[t] for t in self.times]
        self.bout = [0]
        for u,v in pairwise(self.times):
            self.bout.append(self.bout[-1]+(v-u>=480))

    def z(self,t):
        j = bisect_right(self.times,t)-1
        if j>=0 and self.times[j]>=t-5:
            return self.depth[j]

    def status(self,t):
        z,y = self.z(t),self.z(t-60)
        if z is None or y is None or min(z,y)<100:
            return
        j = bisect_right(self.times,t)
        return self.bout[j-1],z,z-y,j-bisect_right(self.times,t-60)


def source(path):
    assert sha256(path.read_bytes()).hexdigest()=='266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
    offset = {date+c:D(x) for date,values in DATES.items() for c,x in zip('abc',values)}
    rows = {tag:{} for tag in offset}
    with path.open() as f:
        next(f)
        for line in f:
            _,s,label,depth = line.split()
            tag = label.strip('"')
            if tag not in rows or 'NA' in (s,depth):
                continue
            t,z = D(s)+offset[tag],float(depth)
            if not (t.is_finite() and isfinite(z)):
                continue
            if tag.startswith('sw02') and t<55200:
                continue
            rows[tag][t] = z
    decimals = max(-v.as_tuple().exponent for table in rows.values() for v in table)
    exact = all(t*10000==int(t*10000) for table in rows.values() for t in table)
    print('places',decimals,'exact on .0001 s grid',exact)
    if exact:
        rows = {tag:{D(int(t*10000))/10000:z for t,z in group.items()} for tag,group in rows.items()}
    return {tag:Series(group) for tag,group in rows.items()}


def retrace(depth):
    dz = [y-x for x,y in pairwise(depth)]
    return min(fsum(x for x in dz if x>0),-fsum(x for x in dz if x<0))


def delta(track,t):
    z = [track.z(t+k) for k in range(-60,61,20)]
    if None not in z:
        return retrace(z[3:])-retrace(z[:4])


def qualify(left,right):
    for a,b in zip(left,right):
        if a[0]!=b[0] or abs(a[1]-b[1])>100 or abs(a[2]-b[2])>30:
            return False
    return abs(left[0][3]-right[0][3])>=10 and abs(left[1][3]-right[1][3])<=20


def rebuild(data,shift):
    eligible = matched = 0
    pairs = {}
    for date in DATES:
        for a,b in permutations([label for label in data if label.startswith(date)],2):
            A,B = data[a],data[b]
            pending = []
            for t in range(120*ceil(B.times[0]/120),floor(B.times[-1])+1,120):
                # Query A on its own time axis rather than moving the entire record.
                now = A.status(t-shift),B.status(t)
                if None in now or any(B.z(t-j) is None for j in (120,100,80,40,20)):
                    continue
                eligible += 1
                pending = [p for p in pending if t-p[0]<=900]
                old = next((p for p in reversed(pending) if qualify(now,p[1])),None)
                if old is None:
                    pending.append((t,now))
                    continue
                pending.remove(old)
                matched += 1
                high,low = (t,old[0]) if now[0][3]>old[1][0][3] else (old[0],t)
                values = delta(B,high),delta(B,low)
                if None not in values:
                    assert (a,b,high,low) not in pairs
                    pairs[a,b,high,low] = values
    return pairs,eligible,matched


def weighted(group,omit=None):
    selected = {k:v for k,v in group.items() if k[0][:-1]!=omit}
    num = Counter(a[:-1] for a,b,h,l in selected)
    units,contrast = {},defaultdict(list)
    for (a,b,h,l),(high,low) in selected.items():
        day = a[:-1]
        w = 1/(len(num)*num[day])
        contrast[day].append(high-low)
        for u,sign,y in ((h,1,high),(l,-1,low)):
            assert (a,b,u) not in units
            units[a,b,u] = sign,w,y
    total = fmean(fmean(v) for v in contrast.values())
    assert abs(total-fsum(s*w*y for s,w,y in units.values()))<1e-9
    return selected,units,total


def account(original,other,shift,omit):
    p,a,v0 = weighted(original,omit)
    q,b,v1 = weighted(other,omit)
    shared = a.keys() & b.keys()
    difference = v1-v0
    enter = fsum(b[k][0]*b[k][1]*b[k][2] for k in b.keys()-shared)
    leave = -fsum(a[k][0]*a[k][1]*a[k][2] for k in a.keys()-shared)
    switches,weights = {},{}
    for k in sorted(shared):
        s0,w0,y = a[k]
        s1,w1,z = b[k]
        assert y==z
        if s1!=s0:
            switches[k] = y*(w0+w1)*(s1-s0)/2
        weights[k] = y*(w1-w0)*(s0+s1)/2
    switch,weight = fsum(switches.values()),fsum(weights.values())
    assert abs(enter+leave+switch+weight-difference)<1e-9
    reversed_pairs = [(A,B,h,l) for A,B,h,l in p if (A,B,l,h) in q]
    flip = fsum(switches[A,B,h]+switches[A,B,l] for A,B,h,l in reversed_pairs)
    print('shift',shift,'omit',omit,'old / new %.6f %.6f' % (v0,v1),
          'shared / switches',len(shared),len(switches))
    print(' enter exit weight switch delta residual %.6f %.6f %.6f %.6f %.6f %.6f' %
          (enter,leave,weight,switch,difference,difference-switch))
    print(' identical / reversed pairs',len(p.keys()&q.keys()),len(reversed_pairs),
          'reversal contribution %.6f' % flip,
          'switch fraction',round(switch/difference,6) if difference!=0 else None)
    if shift==60 and omit is None:
        assert difference>0
        print('switches account for less than half',switch<.5*difference)


def main(path):
    if not __debug__:
        raise RuntimeError('Run with assertions')
    data = source(path)
    packs = {}
    for shift,expected in EXPECTED.items():
        p,n,m = rebuild(data,shift)
        packs[shift] = p
        nominal = packs[0]
        score = weighted(p)[2]
        actual = len(p),len(nominal.keys()-p.keys()),len(p.keys()-nominal.keys()),round(score,5)
        print('shift',shift,'eligible',n,'matched',m,'complete lost added score',*actual)
        assert actual==expected
        if shift==0:
            assert n==626 and m==56
            counts = Counter(k[0][:-1] for k in p)
            assert [counts[d] for d in DATES]==[16,20,0,3]
            assert len({(b,t) for a,b,h,l in p for t in [h,l]})==72
    for shift in [60,-60,-300,300]:
        for omit in ([None,*DATES] if shift==60 else [None]):
            account(packs[0],packs[shift],shift,omit)
    print('original, reuse and signed accounting checks passed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
