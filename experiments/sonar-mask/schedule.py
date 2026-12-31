"""FL170. Check retained windows against the S2648R protocol on matched tags."""
from collections import Counter, defaultdict
import csv, gzip, hashlib, io, subprocess, sys
from datetime import datetime
from pathlib import Path

import numpy as np

from audit import inputs, INF
from prefix import masks, checker

LABELS = set('CAS CAS2 HPAS HPAS_ds HPASF-C HPASS-C HPASS-D MPAS MPASS-C PAS_mf XHPAS-C XHPAS-D NSF NSS'.split())
REV = '78a081996c67239df27178f3bed317eab64bed8d'
PATH = 'experiments/tagged-course/norway/headings.csv.gz'


def calendar(names):
    raw = subprocess.check_output(['git','show',REV+':'+PATH],cwd=Path(__file__).resolve().parents[2])
    assert hashlib.sha256(raw).hexdigest()=='40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b'
    slots = defaultdict(list)
    other = Counter()
    for row in csv.DictReader(io.StringIO(gzip.decompress(raw).decode())):
        tag = row['tag']
        if tag not in names:
            continue
        delta = datetime.fromisoformat(row['start_utc'])-datetime(1970,1,1)
        ms = delta.days*86400000+delta.seconds*1000+round(delta.microseconds/1000)
        label,flag = row['session'],row['sonar']
        assert flag in {'yes','no'}
        if label not in LABELS:
            other[label,flag] += 1
        slots[tag].append((ms,label,flag))
    print('other session and sonar labels',sorted(other.items()))
    return slots


def match(t,entries):
    keys = np.array(sorted(e[0] for e in entries),dtype=np.int64)
    l = keys.searchsorted(t-1000)
    r = keys.searchsorted(t+1000,side='right')
    ok = (r-l)==1
    errors = np.abs(t[ok]-keys[l[ok]])
    assert len(set(l[ok]))==ok.sum()
    return ok,(r-l)==0,(r-l)>1,max(errors,default=None)


def inspect(p,q,tables,groups,prior,mode,ends,valid,margin):
    data = dict(tables)
    with_no_end = late = 0
    for day,names in groups:
        if not day.startswith('2019'):
            continue
        cutoff = min(ends[n] for n in names)
        for n in names:
            r = tables[n]
            good = r['pre']&valid[n]&(r['t']+60000+margin<=cutoff)
            data[n] = dict(r,pre=good)
        for key,rec in prior.items():
            if day==rec[0]:
                with_no_end += int(cutoff==INF)
                late += int(key[2]+120000+margin>cutoff)
    rows,_ = p.cases(data,groups)
    now = {r.key:(r.group,r.mark,r.target) for r in rows}
    assert now.items()<=prior.items() and len(now)==len(rows)
    assert len(prior)-len(now)>=late
    print(mode,'no documented cutoff in pair / too late / lost',with_no_end,late,len(prior)-len(now))
    print('date lost n marked zero history cue and gain')
    for label,common,mark in [('primary',False,'mark'),('common',True,'mark'),('future',True,'future')]:
        s = p.losses(rows,common,mark)
        alt,_ = q.alternative_join(data,groups,0,False)
        for x,z in zip(sorted(s),sorted(p.losses(alt,common,mark,q.augmented_fit)),strict=True):
            assert x[:3]==z[:3] and max(abs(a-b) for a,b in zip(x[3:],z[3:]))<1e-8
        info = p.report(s)
        if label=='primary':
            for day,names in groups:
                g = info['dates'].get(day)
                n = sum(a[0]==day for a in prior.values())
                if not g:
                    print(day,n,0)
                    continue
                zero,h,c = g['mae']
                print(day,n-g['n'],g['n'],g['marked'],*(f'{v:.7f}' for v in (zero,h,c,h-c)))
        if info['n']:
            print(label,info['n'],info['supported_dates'],info['positive_dates'],
                  *(f'{v:.7f}' for v in (*info['mae'],info['gain'])))
        else:
            print(label,'unscored')


def main(file,root):
    p,raw,groups = inputs(file,root)
    q = checker(file,p)
    tables = masks(root,raw,groups)['prefix']
    rows,_ = p.cases(tables,groups)
    prior = {r.key:(r.group,r.mark,r.target) for r in rows}
    assert len(prior)==851
    names = sorted(n for g,nn in groups if g.startswith('2019') for n in nn)
    assert len(names)==8
    slots = calendar(names)
    valid,scheduled,broad = {},{},{}
    print('tag native calendar missing ambiguous max_ms prefix prefix_missing prefix_ambiguous first_scheduled first_broad')
    for n in names:
        entries = sorted(slots[n])
        rec = tables[n]
        t,pre = rec['t'],rec['pre']
        valid[n],missing,ties,error = match(t,entries)
        scheduled[n] = min((u for u,s,f in entries if s in LABELS),default=INF)
        broad[n] = min((u for u,s,f in entries if s in LABELS or f=='yes'),default=INF)
        def first(u):
            return next(((s,f) for stamp,s,f in entries if stamp==u),None)
        print(n,len(t),len(entries),missing.sum(),ties.sum(),error,pre.sum(),
              missing[pre].sum(),ties[pre].sum(),first(scheduled[n]),first(broad[n]))
    for label,end,margin in [('scheduled',scheduled,1000),('any',broad,1000),('extra',broad,61000)]:
        inspect(p,q,tables,groups,prior,label,end,valid,margin)
    print('separate joins and solvers agree within 1e-8 m')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
