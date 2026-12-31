"""FL129. Exact hunt coverage and transfer over non-overlapping minute schedules."""
from bisect import bisect_left,bisect_right
from collections import defaultdict
from functools import lru_cache
from itertools import product
from math import prod,fsum
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import direct
import holdout


def schedules(events):
    # A row is (time, sender direction, ordinal, side contrast, phase contrast).
    events = sorted(events)
    n = len(events)
    direction = {k:1<<i for i,k in enumerate(sorted({r[1] for r in events}))}
    need = sum(direction.values())
    times = [e[0] for e in events]
    ends = [t+60 for t in times]
    prefix = [{0:(0,1)}]
    for j,(_,d,*_) in enumerate(events):
        current = prefix[-1].copy()
        for mask,(size,count) in prefix[bisect_right(ends,times[j],0,j)].items():
            bit = mask|direction[d]
            best,ways = current.get(bit,(-1,0))
            if size+1>=best:
                current[bit] = size+1,count+(ways if size+1==best else 0)
        prefix.append(current)

    @lru_cache(None)
    def suffix(j,missing):
        if j==n:
            return (-n-1,0) if missing else (0,1)
        a,u = suffix(j+1,missing)
        k = next((i for i in range(j+1,n) if times[i]>=times[j]+60),n)
        b,v = suffix(k,missing&~direction[events[j][1]])
        return max(a,b+1),(u if a>=b+1 else 0)+(v if b+1>=a else 0)

    unrestricted = max(s for s,_ in prefix[-1].values())
    assert suffix(0,0)==(unrestricted,sum(w for s,w in prefix[-1].values() if s==unrestricted))
    if need not in prefix[-1]:
        assert suffix(0,need)[1]==0
        return unrestricted,0,0,[]
    top,count = prefix[-1][need]
    assert suffix(0,need)==(top,count)
    if count>200000:
        return unrestricted,top,count,[]

    def emit(j,missing):
        if j==n:
            assert not missing
            yield ()
            return
        size = suffix(j,missing)[0]
        if suffix(j+1,missing)[0]==size:
            yield from emit(j+1,missing)
        k = bisect_left(times,ends[j])
        other = missing&~direction[events[j][1]]
        if suffix(k,other)[0]+1==size:
            for rest in emit(k,other):
                yield (j,)+rest

    saved = list(emit(0,need))
    assert count==len(saved)==len(set(saved))
    result = []
    for indices in saved:
        assert len(indices)==top
        assert all(times[k]>=ends[j] for j,k in zip(indices,indices[1:]))
        chosen = [events[j] for j in indices]
        assert {v[1] for v in chosen}==set(direction)
        result.append({d:tuple(mean(v[index] for v in chosen if v[1]==d) for index in (3,4))
                       for d in direction})
    return unrestricted,top,count,result


def split(options):
    # Retain one joint reference outcome per distinct local sum.
    left,right = [],[]
    for k,v in sorted(options.items(),key=lambda item:-len(item[1])):
        if prod(len(x) for _,x in left)>prod(len(x) for _,x in right):
            left,right = right,left
        left.append((k,v))
    def combine(group):
        assert prod(len(x) for _,x in group)<=2000000
        return sorted((fsum(t),j) for j,t in enumerate(product(*(x for k,x in group))))
    return left,right,combine(left),combine(right)


def choices(group,index):
    out = {}
    for k,opts in reversed(group):
        index,j = divmod(index,len(opts))
        out[k] = j
    assert not index
    return out


def near_sums(options,targets):
    l,r,a,b = split(options)
    if len(a)>len(b):
        l,r,a,b = r,l,b,a
    values = [v for v,_ in b]
    for target in targets:
        sides = []
        for x,i in a:
            j = bisect_left(values,target-x)
            for k in (j-1,j):
                if 0<=k<len(b):
                    sides.append((x+b[k][0],i,b[k][1]))
        for z in (max((v for v in sides if v[0]<=target),default=None),
                  min((v for v in sides if v[0]>=target),default=None)):
            if z is not None:
                v,i,j = z
                yield v,{**choices(l,i),**choices(r,j)}

def gain_bounds(test,train):
    # test[hunt] holds the attainable means for this one direction.
    lo = {k:min(v) for k,v in test.items()}
    hi = {k:max(v) for k,v in test.items()}
    knots = {float('-inf'),float('inf'),0.,*lo.values(),*hi.values()}
    extrema = []
    for p,indices in near_sums(train,knots):
        check = fsum(train[j][i] for j,i in indices.items())
        assert abs(check-p)<1e-9
        for side in (lo,hi):
            score = mean(abs(h)-abs(h-p) for h in side.values())
            extrema.append((score,p,indices,side))
    return min(extrema,key=lambda v:v[0]),max(extrema,key=lambda v:v[0])


