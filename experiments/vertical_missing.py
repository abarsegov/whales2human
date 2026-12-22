"""VR-02. Run python -I vertical_missing.py clall.txt next to vertical_switch.py."""
from collections import Counter, defaultdict
from itertools import combinations, pairwise, permutations
from math import ceil, floor, fsum
from pathlib import Path
from statistics import fmean
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import vertical_switch as v

if not __debug__:
    raise RuntimeError('Run with assertions')

DAYS = list(v.DATES)
EPS = 1e-8


def match(data):
    complete,n,m = v.rebuild(data,0)
    chosen = []
    future,current = {},{}
    lost = Counter()
    eligible = 0
    for date in DAYS:
        for a,b in permutations([tag for tag in data if tag[:-1]==date],2):
            A,B = data[a],data[b]
            ready = {}
            for t in range(120*ceil(B.times[0]/120),floor(B.times[-1])+1,120):
                pair = A.status(t),B.status(t)
                if None in pair or any(B.z(t-u) is None for u in (20,40,80,100,120)):
                    continue
                eligible += 1
                for old in range(t-120,t-901,-120):
                    if old in ready and v.qualify(pair,ready[old]):
                        prev = ready.pop(old)
                        h,l = (t,old) if pair[0][3]>prev[0][3] else (old,t)
                        chosen.append((a,b,h,l))
                        break
                else:
                    ready[t] = pair
    assert eligible==n==626 and len(chosen)==m==56
    assert [sum(a[:-1]==d for a,b,h,l in chosen) for d in DAYS]==[24,27,1,4]
    verified = {}
    for a,b,h,l in chosen:
        values = []
        for side,t in enumerate((h,l)):
            assert t%120==0
            key = b,t
            track = data[b]
            z = tuple(track.z(t+i) for i in (0,20,40,60))
            assert z[0] is not None and min(x for x in z if x is not None)>=0
            known = v.retrace([track.z(t+i) for i in (-60,-40,-20,0)])
            assert future.setdefault(key,z)==z and current.setdefault(key,known)==known
            if None in z:
                lost[a[:-1],side] += 1
            else:
                values.append(v.retrace(z)-known)
        if len(values)==2:
            verified[a,b,h,l] = tuple(values)
    assert verified==complete and len(complete)==39
    assert round(v.weighted(complete)[2],5)==-1.00378
    assert [(lost[d,0],lost[d,1]) for d in DAYS]==[(5,4),(1,6),(1,0),(1,0)]
    for b in data:
        ticks = sorted(t for label,t in future if label==b)
        assert all(u-t>60 for t,u in pairwise(ticks))
    return chosen,future,current


def scale(z):
    return max((abs(z[i]-z[j])/(j-i) for i,j in combinations(range(4),2)
                if z[i] is not None and z[j] is not None),default=0.)


def bounds(z,cap):
    # Each cell of the absolute-value expression is linear. Its vertices
    # are intersections of independent boundary or sign-change planes.
    unknown = [i for i,y in enumerate(z) if y is None]
    assert z[0] is not None
    base = np.array([0. if y is None else y for y in z])
    if scale(z)>cap+EPS:
        return None
    if not unknown:
        x = v.retrace(z)
        return ((x,z),(x,z))
    e = np.eye(4)
    eq = [(e[i],0.) for i in unknown]
    eq.extend((e[i]-e[i-1],step) for i in (1,2,3) for step in (-cap,0.,cap))
    eq.append((e[3]-e[0],0.))
    witnesses = []
    for group in combinations(eq,len(unknown)):
        a = np.stack([row for row,y in group])
        rhs = np.array([y for row,y in group])-a@base
        mat = a[:,unknown]
        if abs(np.linalg.det(mat))<.5:
            continue
        x = base.copy()
        x[unknown] = np.linalg.solve(mat,rhs)
        if x.min()>=-EPS and np.max(np.abs(np.diff(x)))<=cap+EPS:
            x = tuple(float(y) for y in x)
            r = (fsum(abs(a-b) for a,b in pairwise(x))-abs(x[-1]-x[0]))/2
            assert abs(v.retrace(x)-r)<EPS and -EPS<=r<=cap+EPS
            witnesses.append((r,x))
    assert witnesses
    lo,hi = min(witnesses),max(witnesses)
    observed = [i for i,x in enumerate(z) if x is not None]
    path = np.interp(np.arange(4),observed,base[observed]).tolist()
    assert abs(v.retrace(path)-lo[0])<EPS and scale(path)<=cap+EPS
    return ((v.retrace(path),tuple(path)),hi)


