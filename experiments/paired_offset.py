"""PO-01 | python -IB paired_offset.py S19A_CSV | standard library only."""
from collections import Counter,defaultdict
from csv import DictReader
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations,pairwise
from pathlib import Path
from statistics import median,mean
import sys

PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
S = 10**9
MS = 10**6
KNOWN = '2014-119'


@dataclass(frozen=True)
class Call:
    row: int
    tag: str
    date: str
    rec: str
    start: int
    gaps: tuple
    pulses: tuple


def ticks(v):
    return round(Decimal(v or '0')*S)


def pulse(v):
    a = Decimal(v or '0')
    return F(a) if a.is_finite() and a>0 and a!=65535 else None


def read(path):
    assert __debug__ and sha256(path.read_bytes()).hexdigest()==PIN
    tags = defaultdict(list)
    with path.open(encoding='utf8',newline='') as fp:
        for row,r in enumerate(DictReader(fp),2):
            n,t = int(r['nClicks']),r['Tag']
            gaps = tuple(ticks(r[f'ICI{i}']) for i in range(1,n)) if 4<=n<=41 else ()
            c = Call(row,t,r['Date'][-4:]+'-'+t[2:5],r['REC'],ticks(r['TsTo']),
                     gaps if gaps and min(gaps)>0 else (),
                     tuple(pulse(r[f'IPI{i}']) for i in range(1,min(40,n)+1)))
            tags[t].append(c)
    for seq in tags.values():
        seq.sort(key=lambda r:(r.start,r.row))
    return tags


def links(tags,ms):
    provisional = []
    reciprocal = 0
    for left,right in combinations(sorted(tags),2):
        if tags[left][0].date!=tags[right][0].date:
            continue
        indexed = defaultdict(list)
        for b in tags[right]:
            if b.gaps:
                indexed[len(b.gaps)].append(b)
        edges = [(a,b) for a in tags[left] for b in indexed[len(a.gaps)]
                 if max(abs(j-k) for j,k in zip(a.gaps,b.gaps))<=ms*MS]
        degree = Counter(x.row for pair in edges for x in pair)
        unique = [(a,b) for a,b in edges if degree[a.row]==degree[b.row]==1]
        reciprocal += len(unique)
        supported = set()
        for (i,(a,b)),(j,(c,d)) in combinations(enumerate(unique),2):
            dl,dr = c.start-a.start,d.start-b.start
            if max(abs(dl),abs(dr))<=60*S and abs(dl-dr)<=100*MS:
                supported.update([i,j])
        provisional.extend(p for i,p in enumerate(unique) if i in supported)
    degree = Counter(r.row for p in provisional for r in p)
    kept = defaultdict(list)
    for a,b in provisional:
        if degree[a.row]==degree[b.row]==1:
            kept[a.tag,b.tag].append((a,b))
    print('links',ms,'reciprocal',reciprocal,'supported',len(provisional),'kept',sum(map(len,kept.values())))
    return kept


def rows(pair):
    return tuple(x.row for x in pair)


def transitions(tags,links0):
    follow = {}
    for timeline in tags.values():
        count = Counter(r.start for r in timeline)
        for a,b in pairwise(timeline):
            if count[a.start]!=1 or count[b.start]!=1 or not (a.rec and a.rec==b.rec):
                continue
            if sum(a.gaps)<b.start-a.start<=15*S:
                follow[a.row] = b.row
    for key,pairs in links0.items():
        frozen = {rows(u):u for u in pairs}
        for a,b in pairs:
            q = frozen.get((follow.get(a.row),follow.get(b.row)))
            if q and abs((q[0].start-a.start)-(q[1].start-b.start))<=20*MS:
                yield key,((a,b),q)


def marks(pair,k):
    return [v for v in zip(*(a.pulses[k::2] for a in pair)) if None not in v]


def med(v,j):
    return median(p[j] for p in v)


