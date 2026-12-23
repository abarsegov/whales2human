"""GI-01. python -I gulf_interleaving.py PATH_TO_GULF_TABLES"""
from collections import Counter,defaultdict
from decimal import Decimal
from hashlib import sha1
from itertools import accumulate,combinations
from pathlib import Path
from typing import NamedTuple
import csv
import sys

import numpy as np

PINS = {
    "gulf-codas.csv": "ed2427a8551821c5a789e61df673495565f73cb7",
    "gulf-codas-second.csv": "9104c6a3ffd826ccb3c38455e828f4e648af5f2a",
    "gulf-codas-hours.csv": "4ae7c3ae6a067b16d52fbc60db481a5e67cb1aaa"
}


def rows(root,name):
    buf = (root/name).read_bytes()
    assert sha1(b'blob '+str(len(buf)).encode()+b'\0'+buf).hexdigest()==PINS[name]
    return csv.DictReader(buf.decode('utf-8-sig').splitlines())


class Call(NamedTuple):
    line: int
    hour: str
    kind: str
    pulse: int
    lead: float
    onset: int
    gaps: tuple
    times: tuple
    floating: np.ndarray


def ticks(s,n):
    v = Decimal(s)*n
    assert v==int(v)
    return int(v)


def echo(a,b):
    # Reproduce the program's floating-point mask before the integer overlap audit.
    delta = np.subtract.outer(b.floating,a.floating)
    need = max(3,(3*min(delta.shape)+3)//4)
    return any(sum(np.abs(delta-d).min(1)<=.0015)>=need for d in delta.ravel())


def read(root):
    enc = {r['hour']:r['encounter'] for r in rows(root,'gulf-codas-hours.csv')}
    cards = {}
    for r in rows(root,'gulf-codas-second.csv'):
        if r['what'] in ('loud','run','both'):
            key = (r['hour'],ticks(r['start'],10000),int(r['clicks']))
            assert key not in cards or cards[key]==int(r['yes'])
            cards[key] = int(r['yes'])
    grouped = defaultdict(list)
    for line,r in enumerate(rows(root,'gulf-codas.csv'),2):
        h,n = r['hour'],int(r['clicks'])
        if h.startswith('2018-07-07') or n<4 or r['kind'] not in ('run','coda'):
            continue
        gaps = tuple(ticks(g,10) for g in r['gaps_ms'].split())
        assert len(gaps)==n-1 and min(gaps)>0
        s = ticks(r['start'],10000)
        pulse = ticks(r['spacing_ms'],100)
        times = tuple(accumulate(gaps,initial=s))
        fp = float(r['start'])+np.r_[0.,np.cumsum([float(g)/1000 for g in r['gaps_ms'].split()])]
        grouped[h].append(Call(line,h,r['kind'],pulse,float(r['lead']),s,gaps,times,fp))
    out = []
    for h,v in grouped.items():
        v.sort(key=lambda c:(c.floating[0],c.floating[-1],c.pulse))
        for j,b in enumerate(v):
            if b.lead<2:
                continue
            yes = cards.get((h,b.onset,len(b.times)),0)
            if yes and not any(b.floating[0]-a.floating[0]<=8 and echo(a,b)
                               for a in v[max(0,j-40):j]):
                out.append((b,yes))
    return enc,out


def bounds(margin,na,nb):
    # Difference in .1 ms ticks. Display rounds each contributing term by at most .05 ms.
    return 2*margin>na+nb,2*margin>-(na+nb)


def alternating(a,b):
    return any(b.times[0]<x<b.times[-1] for x in a.times)


def pairs(calls):
    groups = defaultdict(list)
    for c in calls:
        groups[c.hour].append(c)
    for v in groups.values():
        for a,b in combinations(v,2):
            dt = b.onset-a.onset
            if 1500<=dt<30000 and abs(a.pulse-b.pulse)>=20:
                yield ('join' if dt<10000 else 'wait'),a,b


def panel(values,enc,minimum):
    calls = [c for c,n in values if n>=minimum]
    pp = list(pairs(calls))
    sizes = (len(calls),sum(c.kind=='run' for c in calls),len(set(c.hour for c in calls)),
             len(set(enc[c.hour] for c in calls)),sum(k=='join' for k,a,b in pp),sum(k=='wait' for k,a,b in pp))
    print('votes / calls runs hours encounters joins waits',minimum,*sizes)
    assert sizes==((108,26,20,19,3,6) if minimum==2 else (169,39,31,30,3,6))
    print('class rows kinds lag_ms pulse_diff_ms remaining_at_B1_ms B2_ms ABAB stable_lag stable_spacing')
    for label in ['join','wait']:
        subset = [(a,b) for k,a,b in pp if k==label]
        counts = Counter()
        for a,b in subset:
            dt = b.onset-a.onset
            pulse = abs(a.pulse-b.pulse)
            m,n = (a.times[-1]-t for t in b.times[:2])
            assert m==sum(a.gaps)-dt and n==sum(a.gaps)-dt-b.gaps[0]
            first = bounds(m,len(a.times),1)
            second = bounds(n,len(a.times),2)
            switches = alternating(a,b)
            lo,hi = (1500,10000) if label=='join' else (10000,30000)
            stable = lo<=dt-1 and dt+1<hi
            clear = pulse-1>=20
            print(label,a.line,b.line,a.kind,b.kind,dt/10,pulse/100,m/10,n/10,switches,stable,clear)
            counts.update({'B1':int(m>0),'B2':int(n>0),'coda pairs':int(a.kind==b.kind=='coda'),
                           'alternating':int(switches),'B1 certain':int(first[0]),
                           'B1 possible':int(first[1]),'B2 certain':int(second[0]),
                           'B2 possible':int(second[1]),'stable both':int(stable and clear)})
        print(label,'distinct rows, hours, encounters',len({c.line for pair in subset for c in pair}),
              len({a.hour for a,b in subset}),len({enc[a.hour] for a,b in subset}),dict(counts))
        if label=='join':
            print('two or more B2 before A ends',
                  'pass' if counts['B2 certain']>=2 else 'fail' if counts['B2 possible']<2 else 'uncertain')
    return [(a.line,b.line) for _,a,b in pp]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert bounds(0,5,2)==(False,True)
    assert bounds(-4,5,2)==(False,False) and bounds(4,5,2)==(True,True)
    enc,values = read(Path(sys.argv[1]))
    main = panel(values,enc,2)
    broader = panel(values,enc,1)
    print('same pair IDs after relaxing votes',set(main)==set(broader))
