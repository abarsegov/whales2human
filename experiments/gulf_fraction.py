"""GC-04. Python 3.12, standard library. Argument is local S429C clall.txt."""
from bisect import bisect_right
from collections import Counter,defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import pairwise,product
from statistics import median
import sys


def read(path):
    h = sha256()
    streams = [defaultdict(list),defaultdict(list)]
    with open(path,'rb') as f:
        for line in f:
            h.update(line)
            if b'sw03_165' not in line:
                continue
            _,s,name,z = line.split()
            idx = [b'"sw03_165a"',b'"sw03_165b"'].index(name)
            if s.lower()==b'na' or z.lower()==b'na':
                continue
            t,d = Decimal(s.decode()),Decimal(z.decode())
            if t.is_finite() and t>=0 and d.is_finite():
                streams[idx][t].append(d)
    assert h.hexdigest()=='266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
    # All bin membership and edge changes occur on the decimal grid. Doubling
    # its scale gives a representative strictly between adjacent grid points.
    digits = max(0,max(-t.as_tuple().exponent for r in streams for t in r))
    unit = 2*10**digits
    out = []
    for r in streams:
        xs = sorted(r)
        ticks = [int(t*unit) for t in xs]
        assert all(v%2==0 and v==t*unit for t,v in zip(xs,ticks))
        out.append((ticks,[median(r[t])>100 for t in xs]))
    return out,unit


def direct(stream,t):
    xs,deep = stream
    for end in (t,t-30*U,t-60*U):
        i = bisect_right(xs,end-30*U)
        j = bisect_right(xs,end)
        if j-i<10 or xs[i]>end-27*U or xs[j-1]<end-3*U:
            return False
        if not all(deep[i:j]) or any(y-x>5*U for x,y in pairwise(xs[i:j])):
            return False
    return True


def histories(stream):
    xs,deep = stream
    # Earliest acceptable first mark for a bin ending with mark j.
    low = []
    for j,x in enumerate(xs):
        if j==0 or x-xs[j-1]>5*U:
            first = j
        if not deep[j]:
            first = j+1
        low.append(first)
    # Sweep all changes. Membership starts at x, stops at x+30. The
    # last-mark test ceases just after x+3, the first-mark test starts at x+27.
    edges = sorted({v for x in xs for v in (x,x+3*U+1,x+27*U,x+30*U)})
    spans = []
    i = j = 0
    for t,b in pairwise(edges):
        while i<len(xs) and xs[i]<=t-30*U:
            i += 1
        while j<len(xs) and xs[j]<=t:
            j += 1
        if j-i<10 or i<low[j-1] or xs[i]>t-27*U or xs[j-1]<t-3*U:
            continue
        if spans and spans[-1][1]==t:
            spans[-1][1] = b
        else:
            spans.append([t,b])
    bins = defaultdict(list)
    for t,b in spans:
        for q in range(t//U,(b-1)//U+1):
            bins[q].append((max(0,t-q*U),min(U-1,b-1-q*U)))
    # Within each elapsed second q keep all permissible fractional parts.
    result = defaultdict(list)
    for q in sorted(bins):
        for triple in product(bins[q],bins.get(q-30,()),bins.get(q-60,())):
            lo = max(p[0] for p in triple)
            hi = min(p[1] for p in triple)
            if lo<=hi:
                result[q].append((lo,hi))
    for q,ranges in result.items():
        for lo,hi in ranges:
            assert direct(stream,q*U+lo) and direct(stream,q*U+hi)
    whole = {q for q in range(xs[-1]//U+5) if direct(stream,q*U)}
    assert whole=={q for q,v in result.items() if v[0][0]==0}
    print('stream marks, whole, projected, pieces, singleton tick',
          len(xs),len(whole),len(result),sum(map(len,result.values())),
          sum(a==b for v in result.values() for a,b in v))
    return result,whole


def groups(left,right):
    for p in range(30):
        xx = [x for x in left if x%30==p]
        yield xx,Counter(x-y for x in xx for y in right)


def masks(keys,ranges):
    # Test 0 and every interval start. Any other phase loses or retains
    # the same bits since the most recent start, so cannot do better.
    for phase in sorted({0}|{a for k in keys for a,b in ranges[k]}):
        yield phase,sum(1<<i for i,k in enumerate(keys)
                        if any(a<=phase<=b for a,b in ranges[k]))


def maximum(left,right,baseline):
    best = baseline-1
    bound = 0
    witness = None
    for xx,hist in groups(left,right):
        for delta,n in hist.most_common():
            bound = max(bound,n)
            if n<=best:
                break
            a = [x for x in xx if x-delta in right]
            b = [x-delta for x in a]
            assert len(a)==n
            for (u,f),(v,g) in product(masks(a,left),masks(b,right)):
                count = (f&g).bit_count()
                if count>best:
                    best = count
                    witness = [(x*U+u,y*U+v) for i,(x,y) in enumerate(zip(a,b)) if (f&g)>>i&1]
    assert witness and len(witness)==best
    assert len({x-y for x,y in witness})==1
    assert len({x%(30*U) for x,y in witness})==1
    assert all(direct(streams[0],x) and direct(streams[1],y) for x,y in witness)
    print('projected ceiling, exact maximum, match ceiling',bound,best,2*(best//2))
    print('witness in elapsed ticks',witness)
    print('support 30 possible by history count alone',2*(best//2)>=30)


if __name__=='__main__':
    streams,U = read(sys.argv[1])
    print('ticks per second',U)
    (a,x),(b,y) = map(histories,streams)
    whole = max(max(h.values(),default=0) for _,h in groups(x,y))
    print('whole second benchmark',len(x),len(y),whole)
    assert (len(x),len(y),whole)==(1582,1570,10)
    maximum(a,b,whole)
