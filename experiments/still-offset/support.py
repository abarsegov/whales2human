"""FL105. Exact shared movement support on the most influential day."""
from collections import Counter
from itertools import combinations,product
from math import floor,fsum
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from offsets import sources
from qualify import levels,within
from reselect import eligible,marks_and_offsets


def rebuild(tr,pool,x,cap):
    live = []
    for i,row in enumerate(pool):
        t = row.time+x
        if eligible(tr,t):
            z = tr.at(t)
            live.append((i,row.role,row.time,z,z-tr.at(t-30)))
    edges = []
    for a,b in product(live,repeat=2):
        if a[1]!=0 or b[1]!=1:
            continue
        dt,dz,db = [abs(a[i]-b[i]) for i in range(2,5)]
        cost = round(db*1e6),round(dz*1e6),round(dt*1000)
        if dt>=60 and dz<=20 and within(cost,cap):
            edges.append(((a[0],b[0]),cost))
    for (a,c),(b,d) in combinations(edges,2):
        if not within(tuple(u+v for u,v in zip(c,d)),cap):
            continue
        if min(abs(pool[i].time-pool[j].time) for i in a for j in b)>=60:
            yield a,b


def packing(sets):
    masks = [sum(1<<i for i in s) for s in sets]
    def rec(used,rest):
        return max([0]+[1+rec(used|m,rest[j+1:]) for j,m in enumerate(rest) if not m&used])
    return rec(0,masks)


def common(spans):
    # Intersect one selection at a time. Independently verify with an
    # endpoint sweep, counting each state once on every covered increment.
    current = None
    changes = Counter()
    for v in spans:
        assert all(a<b for a,b in v)
        assert all(b<=c for (_,b),(c,_) in zip(v,v[1:]))
        for a,b in v:
            changes[a] += 1
            changes[b] -= 1
        if current is None:
            current = list(v)
        elif current:
            current = [(max(a,c),min(b,d)) for a,b in current for c,d in v
                       if max(a,c)<min(b,d)]
    count = 0
    last = None
    runs = []
    for t,delta in sorted(changes.items()):
        if count==len(spans):
            if runs and runs[-1][1]==last:
                runs[-1] = runs[-1][0],t
            else:
                runs.append((last,t))
        count += delta
        assert 0<=count<=len(spans)
        last = t
    assert count==0
    assert sum(b-a for a,b in current)==sum(b-a for a,b in runs)
    assert all(any(c<=a<b<=d for c,d in runs) for a,b in current)
    return runs


def duration(runs,fs):
    return sum(b-a for a,b in runs)/fs


def movement(tr,runs):
    def at(i):
        return float(tr.z[i])
    val = fsum(at(b)-at(a) for a,b in runs)
    assert abs(val-fsum(at(i+1)-at(i) for a,b in runs for i in range(a,b)))<1e-9
    return val


def independent_pair(spans):
    # Only calculate where the intersection argument alone is insufficient.
    for s in sorted(set(spans)):
        if any(all(min(b,d)<=max(a,c) for a,b in s for c,d in t) for t in spans):
            return True
    return False


def run(args):
    _,tracks,raw,schedules,_ = sources(*args)
    tag = 'sw061b'
    tr = tracks[tag]
    pool,xs,nom = marks_and_offsets(tag,tr,raw)
    cap = levels(tr,schedules['parent'][tag],0.)[1]
    assert [sum(r.role==k for r in nom) for k in range(2)]==[35,9]
    by = [[i for i,r in enumerate(pool) if r.role==k] for k in (0,1)]
    paired,sets,states = set(),set(),set()
    lo0 = count = None
    for x in xs:
        pairs = set(rebuild(tr,pool,x,cap))
        paired.update(pairs)
        choices = {tuple(sorted(a+b)) for a,b in pairs}
        sets.update(choices)
        rows = set()
        for ids in choices:
            rows.add(tuple(tuple((*[floor(((pool[i].time+x)+d)*tr.fs) for d in (-30,0,30)],i)
                                 for i in ids if i in group) for group in by))
        states.update(rows)
        if x==0:
            count = len(pairs)
            nominal = rows
    def score(s):
        return fsum((1-2*k)*(float(tr.z[c])-2*float(tr.z[b])+float(tr.z[a]))/2
                    for k,g in enumerate(s) for a,b,c,_ in g)
    lo0 = min(map(score,nominal))
    lo,hi = min(map(score,states)),max(map(score,states))
    assert count==67 and abs(lo0-8.97935834)<1e-7
    assert len(paired)==86 and abs(lo-8.56155737)<1e-7
    print('Hz',tr.fs,'grid',len(xs),'nominal',count,'min %+.8f'%lo0)
    print('paired',len(paired),'sets',len(sets),'distinct indexed selections',len(states),
          'max row-disjoint',packing(sets))
    print('R %+.8f to %+.8f'%(lo,hi))
    for k in range(2):
        u = [set(v)&set(by[k]) for v in sets]
        print('role',k,'ever',len(set.union(*u)),'mandatory lines',
              sorted(pool[i].line for i in set.intersection(*u)))
    states = sorted(states)
    global_runs = {}
    signed = []
    for k,role in enumerate(('nonwearer','wearer','both')):
        views = [r[k] if k<2 else tuple(sorted(r[0]+r[1])) for r in states]
        central,final = [set.intersection(*[{row[h] for row in v} for v in views]) for h in (1,2)]
        print(role,'common central',len(central),'common final',len(final))
        for j,name in ((0,'full'),(1,'future')):
            spans = [tuple((r[j],r[2]) for r in v) for v in views]
            runs = common(spans)
            slots = [common([(v[i],) for v in spans]) for i in range(len(views[0]))]
            print(role,name,'runs',len(runs),'seconds %.6f'%duration(runs,tr.fs),
                  'by slot',*('%.6f'%duration(a,tr.fs) for a in slots))
            global_runs[k,j] = runs
            if j==1 and k<2:
                signed.append((1-2*k)*movement(tr,runs)/2)
                print(role,'future intervals in index units',runs,'contribution %+.8f'%signed[-1])
            if j==1 and k==2:
                print('two disjoint futures',False if runs else independent_pair(spans))
    shared = fsum(signed)
    print('signed mandatory future %+.8f residual %+.8f to %+.8f'%(shared,lo-shared,hi-shared))
    print('five-date minimum after subtraction %+.8f to %+.8f'%(.20475156-shared/5,.38006660-shared/5))
    print('nominal, full grid, intersection and telescoping checks passed')


if __name__=='__main__':
    run(sys.argv[1:])
