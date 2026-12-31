"""When do exclusive subsets of the published tracks preserve both fits' inputs?"""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations,product
from statistics import median
import csv
import io
import math
import subprocess


PIN = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
DIGEST = {"rows":"134529f1f1df9711bf2cd8fa8b871118284511fdcd9ce45138f6bdfcdf9bd399",
          "clicks":"3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119"}


def table(name):
    b = subprocess.check_output(["git","show",PIN+":experiments/s09-3of4-pace-"+name+".tsv"])
    assert sha256(b).hexdigest()==DIGEST[name]
    yield from csv.DictReader(io.StringIO(b.decode("utf8")),delimiter="\t")


def segment(r):
    return (r["wave"],r["date"],r["file"],int(r["seg_start"]),r["ref"])


def ticks(s,scale=2000):
    q = F(s)*scale
    assert q.denominator==1
    return int(q)


def clicks():
    data = defaultdict(list)
    used = set()
    for r in table("clicks"):
        g = segment(r)
        ref = ticks(r["t_rel_s"])
        assert ref+2000*g[3]==ticks(r["t_abs_s"])
        assert (g,ref) not in used
        used.add((g,ref))
        delays = {k:ticks(r["tau_"+k+"_ms"],2) for k in "ABCD" if r["tau_"+k+"_ms"]}
        assert delays[g[4]]==0 and len(delays)==4-int(r["is_3of4"])
        if len(delays)==4:
            order = g[4]+"ABCD".replace(g[4],"")
            points = tuple(ref+delays[k] for k in order)
            assert min(points)>=0
            data[g,int(r["tid"])].append(points)
    return {k:sorted(v) for k,v in data.items()}


def vector(track):
    return tuple(int(2*median(x[k]-x[0] for x in track)) for k in range(1,4))


def options(rows):
    # Time axis is relative to the reference decision, all receivers included.
    for n in range(6,len(rows)+1):
        for z in combinations(rows,n):
            keys = {(k,t) for x in z for k,t in enumerate(x) if k}
            yield max(0,max(map(max,z))+1),keys,vector(z)


def grid(a,b,radius):
    initial = vector(a)+vector(b)
    result = Counter()
    aa,bb = list(options(a)),list(options(b))
    for ready,keys,av in aa:
        avoid = ({(k,t+dt) for k,t in keys for dt in range(-radius,radius+1)}
                 if radius is not None else set())
        for deadline,other,bv in bb:
            if not avoid.isdisjoint(other):
                continue
            shift = max(abs(x-y) for x,y in zip(initial,av+bv))
            result[max(ready,deadline),shift] += 1
    return result


def independent(a,b,radius):
    def twice(z):
        v = []
        for k in (1,2,3):
            values = sorted(x[k]-x[0] for x in z)
            v.append(values[2]+values[3] if len(z)==6 else 2*values[3])
        return v
    def subsets(z):
        return [z]+([] if len(z)==6 else [z[:i]+z[i+1:] for i in range(7)])
    out = Counter()
    blocked = {(x,y) for x in a for y in b if radius is not None and
               min(abs(t-u) for t,u in zip(x[1:],y[1:]))<=radius}
    for x,y in product(subsets(a),subsets(b)):
        if any(i in x and j in y for i,j in blocked):
            continue
        strict = max([0]+[v+1 for k in x+y for v in k])
        changed = max(abs(i-j) for i,j in zip(twice(x)+twice(y),twice(a)+twice(b)))
        out[strict,changed] += 1
    return out


def best(frontier,deadline):
    return min((d for t,d in frontier if deadline is None or t<=deadline),default=None)


def wait(frontier,preserve):
    return min((t for t,d in frontier if not preserve or d==0),default=None)


