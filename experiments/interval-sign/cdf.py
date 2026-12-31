"""FL114. Time to the next listed tag-role click, including row changes."""
from bisect import bisect_right
from collections import Counter,defaultdict
from dataclasses import dataclass,replace
from decimal import Decimal
from math import fsum
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from support import decode,load_inputs

BLOCKS = ('061','078+085+090','091+097+119','100+114+133+134','106','115')
ARMS = ('E','A','B','D','S')
H = .6


@dataclass
class Trial:
    day: str
    block: str
    x: tuple
    inferred: int|None
    within: float
    across: float


def panel(args):
    s,original,(groups,linked,conflicts) = load_inputs(args)
    mapping = {s.DATES[d]:b for b in BLOCKS for d in b.split('+')}
    lookup = {c.line:g for g in groups for c in g}
    trials,counts = [],Counter()
    for case in original:
        g = lookup[case.b]
        t = Decimal(case.t)
        assert all(r.rec==case.rec for r in g)
        pre = [replace(r,times=[v for v in r.times if v<=t],complete=False)
               for r in g if r.times[0]<=t]
        issued = [c for c in s.opportunities([pre],linked,conflicts) if c.b==case.b]
        assert len(issued)==1
        tmp = issued[0]
        assert (tmp.a,tmp.k,tmp.h,tmp.t,tmp.features)==(case.a,case.k,case.h,case.t,case.features)

        ordered = sorted((v,r.line) for r in g if r.role==1 for v in r.times)
        pos = bisect_right([v for v,i in ordered],t)
        limit = t+s.HORIZON
        when = min(limit,ordered[pos][0]) if pos<len(ordered) else limit
        # Reverse visit, replacing the running answer as earlier marks appear.
        check = limit
        for r in reversed(g):
            if r.role==1:
                for v in reversed(r.times):
                    if t<v<check:
                        check = v
        assert check==when
        y = float(when-t)
        assert 0<y<=case.y<=H
        lines = {r.line for r in g if r.role==1 and when in r.times} if when<limit else set()
        if lines:
            counts['next'] += 1
            counts['tied_role1'] += len(lines)>1
            counts['endpoint_linked'] += bool(lines&linked)
            counts['endpoint_disputed'] += bool(lines&conflicts)
            counts['other_within_1ms'] += any(abs(v-when)<=s.MARK for r in g if r.role!=1 for v in r.times)
        if y<case.y:
            assert lines and case.b not in lines
            counts['changed'] += 1
            counts['was_capped'] += int(case.y==H)
            counts['earlier_open_row'] += any(r.line in lines and r.times[0]<=t for r in g)
            counts['new_linked_row'] += bool(lines&linked)
            counts['new_disputed_row'] += bool(lines&conflicts)
        sign = decode(case.features[:-1])
        if sign is not None:
            assert abs(sign*case.features[9]-case.features[10])<1e-9
        trials.append(Trial(case.date,mapping[case.date],case.features,sign,case.y,y))
    assert sum(r.inferred is None for r in trials)==54
    print('parent issued 128 scored 111 dates 10 within-row <600 ms 61 unresolved 54')
    print('cross-row changes',counts['changed'],'from cap',counts['was_capped'],
          'earlier open row',counts['earlier_open_row'],'new linked',counts['new_linked_row'],
          'new disputed',counts['new_disputed_row'])
    print('across <600 ms',counts['next'],'tied role-1 rows',counts['tied_role1'],
          'within 1 ms of other or unknown',counts['other_within_1ms'],
          'linked',counts['endpoint_linked'],'disputed',counts['endpoint_disputed'])
    return trials


def pava(f,width):
    blocks = []
    for i,(val,w) in enumerate(zip(f,width)):
        blocks.append((val*w,w,1))
        while len(blocks)>=2:
            l,a,m = blocks[-2]
            r,b,n = blocks[-1]
            if l/a<=r/b:
                break
            blocks[-2:] = [(l+r,a+b,m+n)]
    return np.array([min(1.,max(0.,v/w)) for v,w,n in blocks for _ in range(n)])


def score(edges,cdf,y):
    left,right = edges[:-1],edges[1:]
    assert np.all((cdf>=0)&(cdf<=1)) and np.min(np.diff(np.r_[0.,cdf,1.]))>=-1e-14
    point = np.maximum(left,np.minimum(right,y))
    loss = ((point-left)@(cdf**2)+(right-point)@((1-cdf)**2))
    mass = np.diff(np.r_[0.,cdf,1.])
    spread = np.abs(edges[:,None]-edges[None,:])
    check = mass@np.abs(edges-y)-.5*mass@spread@mass
    assert abs(loss-check)<1e-9 and abs(mass.sum()-1)<1e-12
    return float(loss),float((cdf[-1]-(y<H))**2)


