"""LC-05. Check the same events on both local clocks. No time-shifted margins in the local tests."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import accumulate
from pathlib import Path
import sys

import numpy as np

from listener_credits import PAIRS, read, rebuild
from reply_race import Order, timestamps


def aligned(r, s):
    """Monotone injective match, anchored on one coincident mark."""
    if not r.good or not s.good:
        return False
    x, y = [0.,*accumulate(r.gaps)], [0.,*accumulate(s.gaps)]
    need = max(3, min(len(x),len(y))-1)
    for a in x:
        for b in y:
            i = j = n = 0
            while i < len(x) and j < len(y):
                delta = x[i]-a-y[j]+b
                if abs(delta) <= .020+1e-12:
                    n += 1
                    if n >= need:
                        return True
                    i += 1
                    j += 1
                elif delta < 0:
                    i += 1
                else:
                    j += 1
    return False


def links(data, dates, displacement):
    pairs = []
    for a,b,offset in PAIRS:
        if a[:-1] not in dates:
            continue
        for x,y,lag in [(a,b,offset),(b,a,-offset)]:
            for c in data[x]:
                if not c.own:
                    continue
                for d in data[y]:
                    error = d.start-c.start-lag
                    if not d.own and abs(error-displacement) <= 1 and aligned(c,d):
                        pairs.append((c,d,error))
    deg = Counter(row.key for c,d,_ in pairs for row in [c,d])
    unique = {c.key:d for c,d,_ in pairs if deg[c.key] == deg[d.key] == 1}
    print('link shift',displacement,'edges',len(pairs),'mutually unique',len(unique),
          'ambiguous focal rows',len({c.key for c,_,_ in pairs}-unique.keys()))
    if not displacement:
        for date in sorted(dates):
            residual = [abs(e)*1000 for c,d,e in pairs if c.tag[:-1]==date and c.key in unique and c.similar(d)]
            if residual:
                print(date, 'unique strict links',len(residual),'absolute onset residual ms median/p95/max',
                      np.round(np.quantile(residual,[.5,.95,1]),2))
    return unique, {c.key for c,_,_ in pairs}


def check(w, clock, mapping, linked):
    rows = defaultdict(Counter)
    supported = defaultdict(set)
    for i,r in w.items():
        if not r.answers():
            continue
        b = r.answers()[0]
        a = min((v for v in r.stream if v.key not in r.disputed and
                 0 < clock[v.key][0]-clock[i][1] <= 10), key=lambda v:clock[v.key][0], default=None)
        label = 'B alone' if a is None else ('A first' if a.start+r.offset <= b.start else 'B first')
        group = ('strict' if r.strict else 'loose-only',label)
        events = [r.cue,b]+([a] if a else [])
        missing = {v.key for v in events}-mapping.keys()
        if missing:
            rows[group]['unmatched' if missing-linked else 'ambiguous'] += 1
            continue
        def local(v,tag):
            return clock[v.key if v.tag==tag else mapping[v.key].key]

        def order(tag):
            end = local(r.cue,tag)[1]
            if not all(0 < local(v,tag)[0]-end <= 10 for v in events[1:]):
                return 'boundary'
            if a is None:
                return 'B alone'
            dt = local(a,tag)[0]-local(b,tag)[0]
            return 'tie' if dt == 0 else 'A first' if dt < 0 else 'B first'

        left, right = order(r.cue.tag), order(r.partner)
        if left == right == label:
            rows[group]['both'] += 1
            supported[group].add(b.key)
            if all(v.similar(mapping[v.key]) for v in events[1:]):
                rows[group]['of which strict subsequent'] += 1
        else:
            rows[group]['at A / at B: '+left+' / '+right] += 1
    for g, tally in sorted(rows.items()):
        print(*g, dict(tally),'distinct supported B', len(supported[g]))


def sensitivity(w, data, clock):
    items = {i:Order(i,w,data,clock) for i in w}
    n = sum(r.strict for r in w.values())
    m = len(w)-n
    for ms in [20,50,100]:
        radius = D(ms)/1000
        lo,hi = np.zeros(2),np.zeros(2)
        for day in sorted({r.date for r in items.values()}):
            selected = [r for r in items.values() if r.date==day]
            cuts = sorted({-radius,radius,D(0)}|{x for r in selected for x in r.cuts() if abs(x)<=radius})
            cells = []
            for x in cuts+[(a+b)/2 for a,b in zip(cuts,cuts[1:])]:
                c = Counter()
                for r in selected:
                    c[r.events(x)[0]] += m if r.strict else -n
                cells.append([c['Bfirst']+c['AthenB'],c['Bfirst']])
            lo += np.min(cells,0)
            hi += np.max(cells,0)
        print('ms',ms,'any B and B first ranges', np.round(np.column_stack((lo,hi)).ravel()/(m*n),6))


if __name__ == '__main__':
    paths = list(map(Path,sys.argv[1:]))
    data, pressure = read(*paths)
    w,_ = rebuild(data,pressure)
    clock = dict(timestamps(paths[0]))
    dates = {r.cue.tag[:-1] for r in w.values()}
    for delta in [-5,5,0]:
        mapping, linked = links(data,dates,delta)
    check(w,clock,mapping,linked)
    sensitivity(w,data,clock)
