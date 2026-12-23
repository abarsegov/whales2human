"""TP-02. python -I paired_support.py DATA_ROOT."""
from bisect import bisect_left,bisect_right
from math import ceil,floor,isfinite
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import paired_pressure as tp
import numpy as np


def rise(tag,t):
    if t-22<tag.on or t+1>tag.off:
        return float('nan')
    return tag.med(t-21)-tag.med(t-1)


def active(tag,t):
    i = bisect_left(tag.times,t)
    return bool(i and tag.ends[i-1]>t-10 or bisect_right(tag.times,t+1)>i)


def main(root):
    marks,tags = tp.read(root)
    aa,bb = tags
    pairs = tp.clocks(marks)
    outcomes = []
    misses = 0
    for (i,j,k),expected in zip(tp.PAIRS,[27,1,26]):
        t,u = marks[i].time,marks[j].time
        fn = tp.clock(t,pairs)
        assert fn and abs(fn(t)-u)<=.1
        anchors = sorted([p for p in pairs if abs(p[0]-t)<=900],
                         key=lambda p:(abs(p[0]-t),p))[:10]
        xs = [p[0] for p in anchors]
        initial = aa.history(t),bb.history(u)
        assert all(initial)
        before = np.array([rise(aa,t),rise(bb,u)])
        assert np.allclose(before,[-20*a.w for a in initial],rtol=0,atol=1e-9)
        eligible,relaxed = [],[]
        for q in range(ceil(t-900),floor(t-45)+1):
            v = fn(q)
            moving = np.array([rise(aa,q),rise(bb,v)])
            if not np.isfinite(moving).all():
                continue
            error = float(max(abs(before-moving)))
            flag = active(aa,q) or active(bb,v)
            relaxed.append((error,flag))
            cost = sum(tp.distance(a,b) for a,b in zip(initial,
                       (aa.history(q,True),bb.history(v,True))))
            if isfinite(cost):
                assert not flag
                eligible.append((cost,-q,error,moving))
        assert len(eligible)==expected
        cost,neg,error,matched = min(eligible,key=lambda r:r[:2])
        near = sum(r[2]<=1 for r in eligible)
        misses += int(near==0)
        print('rows',i,j,'prior (m)',*np.round(before,4),'matched',*np.round(matched,4))
        print('eligible, both rose >=1, balanced, best error, chosen error, chosen outside clock span',
              len(eligible),sum(min(r[3])>=1 for r in eligible),near,
              round(min(r[2] for r in eligible),4),round(error,4),not min(xs)<=-neg<=max(xs))
        print('relaxed, balanced, vetoed by recent or current marks, best error',
              len(relaxed),sum(e<=1 for e,f in relaxed),sum(e<=1 and f for e,f in relaxed),
              round(min(e for e,f in relaxed),4))
        outcomes.append((i,j,t,fn(t),k,before))
    print('openings with no comparable controls',misses,'pass',misses>=2)
    for i,j,t,v,k,before in outcomes:
        actual = tp.measure(aa.trace(t),bb.trace(v))
        assert actual['k']==[-k,-k]
        # Same sign convention as rise above, positive when shallower.
        end = -actual['last']
        print(i,j,'predicted first second',*[ceil(60/d) if d>0 else None for d in before],
              'observed',k,k,'expected, observed, difference in m',
              *np.round(np.r_[before,end,end-before],4))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main(Path(sys.argv[1]))
