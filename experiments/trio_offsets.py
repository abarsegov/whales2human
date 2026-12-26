"""Coherent tag-clock sensitivity of T-3649. Run python -B trio_offsets.py FILE [stage]."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import struct
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from trio_offset_check import recount, count_box

SHA = '22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9'
CASES = '64d4ef28a436f4ef4b08ce06f376e548b13aab278e3234b0c2ec7e995df465b3'
GROUPS = [('199a','199b','199c'), ('182a','182b'), ('186a','186b'), ('241a','241b'),
          ('244a','245a'), ('255b','255c'), ('259a','259b')]
LIMIT = 5000
RADII = (0, 250, 499, 500, 1000, 2000, LIMIT)
PIVOT = ('199b','199c',7,153)


def load(path, metadata=None):
    # XDR layout from T-2648 and T-3649, primitive columns only.
    h = sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    if h.hexdigest() != SHA:
        raise ValueError('expected S2648R v1')
    start = 527381899
    with gzip.open(path) as f:
        f.seek(start)
        raw = f.read(531172005 - start)
    n = 53567

    def vector(pos, dtype):
        assert struct.unpack_from('>I', raw, pos-start+4)[0] == n
        return np.frombuffer(raw, dtype, n, pos-start+8).astype(np.dtype(dtype).newbyteorder('='))

    def strings(pos, size):
        pos -= start
        for _ in range(size):
            kind, length = struct.unpack_from('>Ii', raw, pos)
            pos += 8
            assert kind & 255 == 9 and -1 <= length < 65536
            yield raw[pos:pos+max(length, 0)]
            pos += max(length, 0)

    levels = raw.index(struct.pack('>II', 16, 44), 16+4*n, 527596981-start)
    tags = list(strings(start+levels+8, 44))
    assert struct.unpack_from('>II', raw, 528882689-start) == (16, n)
    labels = np.array(list(strings(528882689+8, n)))
    ids = vector(527381907, '>i4')
    time, gmt, length = [vector(i, '>f8') for i in (527596981,528025525,528454145)]
    out = {}
    for tag in sum(GROUPS, ()):
        idx, = [i for i, name in enumerate(tags, 1) if name.endswith(tag.encode())]
        m = ids == idx
        delta = gmt[m] - time[m]
        origin = np.median(delta)
        if metadata is not None:
            metadata[tag] = tags[idx-1].decode("ascii"), round(float(origin)*1_000_000)
        assert np.isfinite(delta).all() and max(abs(delta - origin)) <= 1
        t = np.rint((time[m]+origin)*1000).astype('int64').tolist()
        sc, rc = [], []
        for x, d, typ in zip(t, length[m], labels[m]):
            if typ == b'SC':
                sc.append(x)
            if typ == b'RC' and np.isfinite(d) and d > 0:
                rc.append((x, x + round(float(d)*1000)))
        runs = []
        for l, r in sorted(rc):
            if runs and l <= runs[-1][1]:
                runs[-1] = (runs[-1][0], max(runs[-1][1], r))
            else:
                runs.append((l,r))
        out[tag] = min(t), max(t), sorted(sc), runs
    return out


def directed(data, a, b):
    """Precompute all cue/run intersections possible over the relative shift range."""
    l, r, seq, _ = data[a]
    first, last, marks, runs = data[b]
    possible = []
    for i, t in enumerate(seq, 1):
        if (i > 1 and t-seq[i-2] <= 60000) or not l+60000 <= t <= r-15000:
            continue
        for j, (s, e) in enumerate(runs):
            low = max(first+60000, s+15000)-t
            high = min(last-15000, e-1)-t
            if max(low,-LIMIT) > min(high,LIMIT):
                continue
            # The control time is v+d on the B clock. The A veto and c+15s<t
            # therefore do not depend on d, the sender offset minus the receiver's.
            choices = []
            for k in reversed(range(j)):
                x, y = runs[k]
                v = x+t-s
                if v+15000 >= t or v < l+60000:
                    continue
                if bisect_left(seq,v-60000) != bisect_right(seq,v+15000):
                    continue
                lo, hi = max(low, first+60000-v), min(high, y-1-v)
                if max(lo,-LIMIT) <= min(hi,LIMIT):
                    choices.append((lo, hi, v, k+1, y-v-15000))
            possible.append((low, high, i, j+1, t, e-t-15000, choices))

    def candidates(d):
        result = []
        for low, high, rank, j, t, yes, controls in possible:
            if not low <= d <= high:
                continue
            # Keep even an unmatched first cue. It blocks later senders on this run.
            selected = (0,0)
            for lo, hi, v, k, earlier in controls:
                if lo <= d <= hi and bisect_left(marks,v+d-60000) == bisect_right(marks,v+d+15000):
                    selected = (k, int(d >= earlier))
                    break
            result.append((a,b,rank,j,t,int(d >= yes),*selected))
        return tuple(result)
    return candidates


def choose(candidates, shifts):
    by_run = defaultdict(list)
    for a,b,i,j,t,y,k,z in candidates:
        by_run[b,j].append((t+shifts[a], a,b,i,j,k,y,z))
    cases = []
    for values in by_run.values():
        values.sort()
        if len(values) > 1 and values[0][0] == values[1][0]:
            continue
        _,a,b,i,j,k,y,z = values[0]
        if k:
            cases.append((a,b,i,j,k,y,z))
    return sorted(cases)


def tally(rows):
    return len(rows), sum(r[-2] for r in rows), sum(r[-1] for r in rows)


def reference(data):
    nominal = []
    for shift, want in [(0,(54,17,12)), (-5000,(50,12,11)), (5000,(52,16,11))]:
        cases = []
        for tags in GROUPS:
            part = {k:data[k] for k in tags}
            zero = {k:0 for k in tags}
            options = sum((directed(part,a,b)(shift) for a in tags for b in tags if a!=b), ())
            rows = choose(options, zero)
            if shift == 0:
                assert rows == recount(part, zero)
                nominal.append(rows)
            cases.extend(rows)
        print('parent sender-only', shift, *tally(cases))
        assert tally(cases) == want
        if not shift:
            text = '\n'.join(sorted(' '.join(map(str,row)) for row in cases))
            assert sha256(text.encode('ascii')).hexdigest() == CASES
            print('all nominal case identities matched', CASES[:12])
    return nominal

def segments(part, a, b):
    # d = clock[b] - clock[a]. In a triple these two tags may compete
    # for the same third receiver. Isolate exact ties and both orders.
    ab, ba = directed(part,a,b), directed(part,b,a)
    split = set()
    if len(part) == 3:
        for t in part[a][2]:
            times = part[b][2]
            for v in times[bisect_left(times,t-LIMIT):bisect_right(times,t+LIMIT)]:
                split.update((t-v, t-v+1))
    start, prev = -LIMIT, None
    for d in range(-LIMIT, LIMIT+1):
        now = ab(-d) + ba(d)
        if prev is not None and (now != prev or d in split):
            yield start,d-1,prev
            start = d
        prev = now
    yield start,LIMIT,prev


def clip(box, radius):
    return tuple((max(-radius,l), min(radius,h)) for l,h in box)


def point(box, radius):
    bounds = clip(box, radius)
    if any(l > h for l,h in bounds):
        return None
    if len(bounds) == 1:
        return (0, bounds[0][0])
    (xl,xh),(yl,yh),(zl,zh) = bounds   # x=B-A, y=C-A, z=y-x
    x = max(xl,yl-zh)
    if x > min(xh,yh-zl):
        return None
    return (0, x, max(yl,x+zl))


def size(box, radius):
    bounds = clip(box, radius)
    if any(l > h for l,h in bounds):
        return 0
    if len(bounds) == 1:
        return bounds[0][1]-bounds[0][0]+1
    (xl,xh),(yl,yh),(zl,zh) = bounds

    def triangle(v):
        return v*(v+1)//2 if v > 0 else 0

    def ramp(p):
        return triangle(xh+p)-triangle(xl-1+p)

    def upto(q):
        return ramp(q-yl+1)-ramp(q-yh)

    count = upto(zh)-upto(zl-1)
    assert count == count_box(*bounds)
    return count


def partition(data, tags, baseline):
    part = {t:data[t] for t in tags}
    axes = [list(segments(part,a,b)) for a,b in combinations(tags,2)]
    records = []
    for parts in product(*axes):
        box = tuple(v[:2] for v in parts)
        if point(box,LIMIT) is None:
            assert size(box,LIMIT) == 0
            continue
        low, high = -1, LIMIT
        while high-low > 1:
            mid = (low+high)//2
            if point(box,mid) is None:
                low = mid
            else:
                high = mid
        offsets = point(box,high)
        assert max(offsets)-min(offsets) == high
        shift = dict(zip(tags,offsets))
        rows = choose(sum((s[2] for s in parts),()), shift)
        assert rows == recount(part,shift)
        records.append((high,offsets,box,tuple(rows)))
    records.sort()
    assert list(records[0][3]) == baseline
    print('partition', '/'.join(tags), 'segments', *(len(a) for a in axes),
          'feasible', len(records), 'distinct tables',len({r[-1] for r in records}))
    for r in RADII:
        total = sum(size(box,r) for _,_,box,_ in records)
        assert total == (2*r+1 if len(tags)==2 else 3*r*(r+1)+1)
    return records


def remove(rows):
    return tuple(v for v in rows if v[:4] != PIVOT)


def difference(rows):
    return sum(v[-2]-v[-1] for v in rows)


def witness(records, title, predicate):
    for r,offsets,_,rows in records:
        if predicate(rows):
            print(title,'R',r,'ms',offsets,'n/E/C',tally(rows),'without',tally(remove(rows)))
            base = set(records[0][-1])
            print(' -',sorted(base-set(rows)))
            print(' +',sorted(set(rows)-base))
            return
    print(title,'none through',LIMIT)


def trio(data, baseline):
    records = partition(data,GROUPS[0],baseline)
    print('199b SC7 ms before 199c RC153 ends',data['199c'][3][152][1]-data['199b'][2][6])
    print('R grid pivotPresent nMin nMax Dmin Dmax equal negative  nMin* nMax* Dmin* Dmax* equal* negative*')
    for r in RADII:
        active = [(size(box,r),rows) for first,_,box,rows in records if first<=r]
        assert all(s>0 for s,_ in active)
        stats = []
        for transform in (tuple,remove):
            ns, ds = Counter(),Counter()
            for count,rows in active:
                kept = transform(rows)
                ns[len(kept)] += count
                ds[difference(kept)] += count
            stats.extend([min(ns),max(ns),min(ds),max(ds),ds[0],
                          sum(v for k,v in ds.items() if k<0)])
        print(r,sum(s for s,_ in active),sum(s for s,v in active if remove(v)!=v),*stats)
    witness(records, 'changed', lambda v: list(v)!=baseline)
    witness(records, 'pivot lost', lambda v: v==remove(v))
    witness(records, 'tie', lambda v: difference(v)==0)
    witness(records, 'negative', lambda v: difference(v)<0)
    witness(records, 'tie*', lambda v: difference(remove(v))==0)
    witness(records, 'negative*', lambda v: difference(remove(v))<0)
    return records

def states(records, r):
    # A state needs only n and the signed count. Retain a reproducible witness.
    result = {}
    for first,offsets,_,rows in records:
        if first > r:
            break
        result.setdefault((len(rows),difference(rows)), offsets)
    return result


def combine(groups, radius):
    pool = {0: ()}
    # For each count of nonempty groups only the extreme sums can be optimal.
    mean = {0: [(Fraction(0),())]}
    for records in groups:
        options = states(records, radius)
        pool = {d+delta: w+(offsets,) for d,w in pool.items()
                for (_,delta),offsets in options.items()}
        opts = defaultdict(list)
        for count, pairs in mean.items():
            for subtotal,w in pairs:
                for (n,delta),offsets in options.items():
                    value = Fraction(delta,n) if n else Fraction(0)
                    opts[count+bool(n)].append((subtotal+value,w+(offsets,)))
        mean = {k:[min(v),max(v)] for k,v in opts.items()}
    means = [(v/count,w) for count,vals in mean.items() if count for v,w in vals]
    return pool,min(means),max(means),sorted(mean)


def verify(data, offsets, groups, radius):
    rows = []
    for tags,shift,records in zip(GROUPS,offsets,groups):
        assert max(shift)-min(shift) <= radius
        part = {t:data[t] for t in tags}
        table = recount(part,dict(zip(tags,shift)))
        expected, = [v for _,p,_,v in records if p==shift]
        assert tuple(table)==expected
        rows.append(table)
    pooled = sum(difference(t) for t in rows)
    contrasts = [Fraction(difference(t),len(t)) for t in rows if t]
    return pooled, sum(contrasts)/len(contrasts), [tally(t) for t in rows]


def all_groups(data, groups):
    print('by group: tags / nominal n,E,C / at each R: minD:maxD:nMin:nMax')
    print('bounds',*RADII)
    for tags,records in zip(GROUPS,groups):
        output = []
        for r in RADII:
            ns, ds = zip(*states(records,r))
            output.append(f'{min(ds)}:{max(ds)}:{min(ns)}:{max(ns)}')
        print('/'.join(tags),tally(records[0][-1]),*output)
    print('R pooledMin pooledMax equalGroupMinPct equalGroupMaxPct nonempty')
    for r in RADII:
        pool,lo,hi,nonempty = combine(groups,r)
        assert verify(data,pool[min(pool)],groups,r)[0] == min(pool)
        assert verify(data,pool[max(pool)],groups,r)[0] == max(pool)
        assert verify(data,lo[1],groups,r)[1] == lo[0]
        assert verify(data,hi[1],groups,r)[1] == hi[0]
        print(r,min(pool),max(pool),f'{float(100*lo[0]):.6f}',f'{float(100*hi[0]):.6f}',nonempty)
    thresholds = {
        'pooled tie': lambda pool,hi: pool.get(0),
        'pooled reversal': lambda pool,hi: pool[min(pool)] if min(pool)<0 else None,
        'equal positive': lambda pool,hi: hi[1] if hi[0]>0 else None,
        'equal >=10pp': lambda pool,hi: hi[1] if hi[0]>=Fraction(1,10) else None,
    }
    for r in sorted({first for rec in groups for first,_,_,_ in rec}):
        pool,_,hi,_ = combine(groups,r)
        for title,fn in list(thresholds.items()):
            offsets = fn(pool,hi)
            if offsets is None:
                continue
            d,avg,counts = verify(data,offsets,groups,r)
            assert max(max(v)-min(v) for v in offsets) == r
            print(title,'R',r,'D',d,'equal',avg,'ms',offsets)
            print(' n,E,C',counts)
            del thresholds[title]
    for title in thresholds:
        print(title,'none through',LIMIT)


def main(path, stage='all'):
    if not __debug__:
        raise RuntimeError('run with assertions enabled')
    data = load(path)
    nominal = reference(data)
    first = trio(data,nominal[0])
    if stage=='all':
        others = [partition(data,g,v) for g,v in zip(GROUPS[1:],nominal[1:])]
        all_groups(data,[first]+others)
    elif stage!='trio':
        raise ValueError('stage must be trio or all')


if __name__ == '__main__':
    main(*sys.argv[1:])
