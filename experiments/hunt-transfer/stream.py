"""FL132. Rebuild #3659 from its protocol, then restrict the source stream."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from dataclasses import dataclass
from hashlib import file_digest
from itertools import permutations
from math import fsum,isfinite,inf
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import arrival

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
OFFSETS = ({"sw03_253a":0,"sw03_253b":582.55,"sw03_253c":2363.91},
           {"sw18_140a":0,"sw18_140b":2093.46},
           {"sw21_215a":0,"sw21_215b":13570.05})
# Flow and loss columns of output.txt at d22eb8ddfb51c35f613252ab1f4021aee46315c5
EXPECTED = [
    ["253a",0,7801,218,124,11,83,30,53,5,48,1256.03997,1243.20902,12.83095],
    ["253a",120,7801,217,132,10,75,26,49,3,46,1006.57015,1013.909,-7.33885],
    ["253b",0,7801,227,126,13,88,25,63,5,58,1387.83133,1373.13506,14.69628],
    ["253b",120,7801,226,131,15,80,25,55,1,54,1534.05436,1539.19105,-5.13669],
    ["253c",0,7080,137,77,20,40,16,24,1,23,1460.98373,1444.75242,16.23131],
    ["253c",120,7080,138,81,13,44,19,25,0,25,2324.12773,2268.15572,55.97201],
    ["140a",0,5306,173,76,14,83,17,66,5,61,1989.57471,1957.02722,32.54749],
    ["140a",120,5306,173,85,9,79,17,62,4,58,1952.82816,1995.44424,-42.61608],
    ["140b",0,5306,164,69,19,76,12,64,2,62,2100.88939,2085.29981,15.58958],
    ["140b",120,5306,163,72,13,78,10,68,2,66,2565.28302,2561.2886,3.99442],
    ["215a",0,6025,21,15,1,5,1,4,1,3,3021.5632,3077.61361,-56.05041],
    ["215a",120,6025,21,17,2,2,0,2,0,2,612.95896,670.31498,-57.35603],
    ["215b",0,6025,30,17,2,11,1,10,0,10,6098.33867,5977.34746,120.9912],
    ["215b",120,6025,30,19,1,10,0,10,1,9,1111.95663,1099.60626,12.35036],
]


class Stream:
    def __init__(self,rows,delta):
        t,self.z = np.array(sorted(rows)).T
        self.t = t+delta
        self.beginnings = self.t[np.r_[True,np.diff(self.t)>=480]]
        self.events = arrival.ends(self.t)
        self.flags = []
        length = 0
        for j,dt in enumerate(np.diff(self.t),1):
            length = length+1 if dt<.1 else 0
            if length==10:
                self.flags.append(self.t[j])

    def history(self,u):
        return self.beginnings[bisect_left(self.beginnings,u)-1]

    def depth(self,u):
        i = bisect_left(self.t,u)-1
        return float(self.z[i]) if i>=0 and self.t[i]>=u-10 else float('nan')

    def active(self,g):
        return bisect_left(self.flags,g)>bisect_left(self.flags,g-60)


def read(path):
    with path.open('rb') as f:
        assert file_digest(f,'sha256').hexdigest()==SHA
    rows = {k:[] for d in OFFSETS for k in d}
    with path.open() as f:
        next(f)
        for line in f:
            _,t,tag,z = line.split()
            k = tag[1:-1]
            if k in rows:
                rows[k].append((float(t),float(z)))
    return [{k[-4:]:Stream(rows[k],delta) for k,delta in d.items()} for d in OFFSETS]


def prefix_rule(a,g):
    c = g-5
    # Derive directly from observed marks, including partial runs.
    t = list(map(float,a.t[bisect_left(a.t,g-13):bisect_right(a.t,c)]))
    ends = [e for e in arrival.ends(t) if e>g-10]
    known = [e for e in ends if arrival.risk(t,e,c)=='none']
    sure = [e for e in ends if e<=g-7]
    # Later marks used for assertions only.
    actual = a.events[bisect_right(a.events,g-10):bisect_right(a.events,c)]
    assert set(sure)<=set(known)<=set(actual)
    assert known==[e for e in actual if arrival.risk(t,e,c)=='none']
    return actual,known,sure


@dataclass(frozen=True)
class Issue:
    g: float
    sender: str
    h: float
    error: float

    @property
    def gain(self):
        return 4*self.error-4

    @property
    def key(self):
        return self.g,self.sender


def comparison(pool,g,features):
    def distance(entry):
        t,x,_ = entry
        return (sum(abs(a-b) for a,b in zip(features,x)),-t)
    available = [x for x in pool if x[0]+60<=g and isfinite(x[2])]
    if len(available)<5:
        return None
    return mean(x[2] for x in sorted(available,key=distance)[:5])


def grid(a,b):
    start,end = max(a.t[0],b.t[0])+70,min(a.t[-1],b.t[-1])
    for i in range(int((end-start)//5)+1):
        g = float(start+5*i)
        if g<=end:
            yield g


def candidate(a,b,g):
    x,y = a.depth(g-5),b.depth(g)
    y1,y2 = b.depth(g-60),b.depth(g-20)
    ha,hb = a.history(g-5),b.history(g)
    if not (g-5-ha>=60 and g-hb>=60 and x>=200 and y>=200 and abs(x-y)>=30
            and isfinite(y1) and isfinite(y2)):
        return None
    side = 1 if x>y else -1
    return (ha,hb,side,b.active(g)),(y,y-y1,y-y2,x)


def build(panel,who):
    b = panel[who]
    marks = defaultdict(list)
    flow = {k:[0,0,0,0] for k in ['source','late','cert','sure']}
    for name,a in panel.items():
        if name==who:
            continue
        pool = defaultdict(list)
        for g in grid(a,b):
            ha = a.history(g-5)
            actual,known,sure = prefix_rule(a,g)
            past = a.events[bisect_right(a.events,g-130):bisect_right(a.events,g-125)]
            for e in past:
                assert arrival.audit(a.t,g-120,float(e),g-120)[:2]==('none',True)
            triggers = dict(source=actual,late=past,cert=known,sure=sure)
            selected = []
            for k,events in triggers.items():
                flow[k][0] += 1
                if any(e>=ha for e in events):
                    selected.append(k)
                    flow[k][1] += 1
            x = candidate(a,b,g)
            if x is None:
                for k in selected:
                    flow[k][2] += 1
                continue
            group,features = x
            rows = pool[group]
            forecast = comparison(rows,g,features) if selected else None
            # For previous training rows u, the outcome is only read once u+60<=g.
            y = b.depth(g+60)-features[0]
            rows.append((g,features,y))
            for k in selected:
                if forecast is None:
                    flow[k][3] += 1
                else:
                    marks[k].append(Issue(g,name,group[1],group[2]*(y-forecast)))
    return {k:take(v,marks[k]) for k,v in flow.items()}


def take(flow,marks):
    accepted = {}
    last = -inf
    for row in sorted(marks,key=lambda x:x.key):
        if row.g-last>=60:
            accepted[row.key] = row
            last = row.g
    good = {key:r for key,r in accepted.items() if isfinite(r.error)}
    assert flow[1]==flow[2]+flow[3]+len(marks)
    counts = flow+[len(marks),len(marks)-len(accepted),len(accepted),len(accepted)-len(good),len(good)]
    return counts,accepted,good


def losses(rows):
    if not rows:
        return [float('nan')]*3
    a,b = [mean((r.error-c)**2 for r in rows.values()) for c in (0,2)]
    change = mean(r.gain for r in rows.values())
    assert abs(a-b-change)<1e-8
    return [a,b,change]


def verify(all_data):
    fail = []
    for who,delay,*numbers in EXPECTED:
        k = 'late' if delay else 'source'
        flow,_,good = all_data[who][k]
        if flow!=numbers[:9] or max(abs(a-b) for a,b in zip(losses(good),numbers[9:]))>5.01e-6:
            fail.append((who,k,flow,losses(good)))
    assert not fail,fail
    print('original 14 flows and 42 scores match within display precision')


def gains(rows,h):
    return losses({i:r for i,r in rows.items() if r.h!=h})[-1]


def compare(out,who):
    late = out['late'][2]
    for label in ('source','late','cert','sure'):
        counts,issued,good = out[label]
        omit = sorted({x.h for d in (good,late) for x in d.values()})
        g = [gains(good,h) for h in omit]
        d = [a-gains(late,h) for a,h in zip(g,omit)]
        numbers = [*losses(good),losses(good)[2]-losses(late)[2]]
        print(who,label,*counts,*('%.6f'%z for z in numbers+[min(g),max(g),min(d),max(d)]),
              'pass',min(numbers[2:])>0,'robust',min(numbers[2:]+g+d)>0)
        if label not in ('cert','sure'):
            continue
        _,ref,cases = out['source']
        assert all(good[k]==cases[k] for k in good.keys()&cases.keys())
        print('split',who,label,end=' ')
        for keys in (issued.keys()&ref.keys(),ref.keys()-issued.keys(),issued.keys()-ref.keys()):
            vals = [cases[k].gain if k in cases else good[k].gain for k in keys
                    if k in cases or k in good]
            print(len(keys),len(vals),'%.5f'%fsum(vals),end=' | ')
        print('end')


def reconstruct(path):
    return {who:build(panel,who) for panel in read(path) for who in panel}


def main(path):
    results = reconstruct(path)
    verify(results)
    print('tag policy grid cue excluded under5 supported overlap issued missing scored',
          'base adjusted gain vs120 omit range vs120 range')
    print('split shared removed replacement each as issues scored sum_gain')
    for who,out in results.items():
        compare(out,who)


if __name__=='__main__':
    main(Path(sys.argv[1]))
