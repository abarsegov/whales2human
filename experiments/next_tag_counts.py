"""NG-02. Independent event enumeration and a conditional sensitivity benchmark."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from hashlib import file_digest
from itertools import combinations, permutations
import math
import sys

import numpy as np
from scipy.special import gammaln, logsumexp

SHA = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
GROUPS = [
    ('sw02_254', dict(a=11*3600+9*60+24, b=10*3600+28*60+51, c=10*3600+34*60+15)),
    ('sw14_119', dict(a=0, b=1870.17)),
    ('sw15_061', dict(b=0, c=3833.84)),
    ('sw15_078', dict(a=0, b=1224.22, c=2466.84)),
    ('sw15_078', dict(c=2466.84, d=3053.39)),
    ('sw15_090', dict(a=0, b=1449.72)),
    ('sw15_091', dict(a=0, b=2011.47)),
    ('sw18_140', dict(a=0, b=2093.46)),
    ('sw19_241', dict(a=0, b=4230)),
    ('sw21_215', dict(a=0, b=13570.05)),
]
EXPECTED = {
    "sw02_254": [83722,740,6997,62],
    "sw14_119": [30761,194,1323,8],
    "sw15_061": [33999,240,2238,21],
    "sw15_078": [70243,497,3801,25],
    "sw15_090": [41579,344,2715,20],
    "sw15_091": [34003,307,2499,23],
    "sw18_140": [47075,146,1401,5],
    "sw19_241": [86900,712,5970,47],
    "sw21_215": [23889,96,926,4],
}


def read(file):
    raw = {d+k:{} for d,g in GROUPS for k in g}
    with open(file,'rb') as f:
        assert file_digest(f,'sha256').hexdigest() == SHA
    with open(file) as f:
        next(f)
        for line in f:
            _, s, tag, z = line.split()
            values = raw.get(tag.strip('"'))
            if values is not None:
                values.setdefault(float(s), float(z) if z != 'NA' else math.nan)
    return raw


def clip(raw,d,g,k):
    tag = d+k
    v = raw[tag]
    def use(u):
        if u < 0 or (tag=='sw15_091a' and u < 6432):
            return False
        if tag=='sw15_078c':
            return u >= 16376 if 'd' in g else u <= 16316
        return d!='sw02_254' or u+g[k] >= 15*3600+20*60
    times = sorted(u for u in v if use(u))
    return [u+g[k] for u in times], [v[u] for u in times]


def recount(path):
    raw = read(path)
    counts = defaultdict(lambda: [0]*4)
    records = {}
    for d,g in GROUPS:
        lists = {k:clip(raw,d,g,k) for k in g}
        for source, target in permutations(g,2):
            a,za = lists[source]
            b,zb = lists[target]
            for i in range(11,len(b)-1):
                t = b[i]
                c = t-3
                if t-60 < b[0] or c-120 < a[0] or t+5 > b[-1] or t > a[-1]:
                    continue
                if not (.2 < t-b[i-1] <= 2 and b[i-11] > t-60 and
                        math.isfinite(zb[i]) and zb[i] >= 200):
                    continue
                for cut in [c-60,c]:
                    j = bisect_right(a,cut)-1
                    if (j < 11 or a[j-11] <= cut-60 or cut-a[j] > 30 or
                            not math.isfinite(za[j]) or za[j] < 200):
                        break
                else:
                    cue = c-a[j] >= 5
                    event = bisect_left(b,t+5,lo=i+1)==i+1
                    assert event == (b[i+1]-t >= 5)
                    row = counts[d]
                    for h,r in enumerate([1,event,cue,event and cue]):
                        row[h] += int(r)
                    key = (d,d+target,t)
                    if key in records:
                        old,origin,other,source_id = records[key]
                        assert event == old and g[target] == origin and source_id != d+source
                        records[key] = (event, origin, cue or other, None)
                    else:
                        records[key] = (event, g[target], cue, d+source)
    assert dict(counts)==EXPECTED, counts
    print('directed counts and labels verified on all nine dates')
    return records


def counts_for(records, single, width):
    groups = defaultdict(lambda:[0,0,0])
    joint = 0
    for (d,tag,t),(y,_,x,only) in records.items():
        if single and only is None:
            continue
        z = groups[(d,tag,math.floor(t/width) if width else 0)]
        z[0] += 1
        z[1] += x
        z[2] += y
        joint += x and y
    return groups,joint


def choose(n,i):
    return gammaln(n+1)-gammaln(i+1)-gammaln(n-i+1)


def mass(n,c,m,theta=1.):
    lo,hi = max(0,c+m-n),min(c,m)
    if lo == hi:
        return lo,np.ones(1)
    k = np.arange(lo,hi+1)
    logp = choose(c,k)+choose(n-c,m-k)+k*math.log(theta)
    return lo,np.exp(logp-logsumexp(logp))


def product(parts):
    off = sum(a for a,p in parts)
    polys = [p for a,p in parts if len(p)>1]
    if not polys:
        return off,np.ones(1)
    while len(polys)>1:
        polys = [np.convolve(x,y) for x,y in zip(polys[::2],polys[1::2])] + (
            polys[-1:] if len(polys)%2 else [])
    assert abs(polys[0].sum()-1) < 1e-6
    return off,polys[0]/polys[0].sum()


def verify():
    for n in range(1,9):
        for c in range(n+1):
            for m in range(n+1):
                for theta in (1,1.5,2):
                    off,p = mass(n,c,m,theta)
                    exact = np.zeros_like(p)
                    for subset in combinations(range(n),m):
                        k = sum(i<c for i in subset)
                        exact[k-off] += theta**k
                    np.testing.assert_allclose(p,exact/exact.sum(),atol=1e-12)


def signs(parts, means, merge):
    vals = []
    groups = defaultdict(list)
    for d in parts:
        key = 'sw15_090' if merge and d=='sw15_091' else d
        groups[key].append(d)
    for keys in groups.values():
        off,p = product([parts[d] for d in keys])
        mark = math.floor(sum(means[d] for d in keys)+1e-10)+1
        q = np.clip(p[max(0,mark-off):].sum(),0,1)
        vals.append((0,np.array([1-q,q])))
    return product(vals)[1][math.ceil(2*len(vals)/3):].sum()


def benchmark(records,single,width):
    g,joint = counts_for(records,single,width)
    strata = defaultdict(list)
    means = defaultdict(float)
    var = 0.
    for (d,tag,w),(n,c,m) in g.items():
        strata[d].append((n,c,m))
        means[d] += m*c/n
        if n>1:
            var += m*c*(n-c)*(n-m)/(n*n*(n-1))
    def per_date(theta):
        return {d:product([mass(*z,theta) for z in cells]) for d,cells in strata.items()}
    null = per_date(1)
    off,p = product(list(null.values()))
    u = np.arange(len(p))
    mu = sum(means.values())
    assert abs(p@(off+u)-mu) < 1e-6 and abs(p@(off+u-mu)**2-var) < 1e-6
    upper = np.r_[np.cumsum(p[::-1])[::-1],0.]
    first = np.flatnonzero(upper<=.05)[0]
    print('one A' if single else 'any A', 'band',width,'strata',len(g),
          'variable',sum(0<c<n and 0<m<n for n,c,m in g.values()))
    n,c,m = np.sum(list(g.values()),axis=0)
    print('clicks warnings gaps joint',n,c,m,joint,'expected %.4f excess %.4f' % (mu,joint-mu))
    print('sd %.4f threshold %d size %.6f' % (np.sqrt(var),first+off,upper[first]))
    # Tilt the null polynomial by theta. Normalize by the product of the
    # stratum partition functions, avoiding any need for the remote right tail.
    pieces = [mass(*z)[1] for values in strata.values() for z in values
              if 0 < z[1] < z[0] and 0 < z[2] < z[0]]
    weights = np.concatenate(pieces)
    at = np.cumsum([0]+[len(v) for v in pieces[:-1]])
    k = np.concatenate([np.arange(len(v)) for v in pieces])
    with np.errstate(divide='ignore'):
        logw = np.log(weights)
        logp = np.log(p[:first])
    def power(theta):
        x = math.log(theta)
        val = logw+k*x
        maxima = np.maximum.reduceat(val,at)
        centered = val - np.repeat(maxima,np.diff(np.r_[at,len(k)]))
        norm = np.sum(maxima+np.log(np.add.reduceat(np.exp(centered),at)))
        return -np.expm1(logsumexp(logp+u[:first]*x)-norm)
    for ratio in (1.,1.1,1.25,1.5,2.,4.):
        parts = per_date(ratio)
        origin, check = product(list(parts.values()))
        q = power(ratio)
        assert off==origin and abs(q-check[first:].sum()) < 1e-7
        extra = ''
        if ratio in (1.,1.25,1.5):
            extra = ' signs 9/8 %.5f %.5f' % (signs(parts,means,False),signs(parts,means,True))
        print('theta %.2f power %.6f%s' % (ratio,q,extra))
    lo,hi = 1.,4.
    if power(hi) < .8:
        print('80 percent threshold above 4')
        return math.inf
    for _ in range(26):
        mid = (lo+hi)/2
        if power(mid) >= .8:
            hi = mid
        else:
            lo = mid
    print('80 percent theta %.6f' % hi)
    return hi


def main(path):
    if not __debug__:
        raise RuntimeError('assertions required')
    verify()
    records = recount(path)
    for duplicate in (False,True):
        group = [(1,x,y,x and y) for y,_,x,only in records.values() if (only is None)==duplicate]
        print('two eligible A' if duplicate else 'one eligible A','n cue gap joint',*np.sum(group,axis=0))
    for single in [False, True]:
        a,b,c = [benchmark(records,single,width) for width in [0,600,60]]
        if math.isfinite(a) and a>1:
            ratio = math.log(min(4,c))/math.log(a)
            print('log threshold ratio', 'exact' if math.isfinite(c) else 'lower bound',
                  '%.6f' % ratio,'at least 10% rise',bool(ratio>=1.1))
        else:
            print('no comparison possible')
    print('exhaustive tiny counts, moments and direct tilted convolutions passed')


if __name__ == '__main__':
    main(sys.argv[1])
