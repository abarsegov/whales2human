"""Past-only warning check on annotated S05 onsets from one encounter."""
from collections import Counter, defaultdict, deque
from decimal import Decimal
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from onset_warning_check import check, frontier

SHA = 'b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625'
NAMES = ['spanChange','lastChange','medianChange','span','last','median']


def recordings(path):
    if sha256(Path(path).read_bytes()).hexdigest()!=SHA:
        raise ValueError('unexpected supplement')
    series = defaultdict(list)
    with ZipFile(path) as f:
        # The pinned sheet uses a shared-string key for each recording.
        for _,row in ET.iterparse(f.open('xl/worksheets/sheet1.xml')):
            if not row.tag.endswith('}row') or int(row.attrib['r'])<3:
                continue
            cells = {c.get('r').rstrip('0123456789'):c for c in row.findall('{*}c')}
            key = cells['A']
            assert key.get('t')=='s'
            series[int(key.findtext('{*}v'))].append(Decimal(cells['D'].findtext('{*}v')))
            row.clear()
    unit = 10**max(-t.as_tuple().exponent for seq in series.values() for t in seq)
    records = {k:[int(t*unit) for t in sorted(seq)] for k,seq in series.items()}
    assert len(records)==17 and sum(map(len,records.values()))==5731
    return records,60*unit


def summary(a,b,c):
    return a+b+c,c,a+b+c-min(a,b,c)-max(a,b,c)


def history(ts,limit):
    # Yield a score from the running history before inspecting the successor.
    last = deque(maxlen=6)
    for i in range(1,len(ts)):
        gap = ts[i]-ts[i-1]
        if gap>limit:
            last.clear()
            continue
        last.append(gap)
        if len(last)==6:
            a,b,c,d,e,f = last
            early = summary(a,b,c)
            late = summary(d,e,f)
            yield i,tuple(y-x for x,y in zip(early,late)),late,0 in last


def prepare(path):
    records,limit = recordings(path)
    audit = check(records,limit)
    rows,counts = [],Counter()
    for rec,ts in records.items():
        for i,change,level,tied in history(ts,limit):
            y = int(ts[i+1]-ts[i]>limit) if i+1<len(ts) else None
            assert audit.pop((rec,i))==(y,change,level)
            rows.append((rec,ts[i],y,change+level,tied))
            counts[y] += 1
    assert not audit and counts[1]==11
    print('OW-01 all excluded eligible known positive negative censored tiedHistory')
    print(5731,5731-len(rows),len(rows),counts[0]+counts[1],counts[1],counts[0],
          counts[None],sum(v[-1] for v in rows))
    return rows,limit


def fixed(rows,label,wait=None):
    print(label,'score TP FP FN TN alertedUnknown')
    for j,name in enumerate(NAMES[:3]):
        lock = {}
        out = Counter()
        for rec,t,y,vals,_ in rows:
            issue = vals[j]>0 and (rec not in lock or t>lock[rec])
            if issue and wait is not None:
                lock[rec] = t+wait
            out[issue,y] += 1
        print(name,out[True,1],out[True,0],out[False,1],out[False,0],out[True,None])


def initial(path):
    rows,limit = prepare(path)
    fixed(rows,'rising')
    fixed([v for v in rows if not v[-1]],'noZeroIntervals')
    return rows,limit


def sweep(rows,j):
    # Count a whole tie at once. No numerical cut points are fitted or saved.
    bins = defaultdict(Counter)
    for _,_,y,scores,_ in rows:
        bins[scores[j]][y] += 1
    totals = Counter()
    yield 0,0,0
    for score in sorted(bins,reverse=True):
        totals.update(bins[score])
        yield totals[1],totals[0],totals[None]


def analyze(rows):
    n = sum(v[2]==1 for v in rows)
    need = (9*n+9)//10
    assert need>0
    result = []
    for j in range(6):
        steps = list(sweep(rows,j))
        best = {}
        for hits,fp,_ in steps:
            best.setdefault(hits,fp)
        pairs = [(s[j],y) for _,_,y,s,_ in rows if y is not None]
        assert best==frontier(pairs)
        eligible = [(h,f,u) for h,f,u in steps if h>=need]
        least = min(f for h,f,u in eligible)
        precision = max(Q(h,h+f) for h,f,u in eligible)
        affordable = max(h for h,f in best.items() if f<=10*h)
        optimistic = max(Q(h+u,h+u+f) for h,f,u in eligible)
        assert (affordable>=need)==(precision>=Q(1,11))
        result.append((least,precision,affordable,optimistic))
    return n,need,result


def display(rows):
    n,need,result = analyze(rows)
    print('OW-02 positive',n,'need',need,'score minFP maxPrecisionPct maxHitsWithinBudget passes')
    for name,(fp,precision,hits,_) in zip(NAMES,result):
        print(name,fp,f'{float(100*precision):.5f}',hits,hits>=need)
    return result


def stress(rows,limit,result):
    fixed(rows,'OW-03 lockout',limit)
    print('known hits still required 10, all alerted censored rows counted as hits')
    print('score bestPossiblePrecisionPct')
    for name,(_,_,_,optimistic) in zip(NAMES,result):
        print(name,f'{float(100*optimistic):.5f}')
    print('omit one contributing recording: remaining positives needed',
          'then minFP/maxPrecisionPct/maxHitsWithinBudget in the same score order')
    groups = sorted({r for r,_,y,*_ in rows if y==1})
    assert len(groups)==5
    for i,group in enumerate(groups,1):
        n,need,rest = analyze([v for v in rows if v[0]!=group])
        print('omit',i,n,need,
              *(f'{fp}/{float(100*p):.4f}/{h}' for fp,p,h,_ in rest))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('enable assertions')
    data,limit = initial(sys.argv[1])
    stress(data,limit,display(data))