def tests():
    assert bounds((1,None,None,5),1) is None
    for z,cap,low,high in [((4,None,None,None),1,0,1),
                            ((.2,None,None,.2),1,0,1),
                            ((5,6,5,None),1,1,1),
                            ((3,None,5,4),1,1,1)]:
        left,right = bounds(z,cap)
        assert abs(left[0]-low)<EPS and abs(right[0]-high)<EPS
    print('synthetic flat, bridge, reversal and nonzero endpoint checks passed')


def assess(chosen,current,limits,days,label,pooled=False):
    rows = [c for c in chosen if c[0][:-1] in days]
    counts = Counter(a[:-1] for a,b,h,l in rows)
    assert set(counts)==set(days)
    coefficients = defaultdict(float)
    for a,b,h,l in rows:
        weight = 1/len(rows) if pooled else 1/(len(counts)*counts[a[:-1]])
        coefficients[b,h] += weight
        coefficients[b,l] -= weight

    def witness(side):
        z = {k:limits[k][idx][1] for k,idx in side.items()}
        y = {k:v.retrace(path)-current[k] for k,path in z.items()}
        scores = defaultdict(list)
        for a,b,h,l in rows:
            scores[a[:-1]].append(y[b,h]-y[b,l])
        if pooled:
            return fmean(value for group in scores.values() for value in group)
        return fmean(fmean(group) for group in scores.values())

    estimates = []
    for high in (False,True):
        use = {k:int((w>0)==high) for k,w in coefficients.items()}
        score = fsum(w*(limits[k][use[k]][0]-current[k]) for k,w in coefficients.items())
        assert abs(witness(use)-score)<EPS
        estimates.append(score)
    lo,hi = estimates
    baseline = witness(dict.fromkeys(coefficients,0))
    widths = {k:abs(w)*(limits[k][1][0]-limits[k][0][0]) for k,w in coefficients.items()}
    assert lo-EPS<=baseline<=hi+EPS and abs(fsum(widths.values())-(hi-lo))<EPS
    print(label,len(rows),'low / no extra turns / high %.6f %.6f %.6f' % (lo,baseline,hi))
    if label=='all dates':
        for d in days:
            share = [value for k,value in widths.items() if k[0][:-1]==d]
            print(' ',d,'total width / largest minute %.6f %.6f' % (fsum(share),max(share)))
    return lo,hi


def main(path):
    tests()
    chosen,future,current = match(v.source(path))
    incomplete = [z for z in future.values() if None in z]
    cap = max(scale(z) for z in future.values())
    print('matched 56 complete 39, 112 sides, distinct minutes',len(future),
          'incomplete',len(incomplete),'missing nodes',sum(z.count(None) for z in incomplete))
    print('C %.9f metres per step' % cap)
    previous = None
    for multiple in (1,2):
        print('cap multiple',multiple)
        limits = {k:bounds(z,multiple*cap) for k,z in future.items()}
        for k,pair in limits.items():
            assert pair is not None
            if previous is not None:
                assert pair[0][0]<=previous[k][0][0]+EPS and pair[1][0]>=previous[k][1][0]-EPS
            if None not in future[k]:
                assert abs(pair[0][0]-pair[1][0])<EPS
        previous = limits
        def report(days,label,pooled=False):
            return assess(chosen,current,limits,days,label,pooled)
        lo,hi = report(DAYS,'all dates')
        print('can span zero and +1 m',lo<=0 and hi>=1)
        for d in DAYS:
            report([d],d)
            report([x for x in DAYS if x!=d],'without '+d)
        report(DAYS,'match weighted',True)
        report(DAYS[:2],'two dates with 10+ pairs')
    print('matching, coverage, interpolation, feasibility, nesting and witness checks passed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
