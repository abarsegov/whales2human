"""Rebuild the unadjusted #3260 contrasts and bound support by actual listener."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import importlib.util
from pathlib import Path
import sys

import numpy as np
from turn_windows import extrema

DATES = [('sw14_119a','sw14_119b'), ('sw15_078a','sw15_078c'),
         ('sw15_090a','sw15_090b'), ('sw15_091a','sw15_091b')]


@dataclass
class Coda:
    id: int
    start: float
    intervals: tuple
    own: bool
    identity: bool

    def same(self, other):
        return len(self.intervals) == len(other.intervals) and all(
            abs(x-y) <= .002 for x,y in zip(self.intervals,other.intervals))


def pins(paths):
    table, folder, sums, reader = paths
    hashes = {k:v for v,k in (line.split()[:2] for line in sums.read_text().splitlines()
                              if len(line.split()) >= 2)}
    tags = {'sw'+tag[5:]:tag for pair in DATES for tag in pair}
    for path in [table]+[folder/(tag+'prh10.mat') for tag in tags.values()]:
        key = ('S19A/' if path == table else 'S06/')+path.name
        with path.open('rb') as stream:
            assert hashlib.file_digest(stream,'sha256').hexdigest() == hashes[key]
    rows = defaultdict(list)
    with table.open(encoding='utf-8-sig',newline='') as f:
        for key,r in enumerate(csv.DictReader(f)):
            if r['Tag'] not in tags:
                continue
            ici = tuple(float(r[f'ICI{i}']) for i in range(1,int(float(r['nClicks']))))
            if ici and min(ici)>0:
                rows[tags[r['Tag']]].append(Coda(key,float(r['TsTo']),ici,r['Focal']=='1.0',
                                                r['guy_coda_type']=='1+1+3'))
    for seq in rows.values():
        seq.sort(key=lambda r:r.start)
    spec = importlib.util.spec_from_file_location('s06',reader)
    tools = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tools)
    return rows, tools, folder


def offset(seq,other):
    offsets = [d.start-c.start for c in seq if len(c.intervals)>=3 for d in other if c.same(d)]
    totals = Counter(round(t) for t in offsets)
    mode = min(totals,key=lambda t:(-totals[t],t))
    return float(np.median([t for t in offsets if abs(t-mode)<=2]))


def tick(t):
    return round(10*t)


def turn(h,t):
    # Absolute angle of the product of one mean phasor and the other's conjugate.
    av = []
    for start,end in [(t,t+2),(t+28,t+30)]:
        cut = slice(tick(start),tick(end)+1)
        if not np.all(np.abs(np.rad2deg(h['pitch'][cut]))<=70):
            return np.nan
        av.append(np.nanmean(np.exp(1j*h['head'][cut])))
    return abs(np.angle(av[1]*av[0].conjugate(),deg=True))


@dataclass
class Moment:
    id: int
    listener: str
    common: float
    start: float
    end: float
    identity: bool
    turn: float
    prior: float
    match: bool
    episode: int = -1


def cohort(rows,tools,folder,mode,link_rule=None):
    repairs = {'raw':[], 'pressure':['faults','end'], 'acc':tools.ALL, 'mag':tools.ALL}[mode]
    obs, counts = [],Counter()
    for a,b in DATES:
        shift = offset(rows[a],rows[b])
        traces = {}
        for tag in [a,b]:
            m = tools.loadmat(str(folder/(tag+'prh10.mat')),repair=repairs,
                              blame='mag' if mode=='mag' else 'acc',
                              variable_names=['p','fs','head','pitch'])
            assert np.ravel(m['fs'])[0] == 10
            traces[tag] = {k:np.ravel(m[k]) for k in ('p','pitch','head')}
        for x,y,delta in [(a,b,shift),(b,a,-shift)]:
            for c in rows[x]:
                if not c.own:
                    continue
                counts['wearer'] += 1
                s,t = c.start+delta, c.start+sum(c.intervals)+delta
                def linked(r):
                    old = abs(r.start-s)<=2 and c.same(r)
                    return old if link_rule is None else link_rule(c.id,r.id,old)
                related = [r for r in rows[y] if linked(r)]
                if any(r.own for r in related):
                    counts['double'] += 1
                    continue
                times = [(y,s,t),(x,s-delta,t-delta)]
                if any(start<60 or tick(end+30)>=len(traces[tag]['p']) for tag,start,end in times):
                    counts['pressure'] += 1
                    continue
                if any(start<rows[tag][0].start or end+30>rows[tag][-1].start for tag,start,end in times):
                    counts['span'] += 1
                    continue
                if any(traces[y]['p'][tick(u)] > 20 for u in (s,t)):
                    counts['deep'] += 1
                    continue
                fwd = turn(traces[y],t)
                if not np.isfinite([fwd,turn(traces[y],t-30),turn(traces[x],t-delta-30)]).all():
                    counts['heading'] += 1
                    continue
                for tag,start,end in times:
                    skip = {'sw15_091a':6432, 'sw15_078c':16346}.get(tag,-1)
                    counts['skip overlap'] += int(start-60<=skip<=end+30)
                obs.append(Moment(c.id,y,t if y==a else t-delta,s,t,c.identity,
                                  fwd,turn(traces[y],s-30),bool(related)))
    obs.sort(key=lambda r:(r.listener[:-1],r.common))
    ep, prev = -1,None
    for r in obs:
        if prev is None or r.listener[:-1]!=prev.listener[:-1] or r.common-prev.common>120:
            ep += 1
        r.episode = ep
        prev = r
    print(mode,dict(counts),'kept',len(obs),'identity',sum(r.identity for r in obs),'episodes',ep+1)
    return obs


def groups(rows):
    for ep in sorted({r.episode for r in rows}):
        group = [r for r in rows if r.episode == ep]
        if len({r.identity for r in group})<2:
            continue
        yield ep, 'pooled', group
        for tag in sorted({r.listener for r in group}):
            yield ep, tag, [r for r in group if r.listener == tag]


def contrast(group):
    arms = [[r for r in group if r.identity==flag] for flag in [True,False]]
    n = list(map(len,arms))
    result = []
    for col in ('turn','prior'):
        result.append(float(np.mean([getattr(r,col) for r in arms[0]])-
                            np.mean([getattr(r,col) for r in arms[1]])) if min(n) else np.nan)
    return n,result


def show(rows):
    diffs = []
    print('Overall identity, other means',*[round(float(np.mean([r.turn for r in rows if r.identity==flag])),4)
                                           for flag in [True,False]])
    print('episode listener identity other delta_turn delta_prior')
    for ep,tag,group in groups(rows):
        n,gaps = contrast(group)
        print(ep,tag,*n,*(f'{x:+.4f}' for x in gaps))
        if tag=='pooled':
            diffs.append(gaps[0])
    return diffs


def compare(base,other):
    a,b = [{r.id:r for r in seq} for seq in [base,other]]
    common = a.keys() & b.keys()
    changes = [abs(a[i].turn-b[i].turn) for i in common]
    print('vs raw removed/added',len(a.keys()-common),len(b.keys()-common),
          'changed >1e-6 degree',sum(x>1e-6 for x in changes),'max',round(max(changes),5))


def support(rows):
    for ep,tag,group in groups(rows):
        if tag=='pooled':
            continue
        for matched in [False,True]:
            sub = [r for r in group if not matched or r.match]
            sizes,_ = contrast(sub)
            for span in ('outcome','full'):
                ranges = [(tick(r.end if span=='outcome' else r.start-30),tick(r.end+30),
                           r.identity,r.turn) for r in sub]
                n,ways,lo,hi = extrema(ranges)
                print(ep,tag,'linked' if matched else 'all',*sizes,span,n,ways,
                      f'{lo:+.3f} {hi:+.3f}' if n else 'unsupported')


if __name__ == '__main__':
    args = pins(list(map(Path,sys.argv[2:])))
    if sys.argv[1]=='replay':
        base = cohort(*args,'raw')
        values = show(base)
        assert len(base)==138 and sum(r.identity for r in base)==121
        assert np.allclose(values,[21.1,24.1,4.7,4.2,1.3],atol=.06)
    elif sys.argv[1]=='repair':
        base = cohort(*args,'raw')
        for name in ['pressure','acc','mag']:
            updated = cohort(*args,name)
            compare(base,updated)
            show(updated)
    elif sys.argv[1]=='support':
        support(cohort(*args,'acc'))
