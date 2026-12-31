"""Rebuild S2648R eligibility and entry predictions from primitive tables."""
from bisect import bisect_left
from collections import defaultdict,Counter
from fractions import Fraction as F
from functools import lru_cache
from hashlib import file_digest,sha256
import gzip
from math import isfinite
from pathlib import Path
from statistics import mean
import subprocess
import sys
from typing import NamedTuple

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import uniform

ARCHIVE = '22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9'
TREE = '78a081996c67239df27178f3bed317eab64bed8d'
READER = '1708c7856cad17d700caf01c696113001b7771ca0150d9721c6efee3732c612e'


class Minute(NamedTuple):
    group: str
    tag: str
    t: int
    cycle: int
    state: tuple
    mark: bool
    ended: bool
    outcome: int


class Forecast(NamedTuple):
    slot: Minute
    prior: bool
    p: F
    q: F


def raw(path):
    with path.open('rb') as f:
        assert path.stat().st_size==320502077 and file_digest(f,'sha256').hexdigest()==ARCHIVE
    # Only the published primitive Python table reader is executed.
    # No R code or serialized model is loaded.
    code = subprocess.check_output(['git','show',TREE+':experiments/tagged-course/norway/table.py'])
    assert sha256(code).hexdigest()==READER
    scope = {'__name__':'primitive_reader'}
    exec(compile(code,'table.py','exec'),scope)
    with gzip.open(path,'rb') as f:
        archive = f.read()
    frame = scope['frame']
    minute = frame(archive,177151528,('Deploy','datetime','sfromtot','depth_first',
                                     'depth_min','depth_max','Session','SON','UPAS'))
    events = frame(archive,527381899,('ind','sfromtot','duration','label','label_orig'))
    return minute,events


