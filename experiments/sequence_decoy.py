"""LC-06. Count whole linked sequences under coherent offset perturbations."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

from listener_credits import PAIRS, read, rebuild
from local_order import aligned
from reply_race import timestamps


def mapping(data, dates, shift, tolerance):
    links = []
    for a,b,lag in PAIRS:
        if a[:-1] not in dates:
            continue
        for x,y,delta in [(a,b,lag+shift),(b,a,-lag-shift)]:
            outside = [d for d in data[y] if not d.own]
            for u in data[x]:
                if u.own:
                    links.extend((u,v) for v in outside if abs(v.start-u.start-delta) <= tolerance+1e-10
                                 and aligned(u,v))
    degree = Counter(r.key for pair in links for r in pair)
    return {u.key:v for u,v in links if degree[u.key]==degree[v.key]==1}


def classify(w,clock,paired,details=False):
    result = Counter()
    days = Counter()
    for r in w.values():
        if not r.answers():
            continue
        cue = r.cue
        b = r.answers()[0]
        t = clock[cue.key][1]
        a = next((v for v in r.stream if v.key not in r.disputed and 0 < clock[v.key][0]-t <= 10), None)
        events = [cue,b]+([a] if a else [])
        label = 'race' if a else 'alone'
        days[cue.tag[:-1],label,'total'] += 1
        if not all(u.key in paired for u in events):
            continue
        result[label+'Linked'] += 1

        def on(tag):
            seen = [clock[u.key if u.tag == tag else paired[u.key].key] for u in events]
            if not all(0 < v[0]-seen[0][1] <= 10 for v in seen[1:]):
                return None
            if not a:
                return 'alone'
            if seen[1][0] == seen[2][0]:
                return None
            return 'B' if seen[1][0] < seen[2][0] else 'A'

        answer = on(cue.tag)
        if answer is None or answer != on(b.tag):
            continue
        days[cue.tag[:-1],label,'both'] += 1
        result[label+'Both'] += 1
        if all(v.similar(paired[v.key]) for v in events):
            result[label+'Strict'] += 1
        if a:
            nominal = 'B' if b.start < a.start+r.offset else 'A'
            if nominal != answer:
                result[nominal+'to'+answer] += 1
                if all(v.similar(paired[v.key]) for v in (a,b)):
                    result['switchStrictNext'] += 1
    if details:
        for day in sorted({k[0] for k in days}):
            print(day, 'both/total', *(f'{s} {days[day,s,"both"]}/{days[day,s,"total"]}' for s in ('race','alone')))
    return [result[k] for k in COLUMNS]


COLUMNS = ['raceLinked','raceBoth','raceStrict','aloneLinked','aloneBoth','aloneStrict',
           'AtoB','BtoA','switchStrictNext']


if __name__ == '__main__':
    paths = list(map(Path,sys.argv[1:]))
    data,p = read(*paths)
    w,_ = rebuild(data,p)
    dates = {r.cue.tag[:-1] for r in w.values()}
    clock = dict(timestamps(paths[0]))
    for tolerance in (.05,.1,1.):
        print('Tolerance',tolerance,'shift',*COLUMNS)
        decoys = []
        for shift in [0]+[x for x in range(-10,11) if abs(x)>=2]:
            pairs = mapping(data,dates,shift,tolerance)
            row = classify(w,clock,pairs,not shift)
            print(shift,*row)
            if shift:
                decoys.append(row[:6])
        print('Decoy mean',*np.round(np.mean(decoys,0),3))
        print('Decoy max',*np.max(decoys,0))
