"""Check the geometry of the original close S08 predictions in #55 and #3666."""
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import median
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pacific_arrival as pa

NAME = '1706_20170716_034821_568.flac'
SHA = '323f0a7aba23ab621aa822c0aa2aec729df715cddbe98f93f4dc915fb8c07bd8'
EXPECTED = [
    (674119,6378,58364,56243,55085,'close',(727749,-2114),(729204,-1976)),
    (1068815,7358,65864,64982,66911,'resolved',(1125703,-1968),(1135726,-2105)),
    (1135726,7424,65864,66911,68197,'resolved',(1190857,-1967),(1203923,-2104)),
    (1839502,8100,60589,59393,56666,'missing',None,(1896168,-1979)),
]


def detect(x):
    counts = Counter()
    pulses = pa.detect(x,pa.DEV,counts,False)
    trials = list(pa.trials(NAME,pulses,counts))
    return pulses, {r.b_time:r for r in trials if r.condition=='near'}, counts


def history(pulses,r):
    return tuple(tuple((p.t,p.lag) for p in pulses
                       if p.path==k and p.t<=r.b_time)[-4:] for k in (r.a,r.b))


def replay(path):
    assert path.name==NAME
    digest = sha256((HERE/'pacific_arrival.py').read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    assert digest=='54a36d1042ace10a1a80e9013d173ef9c4a83b3792b3b8caf8984e9ab43ff920'
    x = pa.filtered(path,SHA)
    pulses,near,counts = detect(x)
    flow = [counts[k] for k in ('peaks','retained','opportunities','near','far')]
    assert flow==[449,282,44,4,13]
    print('PO-01 peaks retained pairs near far',*flow)
    result = []
    for key,expected in zip(sorted(near),EXPECTED,strict=True):
        r = near[key]
        h = history(pulses,r)
        assert all(len(seq)==4 for seq in h)
        a,b = [next(((p.t,p.lag) for p in pulses if p.path==k and p.t>key),None)
               for k in (r.a,r.b)]
        status = 'missing'
        if a and b and max(a[0],b[0])-key<=200000:
            assert min(a[0],b[0])-key>2500
            status = 'resolved' if abs(b[0]-a[0])>2500 else 'close'
        assert (key,r.phase,r.gap,r.last,r.actual,status,a,b)==expected
        delta = (b[0]-a[0],sum(b)-sum(a)) if a and b else (None,None)
        # The original causal filter output up to this inclusive tick is unchanged
        # by later sound. Replace every later sample on all six channels.
        stop = key+2500+1
        prefix = np.zeros_like(x)
        prefix[:,:stop] = x[:,:stop]
        before,short,_ = detect(prefix)
        del prefix
        assert history(before,short[key])==h
        assert short[key].phase==r.phase and short[key].gap==r.gap
        print('anchor status phase actual5 actual1 prefix',key,status,r.phase,*delta,'ok')
        result.append((key,h,r.phase))
    return result

def intervals(row):
    key,(a,b),phase = row
    d = b[-1][0]-a[-1][0]
    gaps = tuple(tuple(y[0]-x[0] for x,y in zip(path,path[1:])) for path in (a,b))
    ga,gb = gaps
    assert 1<=d<=median(ga) and phase==d+median(gb)-median(ga)
    return key,d,ga,gb


def fixed(rows):
    print('PO-02 anchor age medianA medianB minPhase maxPhase BfirstNear AfirstNear')
    for row in rows:
        key,d,ga,gb = intervals(row)
        ma,mb = median(ga),median(gb)
        lo,hi = 1+mb-ma,mb
        def count(left,right):
            return max(0,min(hi,right)-max(lo,left)+1)
        early = count(-10000,-1000)
        late = count(1000,10000)
        phases = [(mb-(ma-age)) for age in range(1,ma+1)]
        assert (lo,hi,early,late)==(min(phases),max(phases),
                                   sum(-10000<=p<=-1000 for p in phases),
                                   sum(1000<=p<=10000 for p in phases))
        print(key,d,ma,mb,lo,hi,early,late)

def variable(rows):
    print('PO-03 anchor mode low high includesZero BfirstNear')
    for row in rows:
        key,d,ga,gb = intervals(row)
        for free in (False,True):
            a0,a1 = max(1 if free else d,min(ga)),max(ga)
            b0,b1 = min(gb),max(gb)
            lo = (1 if free else d)+b0-a1
            hi = b1 if free else d+b1-a0
            assert a0<=a1
            values = [age+b-a for a,b in product((a0,a1),(b0,b1))
                      for age in ((1,a) if free else (d,))]
            assert (min(values),max(values))==(lo,hi)
            print(key,'free' if free else 'observed',lo,hi,
                  lo<=0<=hi,max(lo,-10000)<=min(hi,-1000))


def main(path,stage='3'):
    if not __debug__ or stage not in ('1','2','3'):
        raise ValueError('assertions required, stage 1, 2 or 3')
    rows = replay(Path(path))
    if stage in ('2','3'):
        fixed(rows)
    if stage=='3':
        variable(rows)


if __name__=='__main__':
    main(*sys.argv[1:])
