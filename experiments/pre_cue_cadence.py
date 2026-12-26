"""Can the last four listed marks alone rank a matched ending? See pre-cue-cadence.md."""
from bisect import bisect_left
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from trio_offsets import GROUPS, load, reference
from pre_cue_check import history, labels

CLICKS = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
SECOND = 1_000_000


def records(path, meta):
    h = sha256()
    by_tag = {('"'+name+'"').encode(): tag for tag,(name,_) in meta.items()}
    assert len(by_tag)==len(meta)
    values = {k:[] for k in meta}
    with open(path,'rb') as f:
        header = next(f)
        h.update(header)
        assert b'sss' in header and b'tag' in header
        for line in f:
            h.update(line)
            _,t,k,_ = line.split()
            if k in by_tag:
                values[by_tag[k]].append(round(float(t)*SECOND))
    if h.hexdigest()!=CLICKS:
        raise ValueError('expected S429C clall.txt')
    print('tag lists available',sum(bool(v) for v in values.values()),'of',len(meta))
    return {k:tuple(sorted(set(v))) for k,v in values.items()}


def recent(ts, cut):
    stop = bisect_left(ts,cut)
    if stop < 4:
        return None
    a,b,c,d = ts[stop-4:stop]
    if a < cut-12*SECOND or cut-d > 2*SECOND:
        return None
    small,mid,large = sorted((b-a,c-b,d-c))
    if small<300000 or large>2*SECOND:
        return None
    return cut-d,mid


def checked(ts, cut):
    v = recent(ts,cut)
    assert v == history(ts,cut)
    prefix = ts[:bisect_left(ts,cut)]
    assert recent(prefix,cut)==v==recent(prefix+(cut,cut+1,cut+SECOND),cut)
    return v


def prepare(rdata, clall):
    meta = {}
    data = load(rdata,meta)
    original = reference(data)
    lists = records(clall,meta)
    pairs = []
    for group,rows in enumerate(original):
        for a,b,i,j,k,y,z in rows:
            t = data[a][2][i-1]
            runs = data[b][3]
            c = t - runs[j-1][0] + runs[k-1][0]
            assert labels(runs,j,k,t) == (c,y,z)
            origin = meta[b][1]
            pairs.append((group,y,z,lists[b],1000*t-origin,1000*c-origin))
    assert len(pairs)==54
    assert Counter(y-z for _,y,z,*_ in pairs)=={-1:5,0:39,1:10}
    return pairs


def assess(pairs, lead=0, timely=False):
    table = []
    for g,y,z,ts,t,c in pairs:
        a,b = checked(ts,t-lead),checked(ts,c-lead)
        if timely:
            a,b = (v if v and 2*v[0]<=3*v[1] else None for v in (a,b))
        table.append((g,y,z,a,b))
    return table


def support(table):
    print('group n D passBoth Dpass neither exposedOnly controlOnly Dmiss discordPass discordAll')
    for g,tags in list(enumerate(GROUPS))+[(None,('total',))]:
        rows = [v for v in table if g is None or v[0]==g]
        counts = Counter((bool(a),bool(b)) for _,_,_,a,b in rows)
        diff = [y-z for _,y,z,a,b in rows]
        selected = [y-z for _,y,z,a,b in rows if a and b]
        print(tags[0][:3] if g is not None else 'total',len(rows),sum(diff),
              len(selected),sum(selected),counts[False,False],counts[True,False],
              counts[False,True],sum(diff)-sum(selected),
              sum(map(abs,selected)),sum(map(abs,diff)))

def rank(table):
    cells = {g:[] for g in range(len(GROUPS))}
    for g,y,z,a,b in table:
        if y==z or not (a and b):
            continue
        # +1 for correct, 0 for tied, -1 for incorrect.
        margin = (a[0]*b[1]-b[0]*a[1])*(y-z)
        credit = Fraction(1+(margin>0)-(margin<0),2)
        assert credit == (1 if Fraction(*a)*(y-z)>Fraction(*b)*(y-z)
                          else 0 if Fraction(*a)*(y-z)<Fraction(*b)*(y-z)
                          else Fraction(1,2))
        cells[g].append((credit,y))
    totals,means = [],[]
    print('group discordant ownWins ownTies ownLosses cueWins delta')
    own = cue = n = 0
    for g, entries in cells.items():
        if not entries:
            continue
        n += len(entries)
        credits = Counter(v[0] for v in entries)
        c = sum(v[1] for v in entries)
        o = sum(v[0] for v in entries)
        totals.append(o-c)
        means.append((o-c)/len(entries))
        own += o
        cue += c
        print(GROUPS[g][0][:3],len(entries),credits[1],credits[Fraction(1,2)],credits[0],c,o-c)
    pooled = own-cue
    equal = sum(means)/len(means) if means else None
    omit = [pooled-p for p in totals]
    enough = n>=10 and len(means)>=4
    passes = enough and pooled>=1 and equal>0 and min(omit)>=0
    print('discordant',n,'groups',len(means),'own',own,'cue',cue,'delta',pooled,
          'equal',equal,'drop-one',*omit)
    print('all-15 delta bounds',own-10,own+15-n-10,'support',enough,'passes',passes)

def main(rdata, clall, through='3'):
    if not __debug__ or through not in ('1','2','3'):
        raise ValueError('use assertions and choose stage 1, 2 or 3')
    pairs = prepare(rdata,clall)
    print('PC-01 original cut')
    primary = assess(pairs)
    support(primary)
    if through=='1':
        return
    print('PC-02 primary ranking')
    rank(primary)
    if through=='2':
        return
    for label,alternate in [('one second earlier',assess(pairs,lead=SECOND)),
                            ('neither overdue',assess(pairs,timely=True))]:
        print('PC-03',label)
        support(alternate)
        rank(alternate)


if __name__ == '__main__':
    main(*sys.argv[1:])
