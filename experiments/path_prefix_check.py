from collections import defaultdict, Counter
from decimal import Decimal as D, ROUND_FLOOR
from pathlib import Path
import csv, sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import path_strength as ps

src, *dirs = map(Path, sys.argv[1:])
orig, axes = ps.load(src, dirs)
whole = ps.reconstruct(orig, axes)
ps.check(whole)
marks = defaultdict(list)
with src.open(encoding='utf-8-sig', newline='') as f:
    for line, r in enumerate(csv.DictReader(f), 2):
        tag = r['Tag'][2:]
        if tag not in ps.PINS: continue
        n = int(r['nClicks'])
        if not 3 <= n <= 41: continue
        gaps = tuple(D(r['ICI'+str(i)]) for i in range(1,n))
        if min(gaps) <= 0: continue
        role = 1 if r['Focal']=='1.0' and r['Whale']=='1' else (-1 if r['Focal']=='0.0' and r['Whale'] not in ('1','') else 0)
        start = D(r['TsTo'])
        marks[tag].append((line,start,start+sum(gaps),gaps,role))

def tick(v): return int((v*10).to_integral_value(rounding=ROUND_FLOOR))
def graph(aa,bb,lag):
    aa = [x for x in aa if len(x[3])==4]
    bb = [x for x in bb if len(x[3])==4]
    pool = [(x,y) for x in aa for y in bb if all(abs(u-v)<=D('.002000000001') for u,v in zip(x[3],y[3]))]
    veto = {z[0] for x,y in pool if x[4]==y[4]==1 for z in (x,y)}
    timed = [(x,y) for x,y in pool if max(abs(x[1]-y[1]-lag),abs(x[2]-y[2]-lag)) <= D('.5')]
    degree = Counter(z[0] for p in timed for z in p)
    return [(x,y) for x,y in timed if x[4]*y[4]==-1 and all(degree[z[0]]==1 and z[0] not in veto for z in (x,y))]

results = []
for left,right,fl in ps.DAYS:
    lag = D(str(fl))
    for a,b,off in ((left,right,lag),(right,left,-lag)):
        last = -10000
        stats = Counter()
        for candidate in sorted((z for z in marks[b] if len(z[3])==4 and z[4]==-1), key=lambda z:(tick(z[2]+1),z[0])):
            t = tick(candidate[2]+1)
            issue = D(t)/10
            avail_a = [z for z in marks[a] if z[2] <= issue+off]
            avail_b = [z for z in marks[b] if z[2] <= issue]
            if not (any(z[4]==1 for z in avail_a) and any(z[4]==1 for z in avail_b)):
                stats['guard'] += 1
                continue
            pairs = [(x,y) for x,y in graph(avail_a,avail_b,off) if x[4]==1 and y[4]==-1]
            current = [p for p in pairs if p[1][0]==candidate[0]]
            if not current: continue
            stats['linked']+=1
            x,y = current[0]
            prev = [(u,v) for u,v in pairs if D(0)<=x[1]-u[2]<=D(60) and v[2]<=y[1]]
            if not prev:
                stats['no prior']+=1
                continue
            u,v = max(prev,key=lambda p:(p[0][2],p[0][0],p[1][0]))
            if t-last<50:
                stats['spacing']+=1
                continue
            last=t
            s=tick(x[2])
            assert D(s)/10 <= issue+off
            m=.25*ps.geometry(axes[a],s)+.75*ps.geometry(axes[b],t)
            yout=ps.geometry(axes[b],t+50)
            results.append((a[:3],a,b,x[0],y[0],u[0],v[0],sum(x[3])-sum(u[3]),m,yout))
        print('direction',a,b,dict(stats),'accepted',sum(r[1:3]==(a,b) for r in results))

old={(r.a,r.b,r.first,r.second):r for r in whole}
new={(r[1],r[2],r[3],r[4]):r for r in results}
print('accepted',len(new),'longer',sum(r[7]>0 for r in results))
print('removed',len(set(old)-set(new)))
print('added',len(set(new)-set(old)))
print('changed duration sign',sum((old[k].da>0)!=(new[k][7]>0) for k in old.keys() & new.keys()))
print('B1482 retained',any(r[4]==1482 for r in results))
for label, rows in [('whole',[(r.day,r.da,r.m,r.y) for r in whole]),('prefix',[(r[0],r[7],r[8],r[9]) for r in results])]:
    c=Counter(r[0] for r in rows)
    gains={d:sum(abs(y-m)-abs(y-(m+.2*(1-m)*(da>0))) for day,da,m,y in rows if day==d)/c[d] for d in sorted(c)}
    print(label,'day counts',dict(c),'gains',gains,'equal-day gain',sum(gains.values())/len(gains))
