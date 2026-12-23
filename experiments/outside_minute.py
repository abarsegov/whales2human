"""WY-09 | python -IB outside_minute.py FAULTS_CSV CHECKOUT S19A_CSV S06_DIR [...]"""
from collections import Counter,defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from math import log
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from outside_descent import block,load,role
from outside_order import wearer
from outside_first import start
from outside_native import keep
from outside_faults import catalogue


@dataclass(frozen=True)
class Observation:
    tag: str
    a: int
    day: str
    subject: str
    own: int
    fast: int
    cue: int
    target: int
    hit: bool


def schedule(t):
    # Horizon in the file is fixed by coverage, signal values end at a+59.
    earlier = None
    begins = np.flatnonzero((t.z[:-1]<=10)&(t.z[1:]>10))+1
    for i in begins:
        a = int(i)
        if a-60<t.start or a+300>=t.end:
            continue
        if not np.isfinite(t.z[a-60:a+60]).all() or not np.all(t.z[a:a+60]>10) or t.z[a+59]<30:
            continue
        if earlier is None or a-earlier>=300:
            yield a
            earlier = a


def dataset(rows,tracks,inventory):
    exclusions = Counter()
    data = []
    for tag,t in tracks.items():
        subject = wearer(rows[tag])
        if subject=='unresolved':
            exclusions['unresolved_tags'] += 1
            continue
        subject = str(int(D(subject)))
        faults = inventory['sw'+t.day[2:4]+'_'+tag[2:]]
        marks = [r for r in rows[tag] if keep(tag,r)]
        for a in schedule(t):
            exclusions['scheduled'] += 1
            b = a+60
            prefix = [r for r in marks if a<=start(r)<b]
            if any(D(r['Duration'])<=0 or start(r)+D(r['Duration'])>=b for r in prefix):
                exclusions['unfinished'] += 1
                continue
            own = [r for r in prefix if role(r)=='own']
            if any(r['guy_coda_type']=='5R1' for r in own):
                exclusions['prior5R1'] += 1
                continue
            fast = int(t.z[b-1]-t.z[b-21]>10)
            cue = int(any(role(r)=='outside' for r in prefix))
            hit = any(y>=a-60 and x<=b-1 for x,y,_ in faults)
            later = [r for r in marks if b<=start(r)<a+300]
            y = int(any(role(r)=='own' and r['guy_coda_type']=='5R1' for r in later))
            data.append(Observation(tag,a,t.day,subject,int(bool(own)),fast,cue,y,hit))
    print('support schedule',dict(exclusions),'fault intersections',sum(u.hit for u in data))
    return data


def eligible(x,y):
    return block(x.tag)!=block(y.tag) and x.day!=y.day and x.subject!=y.subject


def infer(x,train):
    n,k = len(train),sum(t.target for t in train)
    base = (k+.5)/(n+1)
    same = [t for t in train if (t.own,t.fast)==(x.own,x.fast)]
    q = (sum(t.target for t in same)+4*base)/(len(same)+4)
    levels = []
    for cue in (0,1):
        cell = [t for t in same if t.cue==cue]
        levels.append((sum(t.target for t in cell)+4*q)/(len(cell)+4))
    return [base,q,levels[x.cue]],levels[1]-levels[0]


def audit(x,data):
    exclude = [set(vals.split('+')) for vals in ('090+091','097+100','133+134')]
    skip = next((v for v in exclude if x.tag[2:5] in v),{x.tag[2:5]})
    counts = np.zeros((3,2),dtype=int)
    n,k = 0,0
    for u in data:
        if u.day==x.day or x.subject==u.subject or u.tag[2:5] in skip:
            continue
        n += 1
        k += u.target
        if (u.fast,u.own)==(x.fast,x.own):
            counts[u.cue,u.target] += 1
            counts[2,u.target] += 1
    p = (2*k+1)/(2*n+2)
    pred = [p]
    for index in (2,0,1):
        a,b = counts[index]
        right = p if index==2 else pred[1]
        pred.append((b+4*right)/(a+b+4))
    return n,[pred[0],pred[1],pred[2+x.cue]],pred[3]-pred[2]


def fmt(v):
    return ' '.join(f'{x:.7f}' for x in v)


def table(data):
    return [sum(1 for x in data if x.cue==c and x.target==u) for c in [0,1] for u in [0,1]]


def score(data,report=False):
    by_day = defaultdict(list)
    minimum = len(data)
    results = []
    for row in data:
        train = [t for t in data if eligible(row,t)]
        minimum = min(minimum,len(train))
        assert all(row.day!=t.day and row.subject!=t.subject and block(row.tag)!=block(t.tag) for t in train)
        p,d = infer(row,train)
        n,v,z = audit(row,data)
        assert n==len(train) and max(abs(a-b) for a,b in zip(p+[d],v+[z]))<1e-12
        brier = [(u-row.target)**2 for u in p]
        loss = [-log(u if row.target else 1-u) for u in p]
        outcome = brier+loss+[d]
        results.append(outcome)
        by_day[row.day].append(outcome)
    equal = []
    for day in sorted(by_day):
        agg = np.mean(by_day[day],axis=0)
        equal.append(agg)
        if report:
            print('date',day,table([t for t in data if t.day==day]),fmt(agg))
    pooled = np.mean(results,axis=0)
    avg = np.mean(equal,axis=0)
    gain = 1-avg[2]/avg[:2]
    if report:
        print('summary minimum training',minimum,'equal Brier, log, contrast',fmt(avg))
        print('summary pooled',fmt(pooled),'equal gain pct',fmt(100*gain))
    return avg,gain,minimum


def evaluate(data):
    dates = sorted({r.day for r in data})
    subjects = {r.subject for r in data}
    users = [r for r in data if r.cue]
    successes = [r for r in data if r.target]
    pos_days = {r.day for r in successes}
    exposure_days = {r.day for r in users}
    print('support decisions, dates, wearers, exposures, dates, positives, dates',
          len(data),len(dates),len(subjects),len(users),len(exposure_days),len(successes),len(pos_days))
    print('summary cells unexposed-no unexposed-yes exposed-no exposed-yes',table(data))
    if len(dates)<2:
        print('decision insufficient dates')
        return
    v,g,n = score(data,True)
    deletions = []
    for d in dates:
        other = [r for r in data if r.day!=d]
        _,delta,smallest = score(other)
        deletions.append(delta[1])
        print('drop',d,fmt(100*delta),'training min',smallest)
    print('summary omission gain pct vs history',fmt([100*min(deletions),100*max(deletions)]))
    print('check purging and probability counts agree')
    enough = (len(data)>=50 and len(users)>=10 and len(exposure_days)>=5
              and len(successes)>=10 and len(pos_days)>=5 and n>0)
    passes = min(g)>=.05 and v[5]<v[4] and v[-1]>0 and min(deletions)>0
    print('decision',('advance' if passes else 'prediction failed') if enough else 'insufficient support')


def build(file,repo,table,*paths):
    rows,tracks = load(repo,table,*paths)
    return dataset(rows,tracks,catalogue(file))


if __name__=='__main__':
    evaluate(build(*map(Path,sys.argv[1:])))
