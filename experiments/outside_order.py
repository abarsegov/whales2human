"""WY-02 | python -IB outside_order.py CHECKOUT S19A_CSV S06_DIR [...]"""
from collections import Counter,defaultdict
import csv
from decimal import Decimal as D
from math import ceil,floor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from outside_descent import DEPLOYMENTS,blob,load,role,state


def check_edges(rows,tracks,repo):
    limits = {'sw'+d['tag'][5:]:d for d in csv.DictReader(blob(repo,DEPLOYMENTS))}
    why = Counter()
    print('check sw133b tokens',dict(Counter(r['Focal'] for r in rows['sw133b'])))
    for tag,seq in rows.items():
        t = tracks[tag]
        for r in seq:
            if r['guy_coda_type']!='5R1':
                continue
            i = floor(float(r['TsTo']))
            if i<10 or i+10>=len(t.z) or t.ok(i-10,i,i+10):
                continue
            if i+10<t.start:
                cause = 'early'
            elif i-10>=t.end:
                bound = int(limits[tag]['floating_by_s'])
                cause = 'by-floating' if i>=bound else 'after-cutoff'
            elif i-10<t.start or i+10>=t.end:
                cause = 'straddles'
            else:
                cause = 'nonfinite'
            why[tag,role(r),cause] += 1
    print('check exclusions',dict(why))
    assert sum(why.values())==6


def bounds(r):
    if int(r['nClicks'])!=5:
        return None
    gaps = [D(r[f'ICI{i}'] or '0') for i in range(1,5)]
    start,d = D(r['TsTo']),D(r['Duration'])
    if min(gaps)<=0 or d<=0 or abs(sum(gaps)-d)>D('.002'):
        return None
    end = start+max(d,sum(gaps))
    lo,hi = ceil(start)-1,floor(end)+1
    assert lo<start<=end<hi
    return lo,hi


def transition(t,lo,hi,w):
    if (not t.ok(lo-w,lo,hi,hi+w) or not np.isfinite(t.z[lo-w:lo+1]).all()
            or not np.isfinite(t.z[hi:hi+w+1]).all()):
        return None
    before = (t.z[lo]-t.z[lo-w])/w
    after = (t.z[hi+w]-t.z[hi])/w
    return 2*int(before>.5)+int(after>.5)


def wearer(seq):
    ids = {r['IDN'] for r in seq if role(r)=='own'}
    if len(ids)!=1:
        return 'unresolved'
    value, = ids
    return value if value and D(value)>0 and D(value) not in (9999,65535) else 'unresolved'


def vector(c):
    return [c[k] for k in range(4)]


def sample(rows,tracks):
    methods = ['first20','first10','all20']
    totals = {m:Counter() for m in methods}
    dates = {m:defaultdict(set) for m in methods}
    wearers = {m:set() for m in methods}
    leads = {m:set() for m in methods}
    centered = Counter()
    first_marks = Counter()
    print('audit date tag IDN first all_eligible first20 first10 all20. Each vector neither new ended continuing')
    for tag,t in tracks.items():
        seq = rows[tag]
        events = sorted([r for r in seq if role(r)=='outside' and r['guy_coda_type']=='5R1'],
                        key=lambda r:D(r['TsTo']))
        if not events:
            continue
        subject = wearer(seq)
        local = {m:Counter() for m in methods}
        last = None
        first_n = 0
        for r in events:
            start = D(r['TsTo'])
            first = last is None or start-last>=300
            last = start
            first_n += int(first)
            i = floor(float(start))
            edge = bounds(r)
            code = transition(t,*edge,20) if edge else None
            if 10<=i<len(t.z)-10 and state(t.filled,i)==1:
                if edge is None or not t.ok(edge[0]-20,edge[0]) or not np.isfinite(t.z[edge[0]-20:edge[0]+1]).all():
                    centered['missing'] += 1
                else:
                    before = t.z[edge[0]]-t.z[edge[0]-20]
                    centered['already' if before>10 else 'slower'] += 1
            if code is not None:
                local['all20'][code] += 1
            if first:
                if edge is None:
                    first_marks['timing'] += 1
                elif start-t.start<300:
                    first_marks['left'] += 1
                elif code is None:
                    first_marks['coverage'] += 1
                else:
                    first_marks['kept'] += 1
                    local['first20'][code] += 1
                    shorter = transition(t,*edge,10)
                    assert shorter is not None
                    local['first10'][shorter] += 1
        for m,c in local.items():
            totals[m].update(c)
            if sum(c.values()):
                dates[m][t.day].add(tag)
                wearers[m].add(subject)
            if c[1]:
                leads[m].add(t.day)
        print('tag',t.day,tag,subject,first_n,sum(local['all20'].values()),*(vector(local[m]) for m in methods))
    print('support all series and filtering',sum(first_marks.values()),dict(first_marks))
    print('summary prior for original 239',dict(centered))
    assert sum(centered.values())==239
    for m,c in totals.items():
        label = 'unresolved included' if 'unresolved' in wearers[m] else 'all resolved'
        print('summary',m,vector(c),'dates',len(dates[m]),'tags',sum(map(len,dates[m].values())),
              'known wearers',len(wearers[m]-{'unresolved'}),label,'new dates',len(leads[m]))
        print('duplicates',m,sorted(k for k,v in dates[m].items() if len(v)>1))
    n = sum(first_marks.values())
    kept = first_marks['kept']
    before = totals['first20']
    upper = n-kept+before[1]
    print('summary upper bound new',upper,'of',n)
    if 2*upper<n:
        verdict = 'common lead excluded in this roster'
    elif kept<10 or len(dates['first20'])<5:
        verdict = 'insufficient eligible first calls'
    elif 2*min(before[1],totals['first10'][1])>=kept and len(leads['first20'])>=3:
        verdict = 'advance to comparison'
    else:
        verdict = 'fails common lead gate'
    print('decision',verdict)


if __name__=='__main__':
    args = list(map(Path,sys.argv[1:]))
    data,sensors = load(*args)
    check_edges(data,sensors,args[0])
    sample(data,sensors)
