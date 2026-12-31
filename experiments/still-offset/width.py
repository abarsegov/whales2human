"""FL103. How broad can an admissible positive-H displacement box be?"""
from fractions import Fraction as F
from math import ceil,floor,inf,nextafter
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from offsets import TAGS,boundaries,grid,group,sources,value
from qualify import levels,verify_one,within


def measure(tr,ts,x):
    r = []
    for t in ts:
        z = [F(tr.at((t+x)+u)) for u in (-30.,0.,30.)]
        r.append(z[2]-2*z[1]+z[0])
    return sum(abs(b)-abs(a) for a,b in zip(r[::2],r[1::2]))/(len(r)//2)


def cells(tr,ts,ps):
    budget = levels(tr,ps,0.)[1]
    points = grid(tr,ts)
    for t in ts:
        points.update(boundaries(lambda x:ceil((t+x)-30.)))
        points.update(boundaries(lambda x:floor(t+x)))
    xs = sorted(points)
    out = []
    for i,a in enumerate(xs):
        b = nextafter(xs[i+1],-inf) if i+1<len(xs) else 1.
        assert a<=b
        ok,cost,_ = levels(tr,ts,a)
        feasible = ok and within(cost,budget)
        h = measure(tr,ts,a)
        for v in {a,b,float((F(a)+F(b))/2)}:
            flag,cap,metrics = verify_one(tr,ts,v)
            assert feasible==(flag and all(x<=y for x,y in zip(cap,budget)))
            assert h==measure(tr,ts,v) and abs(metrics[1]-float(h))<1e-11
        out.append((F(a),F(b),h if feasible else None))
    return out


def subruns(events):
    result = []
    for i,(a,_,_) in enumerate(events):
        smallest = None
        for j in range(i,len(events)):
            _,b,h = events[j]
            if h is None:
                break
            if smallest is None or h<smallest:
                smallest,worst = h,j
            result.append((b-a,smallest,i,j,worst))
    return result


def via_threshold(events,width):
    # Independent inverse check. For each target H check the widest unbroken run.
    choices = set(r[2] for r in events if r[2] is not None)
    for limit in sorted(choices,reverse=True):
        start = None
        for a,b,h in events:
            if h is None or h<limit:
                start = None
            else:
                if start is None:
                    start = a
                if b-start>=width:
                    return limit
    return None


def weighted(values):
    days = group(TAGS,'date')
    return sum(sum(values[t] for t in g)/len(g) for g in days.values())/len(days)


def solve(runs,width):
    chosen = {}
    for t in TAGS:
        opts = (r for r in runs[t] if r[0]>=width)
        best = max(opts,key=lambda z:(z[1],z[0]),default=None)
        if best is None:
            return None,None
        chosen[t] = best
    return weighted({t:v[1] for t,v in chosen.items()}),chosen


def verify(events,runs,width):
    h,choice = solve(runs,width)
    other = {t:via_threshold(events[t],width) for t in TAGS}
    if h is None:
        assert None in other.values()
    else:
        assert h==weighted(other)
    return h,choice


def main(args):
    _,tracks,_,schedules,_ = sources(*args)
    chosen,base = schedules['guard-Rmin'],schedules['parent']
    events = {k:cells(tracks[k],chosen[k],base[k]) for k in TAGS}
    runs = {k:subruns(e) for k,e in events.items()}
    widths = sorted({r[0] for options in runs.values() for r in options})
    maxvalid = min(max(r[0] for r in options) for options in runs.values())
    top,_ = verify(events,runs,F(0))
    assert round(float(top),8)==.00403305
    print('grid-free positive maximum m %.10f'%float(top))
    print('distinct candidate widths',len(widths),'maximum admissible ms %.9f'%float(maxvalid*1000))
    lo,hi = -1,len(widths)
    while hi-lo>1:
        i = (lo+hi)//2
        score,_ = solve(runs,widths[i])
        if score is not None and score>0:
            lo = i
        else:
            hi = i
    assert lo>=0
    w = widths[lo]
    bottom,witness = verify(events,runs,w)
    assert bottom>0 and w<=maxvalid
    print('maximum width ms %.9f half-width ms %.9f worst H m %+.10f'%
          (float(1000*w),float(500*w),float(bottom)))
    worst = {}
    for t,(width,h,i,j,v) in witness.items():
        a,b = events[t][i][0],events[t][j][1]
        assert b-a==width and width>=w
        assert all(x[2] is not None and x[2]>=h for x in events[t][i:j+1])
        worst[t] = float(events[t][v][0])
        print(t,'lower',repr(float(a)),'upper',repr(float(b)),'worst',repr(worst[t]))
    assert abs(value(tracks,chosen,worst,1)-float(bottom))<1e-11
    if hi<len(widths):
        s,_ = verify(events,runs,widths[hi])
        assert s is None or s<=0
        print('next greater width ms',repr(float(widths[hi]*1000)),
              'invalid' if s is None else 'H %+.10f'%float(s))
    for target in (F(1,10),maxvalid):
        result,_ = verify(events,runs,target)
        print('width ms %.9f'%float(1000*target),
              'invalid' if result is None else 'H %+.10f'%float(result))
    print('positive H passes 100 ms',w>=F(1,10))
    for hz in (100,10):
        best = {}
        for t in TAGS:
            tr = tracks[t]
            budget = levels(tr,base[t],0.)[1]
            valid = []
            for j in range(-hz,hz+1):
                ok,cost,_ = levels(tr,chosen[t],j/hz)
                if ok and within(cost,budget):
                    valid.append(measure(tr,chosen[t],j/hz))
            best[t] = max(valid)
        print('lattice ms',1000//hz,'maximum H %+.10f'%float(weighted(best)))
    print('exact widths, independent threshold runs and scalar checks agree')


if __name__=='__main__':
    main(sys.argv[1:])