def fixtures():
    a = [(j,j+1,j+2,j+3) for j in range(-63,-2,10)]
    b = [(j,j-2,j-1,j-3) for j in range(-101,-40,10)]
    assert max(map(max,a))==0 and len(a)==len(b)==7
    assert best(grid(a,b,0),0)==0
    assert best(grid(a[1:],b,0),0) is None
    c = b[:-1]+[(b[-1][0],a[-1][1],b[-1][2],b[-1][3])]
    assert best(grid(a[1:],c[1:],0),None) is None
    assert best(grid(a,c,0),None)==0
    x = [(j,j+i,j+2,j+3) for i,j in enumerate(range(-63,-2,10))]
    assert best(grid(x,b,None),0)==1
    for s,t in ((a,b),(a,c),(a[1:],c[1:]),(x,b)):
        for radius in (None,0,6):
            assert grid(s,t,radius)==independent(s,t,radius)
    print("deadline and collision fixtures passed")


def cases():
    data = clicks()
    records = {}
    within = 0
    total = Counter()
    for r in table("rows"):
        if r["causal_verified"]!="1":
            continue
        g = segment(r)
        t = ticks(r["t0_rel"])
        assert t+g[3]*2000==ticks(r["t0_abs"])
        ids = tuple(int(r["tid_"+k]) for k in "ab")
        assert ids[0]!=ids[1]
        key = (g,t,*ids)
        assert key not in records
        def side(k):
            rows = [tuple(v-t for v in x) for x in data[g,k] if x[0]<t][-7:]
            assert len(rows) in (6,7)
            return rows
        a,b = map(side,ids)
        for z in (a,b):
            within += int(any(len({x[k] for x in z})<len(z) for k in range(1,4)))
        assert abs(math.dist(vector(a),vector(b))/4-float(r["sep_ms"]))<=.0001
        distance = min(abs(x[k]-y[k]) for x in a for y in b for k in range(1,4))
        frontiers = {}
        for k in (None,0,6):
            out = grid(a,b,k)
            assert out==independent(a,b,k)
            frontiers[k] = out
        last = max(map(max,a+b))
        records[key] = (g[1],last,distance,frontiers)
        total[g[1]] += 1
    assert total=={"2023-12-24":23,"2023-12-29":96,"2024-01-04":17,"2024-01-11":4}
    flags = [sum(r[2]<=k for r in records.values()) for k in (0,6)]
    assert flags==[4,15] and sum(r[1]<0 for r in records.values())==110
    assert sum(r[2]==0 and r[1]<0 for r in records.values())==3
    assert all(r[3][0] for r in records.values())
    print("decisions exact near within-track-sides",len(records),*flags,within)
    return records


def stats(rows,k,t):
    vals = [best(r[3][k],t) for r in rows]
    good = [v for v in vals if v is not None]
    return len(good),good.count(0),max(good,default=0)/4


def report(records):
    unique = {}
    for (g,t,i,j),v in records.items():
        key = (g,t,min(i,j),max(i,j))
        if key in unique:
            assert unique[key]==v
        unique[key] = v
    assert len(unique)==118
    print("columns: panel deadline_ms radius_ticks count exact_vector max_min_change_ms")
    for name,items in [("ordered",records),("unordered",unique)]:
        rows = list(items.values())
        for tick in (0,4000,8000,None):
            for k in (None,0,6):
                print(name,tick//2 if tick is not None else "unlimited",k,*stats(rows,k,tick))
        for preserve in (False,True):
            times = [wait(r[3][0],preserve) for r in rows]
            finite = [v for v in times if v is not None and v>0]
            print(name,"preserve",preserve,"no_wait never delayed min median max_ms",
                  times.count(0),times.count(None),len(finite),
                  *([min(finite)/2,median(finite)/2,max(finite)/2] if finite else []))
        for d in sorted({r[0] for r in rows}):
            day = [r for r in rows if r[0]==d]
            print(name,d,len(day),"count preserve max_min_change_ms",*stats(day,0,0))
        print(name,"affected partitions: n count preserve max_min_change_ms")
        for late,exact in product((False,True),repeat=2):
            group = [r for r in rows if (r[1]>=0)==late and (r[2]==0)==exact]
            print("late",late,"reuse",exact,len(group),*stats(group,0,0))
        print(name,"minimum change in ms: histogram",
              sorted(Counter(v/4 for r in rows if (v:=best(r[3][0],0)) is not None).items()))
    print("max original sample offset including guard ms",max(r[1] for r in records.values())/2)


if __name__=="__main__":
    fixtures()
    report(cases())
