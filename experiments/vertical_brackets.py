"""VR-03. python -I vertical_brackets.py clall.txt, next to both earlier scripts."""
from bisect import bisect_left,bisect_right
from collections import Counter,defaultdict
from itertools import combinations
from math import fsum,inf,isfinite
from pathlib import Path
from statistics import fmean,median
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import vertical_missing as m
from vertical_missing import DAYS,EPS,v

if not __debug__:
    raise RuntimeError('Run with assertions')


def flanks(series,tick):
    i = bisect_left(series.times,tick-5)-1
    j = bisect_right(series.times,tick)
    # Store positive distances to the edges of the window being masked.
    left = right = None
    if i>=0 and series.times[i]>=tick-65:
        left = float(tick-5-series.times[i]),series.depth[i]
    if j<len(series.times) and series.times[j]<=tick+60:
        right = float(series.times[j]-tick),series.depth[j]
    return left,right


def rate(pair,y):
    l,r = pair
    required = [0.]
    if l and r:
        distance = abs(l[1]-r[1]) if y is None else abs(l[1]-y)+abs(r[1]-y)
        required.append(distance/(l[0]+r[0]+5))
    if y is not None:
        for f in (l,r):
            if f:
                required.append(abs(y-f[1])/(f[0]+5))
    return max(required)


def interval(pair,V):
    l,r = pair
    lo,hi = 0.,inf
    for f in pair:
        if f:
            distance = V*(f[0]+5)
            lo,hi = max(lo,f[1]-distance),min(hi,f[1]+distance)
    if l and r:
        reach = V*(l[0]+r[0]+5)
        if abs(l[1]-r[1])>reach+EPS:
            return None
        lo = max(lo,(l[1]+r[1]-reach)/2)
        hi = min(hi,(l[1]+r[1]+reach)/2)
    if lo<=hi+EPS:
        return lo,hi


def contains(box,y):
    return box is not None and box[0]-EPS<=y<=box[1]+EPS


def vertices(z,C,windows):
    unknown = [i for i,y in enumerate(z) if y is None]
    if not unknown:
        return [(v.retrace(z),z)]*2
    fixed = np.array([0. if y is None else y for y in z])
    basis = np.eye(4)
    planes = [(basis[i],0.) for i in unknown]
    for i in unknown:
        if windows[i] is None:
            return None
        planes.extend((basis[i],u) for u in windows[i] if isfinite(u))
    planes.extend((basis[i]-basis[i-1],u) for i in (1,2,3) for u in (-C,0.,C))
    planes.append((basis[3]-basis[0],0.))
    witness = []
    for chosen in combinations(planes,len(unknown)):
        lhs = np.array([x for x,y in chosen])
        mat = lhs[:,unknown]
        if abs(np.linalg.det(mat))<.5:
            continue
        x = fixed.copy()
        x[unknown] = np.linalg.solve(mat,np.array([y for x,y in chosen])-lhs@fixed)
        if any(not contains(windows[i],x[i]) for i in unknown) or m.scale(x)>C+EPS:
            continue
        w = tuple(x.tolist())
        witness.append((v.retrace(w),w))
    if witness:
        return min(witness),max(witness)


def weights(chosen,days):
    count = Counter(a[:-1] for a,b,h,l in chosen if a[:-1] in days)
    assert set(count)==set(days)
    coeff = defaultdict(float)
    for a,b,h,l in chosen:
        d = a[:-1]
        if d in days:
            w = 1/(count[d]*len(days))
            coeff[b,h] += w
            coeff[b,l] -= w
    return coeff


def contrast(chosen,current,limits,days):
    coeff = weights(chosen,days)
    output = []
    for upper in (False,True):
        index = {k:int((w>0)==upper) for k,w in coeff.items()}
        total = fsum(w*(limits[k][index[k]][0]-current[k]) for k,w in coeff.items())
        # Replay using a single trajectory per unique B minute.
        value = {k:v.retrace(limits[k][index[k]][1])-current[k] for k in coeff}
        byday = defaultdict(list)
        for a,b,h,l in chosen:
            if a[:-1] in days:
                byday[a[:-1]].append(value[b,h]-value[b,l])
        assert abs(total-fmean(fmean(x) for x in byday.values()))<EPS
        output.append(total)
    return output


