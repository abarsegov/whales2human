"""DW-02. Advance warning check on the DW-01 data, using annotations as supplied."""
from collections import Counter, defaultdict
from dataclasses import dataclass
import csv
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0,str(Path(__file__).resolve().parent))
import departure_window as dw
from alarm_check import reference

LIMIT = {'sw061b':26830,'sw078a':35600,'sw078c':16346,'sw085a':34260,
         'sw090b':32485,'sw106a':30655,'sw106b':32175,'sw114b':23390,
         'sw119a':33470,'sw119b':31620}


def source(table,folders):
    pins = {s.split()[1]:s.split()[0] for s in dw.PINS.splitlines()}
    dw.check(table,pins.pop('retag.csv'))
    times = defaultdict(set)
    with table.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            if float(r['Focal'] or -1)==0:
                times[r['Tag']].add(float(r['TsTo']))
    for name,sha in pins.items():
        base = Path(name).name
        tag = 'sw'+base[5:9]
        filename = next(d/base for d in folders if (d/base).is_file())
        dw.check(filename,sha)
        m = loadmat(filename,variable_names=['p','fs'])
        p = m['p'].ravel().astype(float)
        fs = float(m['fs'].ravel()[0])
        n = min(int((len(p)-1)/fs),LIMIT.get(tag,10**9)-30)
        z = p[np.rint(np.arange(n)*fs).astype(int)]
        z[~np.isfinite(z)] = np.nan
        yield tag,z,np.array(sorted(times[tag]),float)


@dataclass
class Period:
    tag: str
    start: int
    end: int
    z: np.ndarray
    missing: np.ndarray
    dives: np.ndarray

    def usable(self,i):
        return i+900<len(self.z) and self.missing[i+901]==self.missing[i]

    def result(self,i):
        j = self.dives.searchsorted(i,side='right')
        return int(self.dives[j]) if j<len(self.dives) and self.dives[j]<=i+300 else None


def periods(tag,z):
    # State is determined before reading the next pressure sample. A new
    # period starts on the first shallow sample following a deep spell.
    starts = []
    dives = []
    start = crossing = None
    deep = False
    for i,val in enumerate(z):
        if not np.isfinite(val):
            if start is not None:
                starts.append((start,i))
            start = crossing = None
            deep = False
            continue
        if val<10:
            if deep:
                assert start is None
                start = i
            deep = False
            crossing = None
        elif not deep:
            if crossing is None and i and z[i-1]<10:
                crossing = i
            if val>=200:
                if start is not None:
                    starts.append((start,i))
                    if crossing is not None and i-crossing<=600:
                        dives.append(crossing)
                start = None
                deep = True
    if start is not None:
        starts.append((start,len(z)))
    missing = np.r_[0,(~np.isfinite(z)).cumsum()]
    events = np.array(dives,dtype=int)
    return [Period(tag,a,b,z,missing,events) for a,b in starts],events


@dataclass
class Alarm:
    tag: str
    begin: int
    issue: int
    shallow: bool
    crossing: object
    renewed: bool

    @property
    def key(self):
        return self.tag,self.issue