def blocks(table):
    stamps = defaultdict(set)
    for tag,time in zip(table['Deploy'],table['datetime']):
        stamps[str(tag)[:8]].add(int(time//86400))
    rem = set(stamps)
    ids = {}
    while rem:
        cluster = {min(rem)}
        dates = set()
        while True:
            dates.update(*(stamps[k] for k in cluster))
            extra = {k for k in rem-cluster if dates & stamps[k]}
            if not extra:
                break
            cluster.update(extra)
        ids.update({k:min(cluster) for k in cluster})
        rem -= cluster
    assert len(ids)==33 and len(set(ids.values()))==27
    return ids


def roster(path,tables=None,reference=True):
    tab,sounds = raw(path) if tables is None else tables
    days = blocks(tab)
    events = defaultdict(list)
    for tag,t,length,label,old in zip(*(sounds[k] for k in ('ind','sfromtot','duration','label','label_orig'))):
        if label=='CODA' and old not in ('trumpet','clang'):
            events[str(tag)].append((float(t),float(t+length) if isfinite(length) else float(t)))
    out = []
    for tag in sorted(set(tab['Deploy'])-{'sw19_255d'}):
        ix = np.flatnonzero(tab['Deploy']==tag)
        start = float(tab['sfromtot'][ix[0]])
        times = [round((float(t)-start)/60) for t in tab['sfromtot'][ix]]
        assert times[0]==0 and all(u<v for u,v in zip(times,times[1:]))
        z,lo,hi = np.full((3,times[-1]+1),np.nan)
        for arr,key in zip((z,lo,hi),('depth_first','depth_min','depth_max')):
            arr[times] = tab[key][ix]
        alarms = sorted(((s-start)/60,(e-start)/60) for s,e in events[tag])
        starts = [s for s,e in alarms]
        last = np.maximum.accumulate([e for s,e in alarms]) if starts else []
        ship = [False]*len(z)
        for j,t in zip(ix,times):
            sess = tab['Session'][j]
            ship[t] = bool((sess!='Baseline' and not sess.startswith('Post')) or
                           tab['SON'][j]>0 or tab['UPAS'][j] not in ('','None'))
        diving,returned,cycle = False,None,0
        phase_known = []
        for t,d in enumerate(z):
            if not isfinite(d):
                diving,returned = False,None
                cycle += 1
            else:
                if t and hi[t-1]>=200 and d>22.5:
                    diving = True
                if d<=22.5 or (t and lo[t-1]<=22.5):
                    if diving:
                        returned = t
                        cycle += 1
                    diving = False
                elif d>=200:
                    diving = True
            phase_known.append(diving or returned is not None)
            if (t<32 or returned is None or d>22.5 or diving or not phase_known[t-2]
                    or t+15>=len(z) or not np.isfinite(z[t-32:t+16]).all()):
                continue
            i,j = bisect_left(starts,t-1),bisect_left(starts,t)
            if i and last[i-1]>=t-32:
                continue
            step = [z[h]-z[h-1] for h in range(t-2,t+1)]
            drift = sum(int(k>=13.5)-int(k<=-13.5) for k in step)
            state = (any(ship[max(0,t-60):t]),int(np.sign(drift)),min(20,t-returned))
            out.append(Minute(days[tag[:8]],str(tag),t,cycle,state,i<j,
                              any(e<t for s,e in alarms[i:j]),int(max(z[t+1:t+16])>=200)))
    if reference:
        assert (len(out),sum(r.mark for r in out))==(9083,19)
    return out


def avg(values):
    assert values
    return sum(values,F(0))/len(values)


class Grid:
    def __init__(self,rows):
        self.rows = rows
        self.days = sorted({v.group for v in rows})
        self.mark = [v for v in rows if v.mark]
        self.profiles = {}
        matches = defaultdict(dict)
        allstates = sorted({r.state for r in rows})
        pool = [r for r in rows if not r.mark]
        for state in allstates:
            age = state[2]
            groups = defaultdict(list)
            for x in pool:
                if x.state[:2]!=state[:2]:
                    continue
                a = x.state[2]
                if (a==20)==(age==20) and abs(a-age)<=1:
                    groups[x.tag,x.cycle].append(x)
            by = defaultdict(list)
            for (tag,c),values in groups.items():
                values.sort(key=lambda r:(abs(r.state[2]-age),r.t))
                keep = values if age==20 else values[:1]
                by[values[0].group].append(avg([r.outcome for r in keep]))
                matches[tag,state][c] = values
            self.profiles[state] = {d:(len(v),avg(v)) for d,v in by.items()}
        self.prior = {}
        for x in rows:
            possible = set()
            for c,values in matches[x.tag,x.state].items():
                if c==x.cycle:
                    continue
                best = next((v for v in values if v.t<=x.t-54),None)
                if best:
                    # For the open age bin all chosen slots share the same state.
                    possible.add(best.state)
            self.prior[x] = possible

    def fit(self,drop):
        @lru_cache(None)
        def baseline(state,group,held=None):
            v = [p for k,p in self.profiles[state].items() if k not in (drop,group,held)]
            if len(v)>=3 and sum(n for n,p in v)>=10:
                return avg([p for n,p in v])

        shifts = {}
        for d in self.days:
            if d==drop:
                continue
            train = defaultdict(list)
            for v in self.mark:
                if v.group in (d,drop):
                    continue
                p = baseline(v.state,v.group,d)
                if p is not None:
                    train[v.group].append(v.outcome-p)
            if train:
                shifts[d] = avg([avg(v) for v in train.values()])
        result = []
        for x in self.rows:
            d = x.group
            if d not in shifts:
                continue
            p = baseline(x.state,d)
            if p is None:
                continue
            prior = any(baseline(u,d) is not None for u in self.prior[x])
            q = min(F(1),max(F(0),p+shifts[d])) if prior else p
            result.append(Forecast(x,prior,p,q))
        return result


@lru_cache(None)
def loss(y,p):
    return (y-p)**2


def scores(rows):
    by = defaultdict(list)
    for x,prior,p,q in rows:
        by[x.group].append((x.mark,prior,p!=q,loss(x.outcome,p),
                            loss(x.outcome,q if x.mark else p),loss(x.outcome,q)))
    report = {}
    costs = []
    for d,items in sorted(by.items()):
        v = list(zip(*items))
        h,g,u = [avg(s) for s in v[3:]]
        counts = [sum(r[j] and r[0]==m for r in items) for j in (1,2) for m in (True,False)]
        report[d] = ([len(items),sum(v[0])]+counts,h-g,u-g)
        costs.append((h,g,u))
    return report,tuple(avg(r) for r in zip(*costs))


def check(path,table):
    doc = uniform.rows(table)
    expected = {row[0]:row for row in doc[1:28]}
    data = Grid(roster(path))
    assert data.days==sorted(expected)
    saved = {}
    for name,n,k,a,b in doc[31:59]:
        omit = None if name=='none' else name
        v = data.fit(omit)
        detail,(h,g,u) = scores(v)
        assert len(detail)==int(k) and len(v)==int(n),(name,len(detail),len(v))
        assert abs(h-g-F(a))<=uniform.R9 and abs(u-g-F(b))<=uniform.R9,(name,float(h-g),float(u-g))
        if omit is None:
            for d,(counts,x,y) in detail.items():
                row = expected[d]
                assert counts==list(map(int,row[1:7])),(d,counts)
                assert max(abs(x-F(row[7])),abs(y-F(row[8])))<=uniform.R9,d
            assert all(abs(cost-F(raw))<=uniform.R12 for cost,raw in zip((h,g,u),doc[28][-3:]))
            print('full grid, history gated always',len(v),*('%.12f'%float(w) for w in (h,g,u)))
            print('raw and scored annotated',len(data.mark),sum(q.slot.mark for q in v))
        if omit==doc[59][-1]:
            assert abs(h-g-F(doc[59][-3]))<=F(1,2*10**15)
        if omit==doc[60][-1]:
            assert abs(u-g-F(doc[60][-3]))<=F(1,2*10**15)
        saved[name] = (v,h-g,u-g)
    print('all 27 block rows, losses, margins and deletion refits agree')
    return saved


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