def main(path):
    assert interval(((1.,5.),(1.,5.)),1.)==(1.5,8.5)
    assert interval(((1.,5.),(1.,13.)),1.) is None
    data = v.source(path)
    chosen,future,current = m.match(data)
    C = max(m.scale(z) for z in future.values())
    assert abs(C-35.77676543)<EPS
    known,missing = {},{}
    for key,z in future.items():
        b,t = key
        for i in (1,2,3):
            pair = flanks(data[b],t+i*20)
            destination = missing if z[i] is None else known
            destination[key,i] = pair,z[i]
    assert len(missing)==19 and len(known)==296
    for label,points in [('known',known),('missing',missing)]:
        counts = Counter(sum(bool(side) for side in p) for p,y in points.values())
        gaps = [l[0]+r[0] for (l,r),y in points.values() if l and r]
        print(label,'two / one / zero flanks',counts[2],counts[1],counts[0],
              'max distance sum',round(max(gaps),5) if gaps else None)
    for ((b,t),i),(pair,_) in missing.items():
        if b.startswith(DAYS[2]):
            print('single pair date offset',20*i,'flank distances from edges',
                  [round(x[0],6) if x else None for x in pair])
    for speed in (C/20,2*C/20):
        failures = [k for k,(pair,y) in known.items() if not contains(interval(pair,speed),y)]
        print('rate %.6f missed %d of %d' % (speed,len(failures),len(known)))
    speeds = C/20,max(rate(*r) for r in known.values()),max(rate(*r) for r in missing.values())
    V = max(speeds)
    print('grid / hidden / endpoints m per second',*[round(x,8) for x in speeds])
    assert all(contains(interval(p,V),y) for p,y in known.values())

    for cm,vm in [(1,1),(1,2),(2,2)]:
        cap,speed = cm*C,vm*V
        print('step and rate multiples',cm,vm)
        boxes = {k:interval(pair,speed) for k,(pair,_) in missing.items()}
        widths = [x[1]-x[0] for x in boxes.values() if x and isfinite(x[1])]
        print('finite boxes',len(widths),'median width',round(median(widths),6) if widths else None)
        baseline,limits = {},{}
        for k,z in future.items():
            free = {i:(0.,inf) for i in range(1,4) if z[i] is None}
            ref = m.bounds(z,cap)
            test = vertices(z,cap,free)
            assert max(abs(ref[i][0]-test[i][0]) for i in (0,1))<=EPS
            baseline[k] = ref
            ans = vertices(z,cap,{i:boxes[k,i] for i in free})
            if ans is not None:
                assert ref[0][0]-EPS<=ans[0][0]<=ans[1][0]<=ref[1][0]+EPS
                for result,w in ans:
                    assert m.scale(w)<=cap+EPS and abs(result-v.retrace(w))<EPS
                    assert all(contains(boxes[k,i],w[i]) for i in free)
                    assert all(w[i]==x for i,x in enumerate(z) if x is not None)
            limits[k] = ans
        print('infeasible minutes',sum(x is None for x in limits.values()))
        for lab,days in [('all',DAYS),('no singleton',DAYS[:2]+DAYS[3:]),('two large',DAYS[:2])]:
            if any(limits[k] is None for k in weights(chosen,days)):
                print(lab,'infeasible')
                continue
            a,b = contrast(chosen,current,baseline,days)
            lo,hi = contrast(chosen,current,limits,days)
            assert a-EPS<=lo<=hi<=b+EPS
            ratio = (hi-lo)/(b-a)
            print(lab,'low / high %.6f %.6f ratio %.6f' % (lo,hi,ratio),
                  'half or less',ratio<=.5,'spans zero and one',lo<=0 and hi>=1)
            if lab=='all':
                ws = weights(chosen,days)
                width = fsum(abs(ws[k])*(r[1][0]-r[0][0]) for k,r in limits.items() if k[0].startswith(DAYS[2]))
                print('single date contribution to width %.6f' % width)
    print('synthetic, nesting, free ranges and feasible-path replays passed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
