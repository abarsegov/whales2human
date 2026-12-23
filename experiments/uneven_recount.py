import argparse, csv, hashlib, itertools, math, bisect
from collections import defaultdict

TAGS = ['sw106a','sw114b','sw119a','sw061b','sw078a','sw085a','sw090a']
SHA = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
p = argparse.ArgumentParser(); p.add_argument('csv_path'); args = p.parse_args()
with open(args.csv_path, 'rb') as f: assert hashlib.sha256(f.read()).hexdigest() == SHA
recs = defaultdict(list)
with open(args.csv_path, newline='', encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        if row['REC'][:6] in TAGS: recs[row['REC']].append(row)
def role(r):
    try:
        x = float(r['Whale']); return int(x) if x > 0 and x.is_integer() else None
    except (ValueError, TypeError): return None
def opening(r):
    try:
        a,b = float(r['ICI1']),float(r['ICI2'])
        if int(r['nClicks']) < 3 or not (a > 0 and b > 0 and math.isfinite(a+b)): return None
        return abs(a-b)/(a+b)
    except (ValueError, TypeError): return None
def tm(r): return float(r['TsTo'])
def third(r): return tm(r)+float(r['ICI1'])+float(r['ICI2'])
scored=[]; decisions=0
for rec, rows in recs.items():
    rows.sort(key=tm)
    for i in range(len(rows)-2):
        x,y,z=rows[i:i+3]; tx,ty,tz=map(tm,(x,y,z)); b=role(x); a=role(z)
        if not b or role(y)!=b or not a or a==b or not (tx<ty<tz) or ty-tx>10 or tz-ty>10: continue
        if (i and tm(rows[i-1]) == tx) or (i+3<len(rows) and tm(rows[i+3])==tz): continue
        ux,uy,uz=map(opening,(x,y,z))
        if None in (ux,uy,uz) or not (third(x)<ty and third(y)<tz): continue
        if i+3<len(rows) and third(z)>=tm(rows[i+3]): continue
        decisions += 1
        j=i+3
        while j<len(rows) and tm(rows[j])-third(z)<=5:
            if role(rows[j])==b: break
            j+=1
        if j==len(rows) or tm(rows[j])-third(z)>5: continue
        if (j+1<len(rows) and tm(rows[j+1])==tm(rows[j])) or (j>0 and tm(rows[j-1])==tm(rows[j])): continue
        target=opening(rows[j])
        if target is None: continue
        scored.append((rec,tm(z),a,b,(ux+uy)/2,uz,target,uy))
counts={d:sum(r[0].startswith(d) for r in scored) for d in TAGS}
assert decisions==140 and len(scored)==90 and list(counts.values())==[3,1,1,51,7,16,11], (decisions,len(scored),counts)
obs=sum(abs(.75*r[4]+.25*r[5]-r[6])/counts[r[0][:6]] for r in scored)
hist=sum(abs(r[4]-r[6])/counts[r[0][:6]] for r in scored)/7
recent=sum(abs((.75*r[4]+.25*r[7])-r[6])/counts[r[0][:6]] for r in scored)/7
print('cohort',decisions,len(scored),*counts.values()); print('losses',*[f'{x:.8f}' for x in (hist,obs/7,recent)])
assert tuple(round(x,5) for x in (hist,obs/7,recent)) == (.02723,.02558,.02810)
def sums(vectors):
    out=[0.0]
    for v in vectors: out=[x+y for x in out for y in v]
    return out
def check(mode, expected):
    groups=defaultdict(list)
    for r in scored:
        key = r[0][:6] if mode=='date' else r[0] if mode=='record' else (r[0],r[2],r[3])
        groups[key].append(r)
    vectors=[]; movable=[]; varying=0; different=0
    for key, group in groups.items():
        group.sort(key=lambda r:(r[0],r[1])); n=len(group); weight=counts[group[0][0][:6]]
        v=[sum(abs(.75*r[4]+.25*group[(i+k)%n][5]-r[6])/weight for i,r in enumerate(group)) for k in range(n)]
        vectors.append(v)
        if n>=2:
            movable.extend(group)
            different+=sum(any(s[5]!=r[5] for s in group) for r in group)
        varying+=max(v)-min(v)>1e-12
    mean=sum(sum(v)/len(v) for v in vectors)
    vectors.sort(key=len,reverse=True); left=[]; right=[]; nl=nr=1
    for v in vectors:
        if nl<=nr: left.append(v); nl*=len(v)
        else: right.append(v); nr*=len(v)
    assert max(nl,nr)<=2000000, (nl,nr)
    aa=sums(left); bb=sorted(sums(right)); count=sum(bisect.bisect_right(bb,obs+1e-12-x) for x in aa); total=nl*nr
    support=(len(groups),varying,len(movable),len(set(r[0] for r in movable)),len(set(r[0][:6] for r in movable)),different)
    print(mode,'support',*support,'observed',f'{obs/7:.8f}','mean',f'{mean/7:.8f}','tail',count,total)
    assert (count,total)==expected
    expected_support={'date':(7,5,88,34,5,88),'record':(36,11,72,18,5,72),'roles':(59,11,46,11,4,46)}
    assert support==expected_support[mode]
    expected_mean={'date':.02922110,'record':.02833672,'roles':.02623942}
    assert abs(mean/7-expected_mean[mode])<.0000000051
for mode,exp in [('date',(1145,188496)),('record',(6066176,382205952)),('roles',(18864,3317760))]: check(mode,exp)
