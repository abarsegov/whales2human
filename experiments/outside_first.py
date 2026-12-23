"""WY-04 | python -IB outside_first.py CHECKOUT S19A_CSV S06_DIR [...]"""
from collections import Counter,defaultdict
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from outside_descent import deep,load,role
from outside_native import keep

ARMS = ['own','outside']
LABELS = ['outside','own','overlap','missing','tie']


def disputed(rows):
    # Reconstruct the PR's offset criterion on the same-day wearer sequences.
    marks = {t:[r for r in calls if r['Focal']=='1.0'] for t,calls in rows.items()}
    def gaps(r):
        return [float(r[f'ICI{i}'] or 0) for i in range(1,13)]
    flags = set()
    for a,b in combinations(sorted(marks),2):
        if a[2:5]!=b[2:5] or not marks[a] or not marks[b]:
            continue
        x,y = marks[a],marks[b]
        v = np.array([gaps(r) for r in x])[:,None,:]
        w = np.array([gaps(r) for r in y])[None,:,:]
        ii,jj = np.where(np.max(abs(v-w),axis=2)<.003)
        matches = [(i,j,float(y[j]['TsTo'])-float(x[i]['TsTo'])) for i,j in zip(ii,jj)
                   if int(x[i]['nClicks'])==int(y[j]['nClicks'])]
        offsets = np.array([r[2] for r in matches])
        if len(offsets)<3:
            continue
        best = max(offsets,key=lambda d:int(np.sum(abs(d-offsets)<3)))
        selected = [(i,j) for i,j,off in matches if abs(off-best)<3]
        if len(selected)>=3:
            for i,j in selected:
                flags.update([id(x[i]),id(y[j])])
    return flags


def start(r):
    return D(r['TsTo'])


def end(r):
    if int(r['nClicks'])!=5:
        return None
    gaps = [D(r[f'ICI{i}'] or 0) for i in range(1,5)]
    duration = D(r['Duration'])
    if min(gaps)>0 and duration>0 and abs(sum(gaps)-duration)<=D('.002'):
        return start(r)+max(duration,sum(gaps))


def firsts(events,a):
    got = {}
    ties = set()
    for r in events:
        if start(r)<a:
            continue
        if start(r)>=a+300:
            break
        who = role(r)
        if who not in got:
            got[who] = r
        elif start(r)==start(got[who]):
            ties.add(who)
    # Check the chronological scan against separate minimum searches per role.
    for who in ARMS:
        times = [start(r) for r in events if role(r)==who and a<=start(r)<a+300]
        if not times:
            assert who not in got
        else:
            assert start(got[who])==min(times) and (who in ties)==(times.count(min(times))>1)
    if len(got)<2:
        return next(iter(got),'neither')+'-only',None
    if ties:
        return 'tie',None
    if any(end(r) is None for r in got.values()):
        return 'missing',None
    for who,second in [ARMS,ARMS[::-1]]:
        delay = start(got[second])-end(got[who])
        if delay>0:
            return who,(0 if delay<=5 else 1 if delay<=30 else 2)
    return 'overlap',None


def counts(strata,keep_labels):
    return [sum(n for (label,lag),n in strata.items() if label==k) for k in keep_labels]


def audit(rows,tracks,windows,name,drop=None,strict=False):
    totals = Counter()
    days = defaultdict(set)
    both = defaultdict(set)
    for tag,tt in tracks.items():
        calls = [r for r in rows[tag] if r['guy_coda_type']=='5R1' and role(r) in ARMS
                 and (drop is None or id(r) not in drop)]
        calls.sort(key=start)
        bucket = Counter()
        for a in windows[tag]:
            label,lag = firsts(calls,a)
            prior = any(a-300<=start(r)<a for r in calls)
            full = (a-300>=tt.start and a+300<=tt.end and np.isfinite(tt.z[a-300:a+300]).all())
            shared = any(0<abs(b-a)<300 for b in windows[tag])
            if strict and (not full or prior or shared):
                continue
            if name=='primary':
                if label in LABELS:
                    print('joint',tt.day,tag,label,lag,'prior',int(prior),'incomplete',int(not full),'shared',int(shared))
                    both['prior' if prior else 'fresh'].add((tag,a))
                    if not full:
                        both['incomplete'].add((tag,a))
                    if shared:
                        both['shared'].add((tag,a))
                days[tt.day].add(tag)
            bucket[label,lag] += 1
        totals.update(bucket)
        print('tag',name,tt.day,tag,sum(bucket.values()),
              *counts(bucket,['own-only','outside-only',*LABELS]))
    joint = sum(counts(totals,LABELS))
    own,other = counts(totals,['own-only','outside-only'])
    n = sum(totals.values())
    print('summary',name,'n own outside both',n,own+joint,other+joint,joint,
          'joint classes',counts(totals,LABELS))
    for who in ARMS:
        print('summary',name,who,'lead bands',[totals[who,k] for k in range(3)])
    if name=='primary':
        assert (n,own+joint,other+joint,joint)==(146,24,18,11)
        print('support joint prior incomplete shared',*(len(both[key]) for key in ['prior','incomplete','shared']))
        print('support dates multiple tags',sorted(d for d,v in days.items() if len(v)>1))
    possible = totals['outside',0]+totals['outside',1]+sum(counts(totals,['missing','tie']))
    print('decision',name,'possible outside first within 30',possible,'of',joint,
          'meets half' if joint and possible*2>=joint else 'no majority lead')


def run(*args):
    original,tracks = load(*args)
    rows = {tag:[r for r in seq if keep(tag,r)] for tag,seq in original.items()}
    windows = {tag:[a for a,b in deep(t.filled)] for tag,t in tracks.items()}
    print('audit lead bands <=5s, (5,30]s, >30s. Joint classes',*LABELS)
    audit(rows,tracks,windows,'primary')
    audit(rows,tracks,windows,'strict',strict=True)
    double = disputed(rows)
    print('check competing wearer rows',len(double))
    assert len(double)==102
    audit(rows,tracks,windows,'filtered',drop=double)
    print('check role minima and timeline firsts agree')


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
