"""RD-02. Replay with python -I opening_repair.py DATA_ROOT LEDGER_DIR."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import accumulate
from pathlib import Path
from statistics import fmean

if not __debug__:
    raise RuntimeError("Run with assertions")

root, ledger = map(Path,sys.argv[1:])
targets = {166:166,552:558,883:893,1194:1207,1206:1219}
bits = [(166,3),(552,3),(552,4),(883,2),(1194,2),(1194,3),(1206,2)]


def read(path,digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


s = dict(enumerate(read(root/'alternate/assayag.csv',
    '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),2))
alt = dict(enumerate(read(root/'S01/sperm-whale-dialogues.csv',
    '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'),2))
dep = read(ledger/'deployments.csv','17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304')
quality = dict(enumerate(read(ledger/'retag_context.csv',
    'dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda'),2))
days = {x['tag']:x['date'] for x in dep}
counts = Counter(x['Tag'] for x in s.values())
assert counts=={x['tag']:int(x['s19_marks']) for x in dep} and quality.keys()==s.keys()
chosen = {min((tag for tag in days if days[tag]==day),key=lambda tag:(-counts[tag],tag))
          for day in set(days.values())}


def vector(m):
    return [D(m['ICI'+str(k)] or '0') for k in range(1,min(41,int(m['nClicks'])))]


def opening(g):
    return math.fsum(math.log(float(v)) for v in g[:3])/3


def valid(i,g):
    m,q = s[i],quality[i]
    return (m['Focal']==('1.0' if role[i]==1 else '0.0')
            and q['motion']=='ok' and q['dual_credit']=='0'
            and len(g)<=40 and int(m['nClicks'])<=41 and min(g)>0
            and abs(sum(g)-D(m['Duration']))<=D('0.0001'))


calls = defaultdict(list)
t,end,role,day,score,ok,records = {},{},{},{},{},{},{}
for i,m in s.items():
    tag = m['Tag']
    assert quality[i]['tag']==tag and int(quality[i]['row'])==i and m['REC']
    if tag not in chosen:
        continue
    day[i] = days[tag]
    records[i] = day[i],tag,m['REC']
    calls[records[i]].append(i)
    t[i] = D(m['TsTo'])
    end[i] = t[i]+D(m['Duration'])
    role[i] = int(m['Whale'])
    g = vector(m)
    if len(g)>=3 and min(g[:3])>0:
        score[i] = opening(g)
        ok[i] = valid(i,g)

# For each target, look backwards through all acoustically usable starts
# before applying quality and overlap exclusions to the four specific rows.
cases = []
for label,lines in sorted(calls.items()):
    ties = Counter(t[i] for i in lines)
    previous = []
    for b in sorted(lines,key=lambda i:(t[i],i)):
        if b not in score:
            continue
        history = previous[::-1]
        previous.append(b)
        b0 = next((i for i in history if role[i]==role[b]),None)
        a = next((i for i in history if role[i]!=role[b]),None)
        if b0 is None or a is None:
            continue
        a0 = next((i for i in history if role[i]==role[a] and i!=a),None)
        if a0 is None:
            continue
        case = b,b0,a,a0
        if any(ties[t[i]]>1 or not ok[i] for i in case):
            continue
        if t[a]<end[b0] or t[b]-end[b0]>180 or t[b]-t[a]>120 or t[a]-end[a0]>180:
            continue
        ordered = sorted(case,key=t.get)
        if all(end[i]<=t[j] for i,j in zip(ordered,ordered[1:])):
            cases.append(case)


def losses(c,values,cue_only=False):
    b,b0,a,a0 = c
    actual = score if cue_only else values
    x = actual[b]-actual[b0]
    d = (values[a]-values[a0])/4
    return abs(x),abs(x-d),abs(x)-abs(x-d)


def touches(c):
    return any(i in targets for i in c)


assert len(cases)==len(set(c[0] for c in cases))==367
assert len(set(day[c[0]] for c in cases))==13 and len(set(records[c[0]] for c in cases))==54
assert len(set(i for c in cases for i in c))==861
base = {c:losses(c,score) for c in cases}
repeat,update,gain = map(math.fsum,zip(*base.values()))
print('cases',len(cases),'repeat/update/gain/total gain',
      *(round(x/len(cases),8) for x in [repeat,update,gain]),round(gain,8))
assert round(repeat/367,5)==.24658 and round(update/367,5)==.26623
assert abs(gain+7.21370)<1e-5
assert sorted(c[0] for c in cases if touches(c[2:]))==[167,169,554,885,1196,1207]
affected = [c for c in cases if touches(c)]
print('affected',len(affected),'slots B B0 A1 A0',*[sum(i in targets for i in col) for col in zip(*cases)])
for i in targets:
    print('row',i,'uses B B0 A1 A0',*[sum(x==i for x in col) for col in zip(*cases)])
assert all(day[i]=='2015-03-02' and ok[i] for i in targets)
outside = [c for c in cases if day[c[0]]!='2015-03-02']
assert len(outside)==159 and not any(map(touches,outside))
outside_gain = fmean(base[c][2] for c in outside)
print('other dates n and gain',len(outside),round(outside_gain,8))


def bound(c,cue_only):
    b,b0,a,a0 = c
    cue = touches((a,a0))
    other = touches((b,b0)) and not cue_only
    if cue and other:
        return math.inf
    if cue:
        return base[c][0]
    if other:
        return abs(score[a]-score[a0])/4
    return base[c][2]


bounds = {k:fmean(bound(c,k) for c in cases) for k in (False,True)}
print('both sides touched',sum(touches(c[:2]) and touches(c[2:]) for c in cases))
print('unconstrained ceiling joint / A only',*(round(bounds[k],9) for k in (False,True)))


def repair(mask,preserve):
    v = dict(score)
    for i,j in targets.items():
        g = vector(s[i])
        assert [p for p,tiny in enumerate(g,1) if tiny<=D('0.001')]==[p for line,p in bits if line==i]
        omissions = {p for bit,(line,p) in enumerate(bits) if line==i and mask&(1<<bit)}
        if preserve:
            times = [z for p,z in enumerate(accumulate(g,initial=D(0))) if p not in omissions]
            h = [y-x for x,y in zip(times,times[1:])]
            assert sum(h)==sum(g)
        else:
            h = [z for p,z in enumerate(g,1) if p not in omissions]
        assert len(h)>=3 and valid(i,h) and len(h)==len(g)-len(omissions)
        if mask==0:
            assert h==g
        if mask==127 and not preserve:
            assert h==vector(alt[j])
        v[i] = opening(h)
    return v


for preserve in [False,True]:
    by_mask = [repair(mask,preserve) for mask in range(128)]
    for cue_only in [False,True]:
        values = []
        for v in by_mask:
            repeat_u,update_u,gain_u = map(math.fsum,zip(*(losses(c,v,cue_only) for c in cases)))
            alt_total = gain + math.fsum(losses(c,v,cue_only)[2]-base[c][2] for c in affected)
            assert abs(alt_total-gain_u)<1e-11 and abs(repeat_u-update_u-gain_u)<1e-11
            assert fmean(losses(c,v,cue_only)[2] for c in outside)==outside_gain
            assert gain_u/367<=bounds[cue_only]+1e-13
            values.append(gain_u/367)
        assert len(values)==128 and values[0]==gain/367
        print('preserve time',preserve,'A only',cue_only)
        print('  keep / 166 / all omitted',*(round(values[i],9) for i in (0,1,127)))
        print('  min / max',round(min(values),9),round(max(values),9),
              '>=0',sum(x>=0 for x in values),'>=.02',sum(x>=.02 for x in values))
print('case, identity, eligibility, full-deletion, total, bound and held-date checks passed')
