"""WY-11. Same command arguments as WY-09."""
from collections import defaultdict
from dataclasses import replace
from math import log
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from outside_minute import load, catalogue, dataset, role, start, keep, table, infer, eligible, block, fmt


def compare(data):
    daily = defaultdict(list)
    minimum = len(data)
    for x in data:
        train = [r for r in data if eligible(x,r)]
        minimum = min(minimum,len(train))
        base = infer(x,train)[0][1]
        cell = [r for r in train if (x.own,x.fast,profile[x])==(r.own,r.fast,profile[r])]
        sub = [r for r in cell if r.cue==x.cue]
        def smooth(group,p):
            return (sum(t.target for t in group)+4*p)/(len(group)+4)
        q = smooth(cell,base)
        p = smooth(sub,q)
        daily[x.day].append(((q-x.target)**2,(p-x.target)**2,
                             -log(q if x.target else 1-q),-log(p if x.target else 1-p)))
    b,c,l,m = [mean(mean(r[i] for r in g) for g in daily.values()) for i in range(4)]
    return 1-c/b,minimum,b,c,l,m


def matched(x):
    return x.tag,x.own,x.fast,any(profile[x][:2])


def contrast(data):
    return mean(r.target for r in data if r.cue)-mean(r.target for r in data if not r.cue)


file,repo,csv,*paths = map(Path,sys.argv[1:])
rows,tracks = load(repo,csv,*paths)
data = dataset(rows,tracks,catalogue(file))
assert len(data)==126
future,past,profile = [],[],{}
for x in data:
    t = tracks[x.tag]
    if x.a-240<t.start:
        continue
    marks = [(start(r)-x.a,role(r)) for r in rows[x.tag] if keep(x.tag,r)]
    before = {who for delta,who in marks if -240<=delta<0}
    after = {who for delta,who in marks if 60<=delta<300}
    assert x.cue==any(0<=delta<60 and who=='outside' for delta,who in marks)
    u = replace(x,target=int('own' in after))
    profile[u] = ('own' in before,'outside' in before,bool(t.z[x.a+59]>=60))
    future.append(u)
    past.append(replace(x,target=int('own' in before)))
print('coverage excluded',len(data)-len(future))
for label,g in [('prior',past),('future',future)]:
    print(label,table(g),'difference',round(contrast(g),6),'prefix without wearer',table([r for r in g if not r.own]))
gain,n,b,c,l,m = compare(future)
dates = sorted({x.day for x in future})
deltas = [compare([x for x in future if x.day!=day])[0] for day in dates]
print('equal Brier and log',fmt([b,c,l,m]),'gain pct and deletion range',fmt([100*gain,100*min(deltas),100*max(deltas)]))
a = [x for x in future if x.cue]
z = [x for x in future if x.target]
counts = [len(future),len(a),len({x.day for x in a}),len(z),len({x.day for x in z}),n]
print('support rows exposed days outcomes days minimum training',counts)
enough = all(u>=v for u,v in zip(counts,[50,10,5,10,5,1]))
groups = defaultdict(list)
for x in a:
    controls = [r for r in future if not r.cue and matched(x)==matched(r)]
    if controls:
        groups[block(x.tag)].append(x.target-mean(r.target for r in controls))
means = [mean(g) for g in groups.values()]
print('matched exposed',sum(map(len,groups.values())),'blocks',len(means),'effects',fmt(means))
robust = len(means)>=5 and sum(means)>max(means)
print('direction',contrast(future)>contrast(past),'forecast',enough and gain>=.05 and l>m and min(deltas)>0,
      'matched',robust if len(means)>=5 else 'insufficient')