def fixture():
    data = [(i,'a',j,h,h) for j,(i,h) in enumerate([(0,1),(0,2),(60,-1),(63,1)])]
    data.append((130,'b',5,0.,0.))
    assert schedules(data)[:3]==(3,3,4)
    assert schedules([(0,'a',0,0,0),(0,'b',0,0,0)])[:3]==(1,0,0)
    for start in (-4.,0.,6.):
        a = {0:[-3.,1.1,2.],1:[-1.,1.3],2:[2.8,4.5]}
        b = {0:[-2.8+start,4.1+start],1:[-2.,2.5],2:[-1.3,2.2,3.]}
        vals = []
        for e in product(*a.values()):
            for f in product(*b.values()):
                vals.append(mean(abs(v)-abs(v-sum(f)) for v in e))
        low,high = gain_bounds(a,b)
        assert abs(low[0]-min(vals))<1e-9 and abs(high[0]-max(vals))<1e-9


def collect(pairs):
    pools = defaultdict(list)
    for name in direct.SELECT:
        a,b,p = pairs[name]
        weights,_ = holdout.fit(b,p.g)
        ids,side = direct.effects(a,b,p,weights)
        others,phase = direct.effects(a,b,p,weights,True)
        assert list(ids)==list(others)
        for j,row in enumerate(p.at):
            k = (name[:3],name[-1],int(ids[j]))
            pools[k].append((float(p.g[row]),name,j,float(side[j,0]),float(phase[j,0])))
    assert sum(map(len,pools.values()))==184
    for k,events in pools.items():
        for j,others in pools.items():
            if j[:2]==k[:2] and j[2]>k[2]:
                assert max(r[0] for r in events)+60<=min(r[0] for r in others)
    return pools


def optimum(pool,name,index):
    own,donor = [{k:row for k,row in pool.items() if (k[0]==name[:3])==same}
                 for same in (True,False)]
    tests = {k:[item[name][index] for item in rows] for k,rows in own.items() if name in rows[0]}
    other = [n for n in direct.SELECT if n[:3]!=name[:3]]
    nh = {d:sum(d in rows[0] for rows in donor.values()) for d in other}
    # All directions from one hunt use the very same schedule.
    choices = {k:[fsum(item[d][index]/nh[d] for d in item)/len(other) for item in rows]
               for k,rows in donor.items()}
    results = gain_bounds(tests,choices)
    for gain,forecast,selected,means in results:
        source = [donor[k][j] for k,j in selected.items()]
        train = mean(mean(item[d][index] for item in source if d in item) for d in other)
        assert abs(train-forecast)<1e-9
        targets = [own[k][tests[k].index(v)][name][index] for k,v in means.items()]
        assert abs(mean(map(abs,targets))-mean(abs(h-train) for h in targets)-gain)<1e-9
    print(name,'calibration range',*('%.7f'%fsum(fn(z) for z in choices.values()) for fn in (min,max)),
          'attained gain limits and corresponding predictions',
          *('%.7f'%v for row in results for v in row[:2]))
    return results[0][0]>0


def main(path):
    fixture()
    src,pairs = direct.load(Path(path))
    pools = collect(pairs)
    panels = {}
    for date in ['140','253']:
        allcases = unrestricted = size = 0
        count = 1
        for k,events in sorted(pools.items()):
            if k[0]!=date:
                continue
            u,n,c,solutions = schedules(events)
            print('date and receiver hunt',date,k[2],'cases unconstrained covered schedules',
                  len(events),u,n,c)
            allcases += len(events)
            unrestricted += u
            size += n
            count *= c
            panels[k] = solutions
        print('total',date,allcases,unrestricted,size,count)
        if date=='140':
            assert unrestricted==72
    if not all(panels.values()):
        print('stop, coverage impossible or local cap. Absolute gain cannot exceed the maximum',
              'absolute training contrast, bounded in metres by',
              *('%.5f'%max(abs(z[i]) for rows in pools.values() for z in rows) for i in (3,4)))
        return
    for k in range(2):
        print('original side' if k==0 else 'phase at origin zero')
        outcomes = [optimum(panels,name,k) for name in direct.SELECT]
        print('every selected direction wins throughout',all(outcomes))
    print('exhaustive signed fixtures, count recursions, schedule coverage and gain witnesses verified')


if __name__=='__main__':
    main(sys.argv[1])