def evaluate(test):
    odd,even = [[marks(pair,k) for pair in test] for k in range(2)]
    if min(map(len,odd+even))<2:
        return
    changed = [abs(med(odd[1],i)-med(odd[0],i))>=F(1,5) for i in [0,1]]
    options = []
    for j,v in enumerate(odd):
        a,b = med(v,0),med(v,1)
        lo = int(b<a)
        if a!=b and F(44,100)<=median(t[lo]/t[1-lo] for t in v)<=F(56,100):
            options.append((j,lo))
    if len(options)!=1:
        return
    j,lo = options[0]
    if not F(9,10)<=median(t[lo]/t[1-lo] for t in odd[1-j])<=F(11,10):
        return
    if all(changed):
        print('unscored both',test[0][0].date,*rows(test[0]),*rows(test[1]))
    if not changed[lo] or changed[1-lo]:
        return
    return j,lo,odd[j],even[j]


def offset(v,lo):
    return median(w[1-lo]-w[lo] for w in v)


def error(v,lo,add=0,mul=1):
    return mean(abs(w[1-lo]-mul*w[lo]-add) for w in v)


def baseline(test,case):
    j,lo,odd,even = case
    return (error(even,lo),error(even,lo,mul=2),error(even,lo,offset(odd,lo)))


def donors(pool,test,lo):
    blocked = {a.row for pair in test for a in pair}
    groups = {'all':[],'far':[],'close':[]}
    for link in pool:
        if blocked.intersection(rows(link)):
            continue
        v = marks(link,0)
        if len(v)<2:
            continue
        distance = [[abs(x.start-y.start) for x,y in zip(link,pair)] for pair in test]
        d = offset(v,lo)
        groups['all'].append(d)
        if min(map(min,distance))>60*S:
            groups['far'].append(d)
        if min(map(max,distance))<=60*S:
            groups['close'].append(d)
    return groups


def cohort(tags,ms):
    pools = links(tags,ms)
    pairs = list(transitions(tags,pools))
    assert len(pairs)=={2:171,1:190}[ms]
    chosen = []
    for key,test in pairs:
        opt = evaluate(test)
        if not opt:
            continue
        known = test[0][0].date==KNOWN
        losses = baseline(test,opt)
        expected = (1450,242,50) if known else {2:(1181,1214,661),1:(842,1483,858)}[ms]
        assert all(abs(x-F(y,1000))<=F(1,2000) for x,y in zip(losses,expected))
        chosen.append((key,test,opt,losses))
    assert sum(test[0][0].date!=KNOWN for key,test,opt,v in chosen)==1 and len(chosen)==3
    print('check tolerance',ms,'transitions',len(pairs),'scored',len(chosen),'known 2','published errors agree')
    return chosen,pools


def show(cohort0):
    chosen,pools = cohort0
    primary = set()
    for key,test,opt,losses in chosen:
        j,lo,odd,even = opt
        tag = test[j][lo]
        if tag.date!=KNOWN:
            primary.add((tag.date,rows(test[j])))
        print('case',tag.date,'transition',*rows(test[0]),*rows(test[1]),'target',*rows(test[j]),
              'predict from',tag.tag,'same odd offset',f'{float(offset(odd,lo)):+.6f}')
        print('base raw double same',*(f'{float(z):.6f}' for z in losses))
        for label,v in donors(pools[key],test,lo).items():
            if len(v)<3:
                print('fit',label,len(v),'insufficient')
                continue
            d = median(v)
            loss = error(even,lo,d)
            ok = losses[0]-loss>=F(1,10) and loss-losses[2]<=F(1,10)
            print('fit',label,len(v),'offset',f'{float(d):+.6f}','error',f'{float(loss):.6f}','passes',ok)
    dates = len({d for d,_ in primary})
    assert len(primary)<6 or dates<2
    print('decision inconclusive distinct primary targets',len(primary),'dates',dates)


if __name__=='__main__':
    tags = read(Path(sys.argv[1]))
    groups = [cohort(tags,ms) for ms in [2,1]]
    for ms,g in zip([2,1],groups):
        print('tolerance',ms)
        show(g)
