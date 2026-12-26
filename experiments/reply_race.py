"""LC-04. Exact-decimal sweep on a fixed cohort. Compare next onsets on A's clock."""
from collections import Counter
from decimal import Decimal as D
import csv
from pathlib import Path
import sys

from listener_credits import PAIRS, read, rebuild
from reply_allocation import original, race

HALF = D('.5')


def timestamps(path):
    wanted = {'sw'+t[5:] for a,b,_ in PAIRS for t in (a,b)}
    with path.open(encoding='utf-8-sig', newline='') as f:
        for key, row in enumerate(csv.DictReader(f)):
            if row['Tag'] not in wanted:
                continue
            start = D(row['TsTo'])
            n = int(float(row['nClicks']))
            end = start+sum(D(row[f'ICI{j}']) for j in range(1, n))
            yield key, (start,end)


class Order:
    def __init__(self, key, w, data, clock):
        r = w[key]
        a, t = clock[key]
        lag = D(str(r.offset))
        self.strict = r.strict
        self.date = r.cue.tag[:-1]
        self.sign = 1 if r.cue.tag in {a for a,_,_ in PAIRS} else -1
        self.a_times = [(clock[u.key][0]-t, u.key) for u in r.stream if u.key not in r.disputed
                        and 0 < clock[u.key][0]-t <= 10]
        self.b_times = [clock[v.key][0]-lag-t for v in r.possible
                        if -HALF <= clock[v.key][0]-lag-t <= 10+HALF]
        self.stop = min((dt for dt,_ in self.a_times), default=D('Infinity'))
        self.a_inside = any(a < clock[u.key][0] <= t for u in r.stream if u.key != key)
        self.running = any(clock[u.key][0] <= t < clock[u.key][1] for u in r.stream if u.key != key)
        self.flag = False
        for b in data[r.partner]:
            if b.own:
                start,end = clock[b.key]
                self.running |= start-lag <= t < end-lag
                self.flag |= start-lag <= t and end-lag >= a-1

    def cuts(self):
        for b in self.b_times:
            for boundary in (0, 10, self.stop):
                shift = (b-boundary)*self.sign
                if abs(shift) <= HALF:
                    yield shift

    def events(self, shift):
        b = min((dt-self.sign*shift for dt in self.b_times if 0 < dt-self.sign*shift <= 10),
                default=D('Infinity'))
        if b.is_infinite():
            return ('none' if self.stop.is_infinite() else 'Aonly'), False, []
        if b < self.stop:
            return 'Bfirst', False, []
        return 'AthenB', b == self.stop, [key for t,key in self.a_times if t <= b]


def summarize(label, records):
    gaps = []
    for flag in (True,False):
        subset = [v for v in records.values() if v.strict == flag]
        times = [r.events(0) for r in subset]
        types = Counter(x[0] for x in times)
        before = [k for _,_,ks in times for k in ks]
        print(label, 'strict' if flag else 'loose-only', len(subset), dict(types),
              'ties', sum(t for _,t,_ in times), 'Bfirst with overlapping A start',
              sum(row.a_inside and event[0]=='Bfirst' for row,event in zip(subset,times)))
        if label == 'all':
            print(' Intervening A: occurrences, distinct, distinct eligible', len(before),
                  len(set(before)), len(set(before)&records.keys()))
        gaps.append([(types['Bfirst']+types['AthenB'])/len(subset), types['Bfirst']/len(subset),
                     types['AthenB']/len(subset)])
    print('  Strict minus loose-only: any B, B first, A then B', [round(x-y,6) for x,y in zip(*gaps)])


def sweep(records):
    n1 = sum(r.strict for r in records.values())
    n0 = len(records)-n1
    lower,upper = [0,0],[0,0]
    for day in sorted({r.date for r in records.values()}):
        group = [r for r in records.values() if r.date == day]
        cuts = sorted({-HALF,D(0),HALF} | {x for r in group for x in r.cuts()})
        points = sorted(cuts+[(a+b)/2 for a,b in zip(cuts,cuts[1:])])
        values = []
        for shift in points:
            # Numerator over the fixed full-cohort denominator n1*n0.
            out = [0,0]
            for r in group:
                name = r.events(shift)[0]
                weight = n0 if r.strict else -n1
                if name in ('Bfirst','AthenB'):
                    out[0] += weight
                if name == 'Bfirst':
                    out[1] += weight
            values.append(out)
        print(day, 'offset points',len(points), 'distinct pairs of gap numerators', len(set(map(tuple,values))))
        for k in [0,1]:
            lower[k] += min(v[k] for v in values)
            upper[k] += max(v[k] for v in values)
    for j,label in enumerate(['any B','B first']):
        print(label, 'range', round(lower[j]/(n1*n0),6),round(upper[j]/(n1*n0),6))


def main(paths):
    data, depth = read(*paths)
    w,_ = rebuild(data, depth)
    clock = dict(timestamps(paths[0]))
    records = {key:Order(key,w,data,clock) for key in w}
    for label, expected, positive in [('window',original(w),{'Bfirst','AthenB'}),
                                       ('Bfirst',race(w,False),{'Bfirst'})]:
        observed = {i for i,r in records.items() if r.events(0)[0] in positive}
        print(label, 'float vs decimal discrepancies',len(expected ^ observed))
        assert observed == expected
    summarize('all',records)
    summarize('no concurrent', {i:r for i,r in records.items() if not r.running})
    summarize('no B flag', {i:r for i,r in records.items() if not r.flag})
    sweep(records)


if __name__ == '__main__':
    main(list(map(Path,sys.argv[1:])))
