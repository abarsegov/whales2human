import argparse, csv, hashlib, math, statistics
from collections import defaultdict, Counter

DAYS = ('sw106a','sw114b','sw119a','sw061b','sw078a','sw085a','sw090a')
EXPECTED = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
p = argparse.ArgumentParser(); p.add_argument('csv_path'); path = p.parse_args().csv_path
with open(path, 'rb') as f: assert hashlib.sha256(f.read()).hexdigest() == EXPECTED
records = defaultdict(list)
with open(path, newline='', encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['REC'][:6] in DAYS: records[r['REC']].append(r)
def role(r):
    try:
        n = float(r['Whale']); return int(n) if n > 0 and n.is_integer() else None
    except (ValueError, TypeError): return None
def val(r):
    try:
        a,b = float(r['ICI1']),float(r['ICI2'])
        if int(r['nClicks']) < 3 or not (a > 0 and b > 0 and math.isfinite(a+b)): return None
        return abs(a-b)/(a+b)
    except (ValueError, TypeError): return None
def start(r): return float(r['TsTo'])
def end3(r): return start(r)+float(r['ICI1'])+float(r['ICI2'])
decisions=[]; scored=[]
for rec, rows in records.items():
    rows.sort(key=start); counts=Counter(map(start,rows))
    for i in range(len(rows)-2):
        x,y,z=rows[i:i+3]; tx,ty,tz=map(start,(x,y,z)); b=role(x); a=role(z)
        if not b or role(y)!=b or not a or a==b or not (tx<ty<tz) or ty-tx>10 or tz-ty>10: continue
        if counts[tx]!=1 or counts[tz]!=1: continue
        ux,uy,uz=map(val,(x,y,z))
        if None in (ux,uy,uz) or not (end3(x)<ty and end3(y)<tz): continue
        if i+3<len(rows) and end3(z)>=start(rows[i+3]): continue
        prior=[r for r in rows if start(r)<tz and counts[start(r)]==1 and role(r)==a and val(r) is not None and end3(r)<tz]
        prior.sort(key=start)
        decisions.append((rec, bool(prior)))
        j=i+3
        while j<len(rows) and start(rows[j])-end3(z)<=5:
            if role(rows[j])==b: break
            j+=1
        if j==len(rows) or start(rows[j])-end3(z)>5 or counts[start(rows[j])]!=1: continue
        target=val(rows[j])
        if target is None: continue
        h=(ux+uy)/2
        latest=val(prior[-1]) if prior else None
        median=statistics.median(val(r) for r in prior) if prior else None
        preds=[.75*h+.25*uz,h,.75*h+.25*uy,.75*h+.25*latest if prior else h,.75*h+.25*median if prior else h]
        scored.append((rec[:6],bool(prior),[abs(v-target) for v in preds]))
print('sha256 verified', EXPECTED)
print('coverage',len(decisions),sum(p for _,p in decisions),len(scored),sum(p for _,p,_ in scored))
for day in DAYS:
    ds=[p for rec,p in decisions if rec.startswith(day)]; ss=[p for d,p,_ in scored if d==day]
    print('coverage',day,len(ds),sum(ds),len(ss),sum(ss))
assert (len(decisions),sum(p for _,p in decisions),len(scored),sum(p for _,p,_ in scored))==(140,110,90,75)
def report(name, subset):
    days=[d for d in DAYS if any(row[0]==d for row in subset)]
    daily={d:[statistics.mean(r[2][j] for r in subset if r[0]==d) for j in range(5)] for d in days}
    means=[statistics.mean(daily[d][j] for d in days) for j in range(5)]
    print('summary',name,len(subset),len(days),*(f'{x:.8f}' for x in means))
    for d in days: print('day',name,d,sum(r[0]==d for r in subset),*(f'{x:.8f}' for x in daily[d]))
    for d in sorted(days):
        rem=[k for k in days if k!=d]
        print('omit',name,d,*(f'{statistics.mean(daily[k][j]-daily[k][0] for k in rem):.8f}' for j in range(1,5)))
    for j,label in enumerate(('history','recentB','latestA','medianA'),1):
        wins=sum(r[2][0]<r[2][j] for r in subset); ties=sum(r[2][0]==r[2][j] for r in subset)
        print('comparison',name,label,'wins',wins,'ties',ties,'gain%',f'{100*(means[j]-means[0])/means[j]:.8f}')
report('primary',[r for r in scored if r[1]])
report('fallback',scored)
report('no-prior',[r for r in scored if not r[1]])
