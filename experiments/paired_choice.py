"""PO-03 | python -IB paired_choice.py S01_CSV S19A_CSV
Timing selection adapted from our own VI-01 4fdd07754.
"""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from statistics import mean,median
from pathlib import Path
import sys
from typing import NamedTuple


if not __debug__:
    raise ValueError("Enable assertions")
S01 = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
S19 = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
U = 10**7


class Call(NamedTuple):
    row: int
    rec: str
    start: int
    role: str
    gaps: tuple


def records(source,digest):
    data = Path(source).read_bytes()
    assert sha256(data).hexdigest()==digest
    return csv.DictReader(data.decode('utf-8-sig').splitlines())


def read(dialogues,retagged):
    index = defaultdict(list)
    for d in records(retagged,S19):
        index[d['REC'],Decimal(d['TsTo'])].append(d)
    groups = defaultdict(list)
    ipi = {}
    for line,r in enumerate(records(dialogues,S01),2):
        time = Decimal(r['TsTo'])
        count = int(r['nClicks'])
        gap = tuple(round(Decimal(r[f'ICI{k}'])*U) for k in range(1,count))
        rec = r['REC']
        groups[rec[:6]].append(Call(line,rec,round(time*U),r['Whale'],gap))
        matches = index[rec,time]
        if count<3 or len(matches)!=1:
            continue
        d = matches[0]
        if int(d['nClicks'])!=count:
            continue
        if any(not d[f'ICI{k}'] or abs(round(Decimal(d[f'ICI{k}'])*U)-gap[k-1])>1000 for k in (1,2)):
            continue
        vals = [Decimal(d[f'IPI{k}'] or '0') for k in range(1,4)]
        if all(x.is_finite() and x>0 and x!=65535 for x in vals):
            ipi[line] = tuple(vals)
    return groups,ipi


def crosswalk(groups):
    # Equal-count matching; a link is usable only when neither end has alternatives.
    eligible = defaultdict(lambda:defaultdict(list))
    for tag,calls in groups.items():
        for a in calls:
            if len(a.gaps)>=2 and min(a.gaps)>0:
                eligible[tag][len(a.gaps)].append(a)
    candidates = []
    for t,u in combinations(sorted(groups),2):
        if t[:5]!=u[:5]:
            continue
        hits = []
        for size,left in eligible[t].items():
            for a,b in product(left,eligible[u][size]):
                if all(abs(x-y)<20000 for x,y in zip(a.gaps,b.gaps)):
                    hits.append((b.start-a.start,a.row,b.row))
        votes = Counter(round(Fraction(d,U)) for d,_,_ in hits)
        leaders = [k for k,n in votes.items() if n>=5 and n==max(votes.values())]
        if len(leaders)==1:
            candidates.extend((i,j) for d,i,j in hits if abs(d-U*leaders[0])<=15_000_000)
    degree = Counter(i for pair in candidates for i in pair)
    match = {}
    for i,j in candidates:
        if degree[i]==degree[j]==1:
            match[i],match[j] = j,i
    return match


def cohort(dialogues,retagged):
    groups,ipi = read(dialogues,retagged)
    match = crosswalk(groups)
    trials,links = [],set()
    triples = complete = paired = 0
    for tag,group in sorted(groups.items()):
        seq = sorted(group,key=lambda a:(a.start,a.row))
        counts = Counter(a.start for a in seq)
        for a,b,x in zip(seq,seq[1:],seq[2:]):
            if a.role==b.role or not a.rec==b.rec==x.rec:
                continue
            if max(b.start-a.start,x.start-b.start)>8*U:
                continue
            if any(counts[r.start]!=1 or len(r.gaps)<2 or min(r.gaps[:2])<=0 for r in (a,b,x)):
                continue
            if any(r.start+sum(r.gaps[:2])>=x.start for r in (a,b)):
                continue
            triples += 1
            if not all(r.row in ipi for r in (a,b,x)):
                continue
            complete += 1
            y = match.get(x.row)
            if y not in ipi:
                continue
            paired += 1
            if x.role not in (a.role,b.role):
                continue
            link = tuple(sorted([x.row,y]))
            links.add(link)
            d = tag[2:5]
            day = '133+134' if d in ('133','134') else d
            pulses = tuple(ipi[i] for i in [a.row,b.row,x.row,y])
            trials.append((day,link,'A' if x.role==a.role else 'B',pulses))
    totals = triples,complete,paired,len(trials),len(links)
    print('check opportunity measured paired scored links',*totals)
    assert totals==(1568,1019,176,174,93)
    return trials


def adjust(value,policy):
    if value>=2 or policy=='raw':
        return value
    return {'double':2*value,'constant':Decimal(3),'add':value+Decimal('1.50')}[policy]


def get_pair(pulses,policy,swap_only):
    def transform(i):
        return policy if i==3 or not swap_only else 'raw'
    a,b,x,y = [round(median(adjust(v,transform(i)) for v in seq)*10**6)
               for i,seq in enumerate(pulses)]
    def pick(v):
        left,right = abs(a-v),abs(b-v)
        return 'A' if left<right else 'B' if left>right else '='
    return pick(x),pick(y)


def evaluate(trials,policy,swap_only=False):
    day_hits = defaultdict(list)
    affected = set()
    changes = ties = local_changed = 0
    for day,link,truth,pulses in trials:
        local,other = get_pair(pulses,policy,swap_only)
        if '=' in (local,other) or local!=other:
            changes += 1
            affected.add(link)
        local_changed += local!=get_pair(pulses,'raw',False)[0]
        ties += '=' in (local,other)
        day_hits[day].append((local==truth,other==truth))
    score = {}
    for day,z in sorted(day_hits.items()):
        score[day] = tuple(Fraction(sum(v),len(z)) for v in zip(*z))
        print('day',day,'n local swapped',len(z),*(sum(v) for v in zip(*z)))
    def avg(skip):
        return tuple(mean(v) for v in zip(*(x for d,x in score.items() if d!=skip)))
    balanced = avg(None)
    pooled = tuple(sum(v) for v in zip(*(pair for arr in day_hits.values() for pair in arr)))
    if policy=='raw':
        assert (changes,len(affected),*pooled)==(23,13,160,147) and not ties
        assert [round(10000*v) for v in balanced]==[9342,8745]
    print('summary',policy,'alternate only' if swap_only else 'all roles',
          'disagreements links ties local_changes hits_local hits_alt',
          changes,len(affected),ties,local_changed,*pooled,
          'equal day %',*(f'{float(100*v):.5f}' for v in balanced))
    return changes,len(affected),balanced,{d:avg(d) for d in score}


def run(trials):
    for swap in [False,True]:
        raw,double,fixed,add = [evaluate(trials,p,swap) for p in ('raw','double','constant','add')]
        improved = []
        for day in sorted(raw[3]):
            diff = fixed[3][day][1]-raw[3][day][1]
            print('omit',day,'change in alternate pp, double fixed add',
                  *(f'{float(100*(v[3][day][1]-raw[3][day][1])):+.4f}' for v in [double,fixed,add]))
            improved.append(diff)
        ok = (fixed[0]<=11 and fixed[1]<=6 and fixed[2][1]-raw[2][1]>=Fraction(2,100)
              and fixed[2][0]-raw[2][0]>=Fraction(-1,100) and min(improved)>0
              and fixed[0]<=double[0] and fixed[2][1]>=double[2][1])
        print('decision','sensitivity' if swap else 'primary',ok)


if __name__=='__main__':
    run(cohort(*sys.argv[1:]))
