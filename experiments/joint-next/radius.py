"""FL92. Exact onset and deadline events, including singletons and open cells."""
from collections import Counter, defaultdict
from dataclasses import replace
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from joining import data_for, interval, load_dataset, possible, show


def prepare(up,panel,data,variant):
    marks,recordings,links,shared = data
    boundaries = {D(0),up.GUARD}
    events = defaultdict(set)
    details = []
    for idx,c in enumerate(panel):
        anchor,ref,orig,kept,remove = data_for(up,c,data,variant!='relaxed')
        rows = orig if variant=='listed' else kept
        for m in rows:
            for delta,name in [(1,'issue'),(16,'deadline')]:
                switch = m.time-anchor.time-delta
                if abs(switch)<=up.GUARD:
                    boundaries.add(abs(switch))
                    events[idx,switch].add(name)
        details.append((rows,anchor,ref))
    radii = sorted(boundaries)
    probes = []
    for i,r in enumerate(radii):
        probes.append((r,True,r))
        if i+1 < len(radii):
            probes.append((r,False,(r+radii[i+1])/2))
    results = {}
    for _,_,radius in probes:
        for shift in {radius,-radius}:
            bucket = []
            for rows,a,ref in details:
                actual = possible(up,rows,a,ref,links,shared,shift)
                other = up.window(rows,replace(a,time=a.time+shift),ref,links,shared,D(0))
                assert actual==set(other['values'])
                bucket.append(actual)
            results[shift] = bucket
    for k,(rows,a,ref) in enumerate(details):
        # Verify the independent pointwise unions against the published outer rule.
        union = set().union(*(r[k] for r in results.values()))
        chk = up.window(rows,a,ref,links,shared,up.GUARD)
        assert union==set(chk['values'])
    return probes,events,results


def trace(variant,panel,data,grid,omit=()):
    probes,events,results = grid
    marks = data[0]
    pool = [i for i,c in enumerate(panel) if c['date'] not in omit]
    count = Counter(panel[i]['cue'] for i in pool)
    assert len(count)==2
    blocks = [defaultdict(list) for _ in range(3)]
    weights = {}
    for i in pool:
        c=panel[i]
        weights[i] = F(1 if c['cue']>0 else -1,count[c['cue']])
        ordered = marks[c['line']].tag,marks[c['alternate']].tag
        for target,key in zip(blocks,[i,ordered,0]):
            target[key].append(i)
    residual = -sum(weights[i]*F(panel[i]['p']) for i in pool)
    limits = [{} for _ in blocks]
    first = [None]*3
    base = None
    prev = None
    trigger = set()
    for left,closed,r in probes:
        before = dict(limits[0])
        for shift in sorted({r,-r}):
            values = results[shift]
            rows = {i:sorted(weights[i]*y for y in values[i]) for i in pool}
            for partition,track in zip(blocks,limits):
                for key,ids in partition.items():
                    lo = sum(rows[i][0] for i in ids)
                    hi = sum(rows[i][-1] for i in ids)
                    p,q = track.get(key,(lo,hi))
                    track[key] = min(lo,p),max(hi,q)
        ranges = [tuple(residual+sum(v[j] for v in track.values()) for j in (0,1))
                  for track in limits]
        if r==0:
            base = ranges[0]
            assert all(x==base for x in ranges)
        assert ranges[0][0]<=ranges[1][0]<=ranges[2][0]
        assert ranges[0][1]>=ranges[1][1]>=ranges[2][1]
        if prev:
            assert all(lo<=a<=b<=hi for (lo,hi),(a,b) in zip(ranges,prev))
        for j,(_,hi) in enumerate(ranges):
            if hi>=0 and first[j] is None:
                first[j] = ('>=' if closed else '>')+format(left*1000,'f')+'ms'
                if j==0 and r>0:
                    for i in pool:
                        if limits[0][i][1] > before[i][1]:
                            for sign in (-1,1):
                                if max(weights[i]*v for v in results[sign*r][i])==limits[0][i][1]:
                                    trigger.update(events[i,sign*left])
                    assert trigger
        prev = ranges
    # Separate recomputation of both extreme radii on the identical denominator.
    original = [dict(panel[i],zero=results[D(0)][i],
                     full=set().union(*(v[i] for v in results.values()))) for i in pool]
    assert interval(original,'zero')==base and interval(original,'full')==ranges[0]
    print(variant,'omit','+'.join(omit) or 'none',len(pool),'nominal',show(base))
    for i,kind in enumerate(('individual','tag pair','common')):
        if not omit or not i:
            print(kind,'first upper >= 0',first[i] or 'never','full',show(ranges[i]))
    print('first individual boundary',','.join(sorted(trigger)) or 'already at zero or never')
    return base,ranges[0]


if __name__=='__main__':
    up,panel,data = load_dataset(sys.argv[1:])
    for variant,upper in [('listed',27.68),('strict',8.64),('relaxed',1.75)]:
        grid = prepare(up,panel,data,variant)
        start,end = trace(variant,panel,data,grid)
        assert round(float(start[1]*100),2)==-1.70
        assert round(float(end[1]*100),2)==upper
        if variant=='strict':
            for omit in [('119',),('078',),('090',),('091',),('090','091')]:
                trace(variant,panel,data,grid,omit)
    print('all exact boundaries, open cells, upstream windows and nesting checks passed')
