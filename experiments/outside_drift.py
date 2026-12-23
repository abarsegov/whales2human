"""WY-15. Same arguments as WY-09."""
from collections import Counter
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
from statistics import mean,median
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from outside_minute import load,catalogue,dataset,keep,start,fmt
from outside_offsets import candidates


def fit(pairs):
    slopes = [(v-u)/(y-x) for (x,u),(y,v) in combinations(pairs,2) if y-x>=300]
    if len(pairs)<5 or not slopes:
        return None
    m = median(slopes)
    return m,median(u-m*x for x,u in pairs)


def stats(e):
    return median(e),mean(int(v<=D('.1')) for v in e)


file,repo,csv,*paths = map(Path,sys.argv[1:])
rows,tracks = load(repo,csv,*paths)
left,right = 'sw090a','sw090b'
held = [x.a for x in dataset(rows,tracks,catalogue(file)) if x.tag==left and x.cue]
assert len(held)==2
data = {id(r):r for t in [left,right] for r in rows[t] if keep(t,r)}
ids = [[id(r) for r in rows[t] if id(r) in data] for t in (left,right)]
pool = candidates(*ids,data,D('.002'))
counts = Counter(i for pair in pool for i in pair)
points = sorted((start(data[i]),v) for (i,j),v in pool.items() if counts[i]==counts[j]==1
                and all(not (a<=start(data[i])<a+300) for a in held))
groups = []
for x,u in points:
    if not groups or x-groups[-1][-1][0]>60:
        groups.append([])
    groups[-1].append((x,u))
print('support',len(points),'groups',len(groups),'sizes',list(map(len,groups)))
lines = [fit(points)]
losses = [[],[]]
for g in groups:
    train = [p for h in groups if h is not g for p in h]
    lines.append(fit(train))
    if lines[-1] is None:
        continue
    for store,(m,b) in zip(losses,[(D(0),median(z for t,z in train)),lines[-1]]):
        store.append([abs(z-m*t-b) for t,z in g])
ok = len(groups)>=3 and None not in lines
scores = []
for name,l in zip(['constant','trend'],losses):
    if l:
        pm,ph = stats([v for g in l for v in g])
        gm,gh = [mean(x) for x in zip(*map(stats,l))]
        print(name,'pooled median hit, mean group median hit',fmt([pm,ph,gm,gh]))
        scores.append((pm,ph,gm,gh))
if ok:
    pm,ph,gm,gh = scores[1]
    ok = (gm<=D('.8')*scores[0][2] and gm<scores[0][2] and pm<=D('.05')
          and ph>=.8 and gh>=.8 and gh>scores[0][3])
print('decision trend validated',ok)
if lines[0]:
    print('slope ppm',round(lines[0][0]*1000000,4))
    track = tracks[right]
    for i,a in enumerate(held,1):
        lo = [a+m*a+b-int(track.start) for m,b in filter(None,lines)]
        hi = [int(track.end)-(a+300+m*(a+300)+b) for m,b in filter(None,lines)]
        inside = [x>=0 and y>0 for x,y in zip(lo,hi)]
        verdict = 'unresolved' if None in lines or len(set(inside))!=1 else ('inside' if all(inside) else 'outside')
        print('window',i,verdict,'start and end margins full min max seconds',
              fmt([lo[0],min(lo),max(lo),hi[0],min(hi),max(hi)]))