def collect(table,folders):
    all_periods,alarms,covered = [],[],set()
    counts = Counter()
    for tag,z,c in source(table,folders):
        assert np.all(np.isfinite(c)) and np.all(np.diff(c)>0)
        counts['before_grid'] += int((c<0).sum())
        counts['after_grid'] += int((c>=len(z)).sum())
        c = c[(c>=0)&(c<len(z))]
        P,events = periods(tag,z)
        all_periods.extend(P)
        for t in events:
            if t>=300 and t+900<len(z) and np.isfinite(z[t-300:t+901]).all():
                covered.add((tag,int(t)))
        local = {}
        for p in P:
            onsets = c[(c>=p.start)&(c<p.end)]
            for t in onsets:
                counts['timers'] += 1
                i = int(np.ceil(t+300))
                j = c.searchsorted(t,side='right')
                nxt = c[j] if j<len(c) else np.inf
                if nxt<=i and nxt<p.end:
                    counts['reset'] += 1
                elif i>=len(z) or i>=p.end or not z[i]<10:
                    counts['ineligible'] += 1
                elif not p.usable(i):
                    counts['incomplete'] += 1
                else:
                    crossing = p.result(i)
                    renewed = bool(nxt<min(i+300,crossing if crossing is not None else np.inf))
                    alarm = Alarm(tag,p.start,i,bool(z[i]<2),crossing,renewed)
                    assert i not in local
                    local[i] = (p.start,crossing is not None)
                    alarms.append(alarm)
                    counts['scored'] += 1
        other = reference(z,c)
        if local!=other:
            raise ValueError((tag,len(local),len(other),sorted(set(local.items())^set(other.items()))[:4]))
    print('keys and outcomes agree across 22 tags')
    assert counts['timers']==sum(counts[x] for x in ('reset','ineligible','incomplete','scored'))
    print('periods',len(all_periods),'timer flow',dict(counts))
    print('warnings',len(alarms),'periods warned',len({(a.tag,a.begin) for a in alarms}),
          'hits',sum(a.crossing is not None for a in alarms),
          'false alarms',sum(a.crossing is None for a in alarms),
          'renewed',sum(a.renewed for a in alarms))
    predicted = {(a.tag,a.crossing) for a in alarms if a.crossing is not None}
    print('covered deep starts warned',len(covered&predicted),'of',len(covered),
          'hit starts outside coverage definition',len(predicted-covered))
    return all_periods,alarms


def forecast(P,A,omit=None,depth=False,first=False,verbose=False):
    dates = defaultdict(list)
    used = set()
    missed = 0
    for a in A:
        d = a.tag[:-1]
        if d==omit or (first and (a.tag,a.begin) in used):
            continue
        used.add((a.tag,a.begin))
        age = a.issue-a.begin
        refs = defaultdict(list)
        for p in P:
            if p.tag[:-1] in (omit,d):
                continue
            i = p.start+age
            if i>=p.end or not p.z[i]<10 or not p.usable(i):
                continue
            if depth and (p.z[i]<2)!=a.shallow:
                continue
            refs[p.tag[:-1]].append(int(p.result(i) is not None))
        if len(refs)<2:
            missed += 1
            continue
        expected = np.mean([np.mean(s) for s in refs.values()])
        dates[d].append((int(a.crossing is not None),expected))
    if not dates:
        print('no matches')
        return 0,0,0,np.nan
    means = np.array([np.mean(v,axis=0) for v in dates.values()])
    wins = int((means[:,0]>means[:,1]).sum())
    delta = np.mean(means[:,0]-means[:,1])
    n = sum(map(len,dates.values()))
    if verbose:
        for key,v in sorted(dates.items()):
            obs,ex = np.array(v).T
            print(' ',key,int(obs.sum()),'of',len(obs),'matched %.5f'%ex.mean())
    print('matches',n,'unmatched',missed,'dates',len(dates),'wins',wins,
          'observed %.5f expected %.5f excess_pp %+.4f'%(*means.mean(axis=0),100*delta))
    return n,len(dates),wins,delta


def main(table,folders):
    if not __debug__:
        raise RuntimeError('requires assertions')
    P,A = collect(table,folders)
    n,d,w,delta = forecast(P,A,verbose=True)
    print('match depth',end=' ')
    depth = forecast(P,A,depth=True)
    print('first only',end=' ')
    first = forecast(P,A,first=True)
    ok = n>=10 and d>=5 and delta>=.1 and w>d/2 and depth[2]>=3 and first[2]>=3
    for date in sorted({p.tag[:-1] for p in P}|{'sw091'}):
        print('without',date,end=' ')
        delete = forecast(P,A,omit=date)
        ok &= delete[-1]>0
    print('DW-02 all criteria',bool(ok))


if __name__=='__main__':
    main(Path(sys.argv[1]),list(map(Path,sys.argv[2:])))