def fixtures():
    assert np.allclose(pava([-.2,.6,.2,1.2],[1,1,3,1]),[0,.3,.3,1])
    assert np.allclose(pava([1.,.7,0.],[1,1,2]),[.425]*3)
    a = np.array([0.,.2,.6])
    assert abs(score(a,np.array([0.,1.]),.5)[0]-.3)<1e-12
    assert abs(score(a,np.array([0.,.5]),.2)[0]-.1)<1e-12
    assert score(a,np.array([0.,0.]),.6)==(0.,0.)


def vector(r,arm):
    if arm=='A':
        return r.x[:10]
    if arm=='B':
        return r.x
    inferred = (r.inferred or 0)*r.x[9]
    if arm=='D':
        return (*r.x[:10],inferred)
    assert arm=='S'
    return (*r.x[:10],inferred,r.x[10] if r.inferred is None else 0.)


def curves(train,test,field,arm):
    y = np.array([getattr(r,field) for r in train])
    edges = np.unique(np.r_[0.,y,H])
    width = np.diff(edges)
    labels = (y[:,None]<=edges[:-1]).astype(float)
    counts = Counter(r.day for r in train)
    w = np.array([1/(len(counts)*counts[r.day]) for r in train])
    assert abs(fsum(w)-1)<1e-12
    if arm=='E':
        raw = np.tile(w@labels,(len(test),1))
    else:
        x,z = [np.asarray([vector(r,arm) for r in rows]) for rows in (train,test)]
        centre = w@x
        scale = np.sqrt(w@(x-centre)**2)
        scale[scale<1e-10] = 1.
        x,z = (x-centre)/scale,(z-centre)/scale
        root = np.sqrt(w[:,None])
        n = x.shape[1]
        design = np.vstack([root*np.column_stack((np.ones(len(w)),x)),
                            np.sqrt(.05)*np.eye(n+1)[1:]])
        response = np.vstack([root*labels,np.zeros((n,len(width)))])
        beta = np.linalg.lstsq(design,response,rcond=None)[0]
        raw = beta[0]+z@beta[1:]
        # Separate calculation without the augmented intercept column.
        mu = w@labels
        slopes = np.linalg.solve((x.T*w)@x+.05*np.eye(n),(x.T*w)@(labels-mu))
        assert np.max(np.abs(raw-(mu+z@slopes)))<1e-9
    return [(r,*score(edges,pava(line,width),getattr(r,field))) for r,line in zip(test,raw)]


def aggregate(values,by_block=False):
    days = defaultdict(list)
    tag = {}
    for r,v in values:
        days[r.day].append(v)
        tag[r.day] = r.block
    if not by_block:
        return mean(map(mean,days.values()))
    blocks = defaultdict(list)
    for d,vs in days.items():
        blocks[tag[d]].append(mean(vs))
    return mean(map(mean,blocks.values()))


def run(rows,field,details=False):
    out = {}
    for arm in ARMS:
        pred = []
        for held in sorted(set(v.block for v in rows)):
            train = [v for v in rows if v.block!=held]
            test = [v for v in rows if v.block==held]
            assert {v.day for v in test}.isdisjoint(v.day for v in train)
            pred.extend(curves(train,test,field,arm))
        assert len(pred)==len(rows)
        losses = [(r,v) for r,v,b in pred]
        unresolved = [(r,v) for r,v in losses if r.inferred is None]
        out[arm] = (1000*aggregate(losses),1000*aggregate(losses,True),
                    1000*aggregate(unresolved),aggregate([(r,b) for r,v,b in pred]))
    def gains(i):
        return out['A'][i]-out['B'][i],out['D'][i]-out['S'][i]
    if details:
        print(field,'by day ms, by component ms, unresolved by day ms, event Brier')
        for a in ARMS:
            print(a,'%.7f %.7f %.7f %.8f'%out[a])
        for i,m in enumerate(('date','block','unresolved','event')):
            print(m,'A-B %+.8f D-S %+.8f'%gains(i))
    return gains(0),gains(1),max(out['B'][0],out['S'][0])<out['E'][0]


def main(args):
    fixtures()
    rows = panel(args)
    blocks = sorted(set(r.block for r in rows))
    dates = set(r.day for r in rows)
    assert len(blocks)>=4 and len(dates)>=6 and len(rows)>=40 and '061' in blocks
    print('blocks',len(blocks),[(b,sum(r.block==b for r in rows)) for b in blocks])
    print('unresolved dates',len(set(r.day for r in rows if r.inferred is None)))
    same = all(r.across==r.within for r in rows)
    for field in ('across','within'):
        full,weighted,benchmark = run(rows,field,True)
        if field=='across':
            first = full
        elif same:
            assert first==full
        gains = []
        for removed in blocks:
            sub = [r for r in rows if r.block!=removed]
            delta = run(sub,field)[0]
            print('omit',removed,'n',len(sub),'A-B %+.8f D-S %+.8f'%delta)
            gains.extend(delta)
        if field=='across':
            print('primary criterion',min(full)>=1 and min(weighted)>0 and min(gains)>0 and benchmark)
    print('prefixes, endpoints, PAVA, independent predictions and scores verified')


if __name__=='__main__':
    main(sys.argv[1:])
