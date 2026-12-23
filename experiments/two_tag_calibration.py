"""VI-01: python -I two_tag_calibration.py DIALOGUES_CSV RETAGGED_CSV."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
from math import lcm
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np
from scipy.optimize import linprog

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


class Trial(NamedTuple):
    row: int
    tag: str
    other: str
    low: int
    high: int
    local: int
    alt: int
    sign: int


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
            ipi[line] = round(sorted(vals)[1]*10**6)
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
    tags = {a.row:t for t,group in groups.items() for a in group}
    trials,links = [],set()
    triples = complete = paired = changed = hit1 = hit2 = 0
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
            links.add(tuple(sorted([x.row,y])))
            l,h = sorted((ipi[a.row],ipi[b.row]))
            def side(z):
                assert h>l and abs(z-h)!=abs(z-l)
                return 1 if abs(z-h)<abs(z-l) else -1
            local,remote = side(ipi[x.row]),side(ipi[y])
            truth = 1 if ipi[a.row if x.role==a.role else b.row]==h else -1
            hit1 += int(local==truth)
            hit2 += int(remote==truth)
            changed += int(local!=remote)
            trials.append(Trial(x.row,tag,tags[y],l,h,ipi[x.row],ipi[y],local))
    gate = (triples,complete,paired,len(trials),len(links),changed,hit1,hit2)
    print('triples / measurable / paired / known / links / flips / hits local and swapped',*gate)
    assert gate==(1568,1019,176,174,93,23,160,147)
    return trials


def conflicts(rows,free):
    # Higher request at smaller alternate x, with no smaller threshold.
    result = []
    for a,b in product([r for r in rows if r.sign==1],[r for r in rows if r.sign==-1]):
        if (a.tag,a.other)!=(b.tag,b.other) or a.alt>b.alt:
            continue
        dominates = a.low>=b.low and a.high>=b.high if free else a.low+a.high>=b.low+b.high
        if dominates:
            result.append((a.row,b.row))
    return result


def matching(edges):
    neighbors = defaultdict(list)
    for a,b in edges:
        neighbors[a].append(b)
    owner = {}
    def augment(a,seen):
        for b in neighbors[a]:
            if b not in seen:
                seen.add(b)
                if b not in owner or augment(owner[b],seen):
                    owner[b] = a
                    return True
        return False
    for a in sorted(neighbors):
        augment(a,set())
    pairs = sorted((a,b) for b,a in owner.items())
    assert len(set(i for e in pairs for i in e))==2*len(pairs)
    return pairs


def cover(cores):
    # Exact minimum hitting set, with memoization and redundant supersets removed.
    keep = []
    for e in sorted(set(cores),key=lambda z:(len(z),sorted(z))):
        if not any(h<=e for h in keep):
            keep.append(e)

    @lru_cache(None)
    def least(active):
        if not active:
            return ()
        e = keep[active[0]]
        answers = []
        for i in sorted(e):
            left = tuple(j for j in active if i not in keep[j])
            answers.append(tuple(sorted((i,)+least(left))))
        return min(answers,key=lambda z:(len(z),z))

    answer = least(tuple(range(len(keep))))
    assert all(not set(answer).isdisjoint(e) for e in cores)
    return answer


def constraints(rows,protect):
    values = defaultdict(set)
    for r in rows:
        values[r.tag].update([r.low,r.high,r.local])
        values[r.other].add(r.alt)
    keys = [(tag,x) for tag in sorted(values) for x in sorted(values[tag])]
    points = {key:b for key,b in zip(keys,np.eye(len(keys),dtype=int))}
    fixed = [points[b]-points[a] for a,b in zip(keys,keys[1:]) if a[0]==b[0]]
    requests = {}
    for r in rows:
        anchors = points[r.tag,r.low]+points[r.tag,r.high]
        if protect:
            fixed.append(r.sign*(2*points[r.tag,r.local]-anchors))
        requests[r.row] = r.sign*(2*points[r.other,r.alt]-anchors)
    assert len(requests)==len(rows)
    return fixed,requests,keys


def check_choice(rows,cal,protect):
    misses = set()
    for r in rows:
        a,b = cal[r.tag,r.low],cal[r.tag,r.high]
        assert a<b
        def correct(z):
            return r.sign*(abs(z-a)-abs(z-b))>0
        if protect:
            assert correct(cal[r.tag,r.local])
        if not correct(cal[r.other,r.alt]):
            misses.add(r.row)
    return misses


def verify_infeasibility(A):
    # A multiplier vector with w>=0, sum(w)>0 and w^T A = 0 makes Ax>=1 impossible.
    m,n = A.shape
    res = linprog(np.ones(m),A_eq=np.vstack((A.T,np.ones(m))),
                  b_eq=np.r_[np.zeros(n),1.],bounds=(0,None),method='highs')
    if not res.success:
        return None
    for max_den in (1000,1000000,100000000):
        w = [Fraction(float(v)).limit_denominator(max_den) for v in res.x]
        norm = lcm(*(f.denominator for f in w))
        ints = [int(v*norm) for v in w]
        support = [k for k in range(m) if ints[k]]
        if not support or min(ints)<0:
            continue
        if all(sum(ints[i]*int(A[i,j]) for i in support)==0 for j in range(n)):
            return support
    return None


def solve(rows,protect,verbose=True):
    fixed,requests,keys = constraints(rows,protect)
    edges = conflicts(rows,True)
    cores = [frozenset(e) for e in edges]
    for step in range(2000):
        remove = set(cover(cores))
        kept = sorted(requests.keys()-remove)
        A = np.array(fixed+[requests[i] for i in kept],int)
        opt = linprog(np.zeros(len(keys)),A_ub=-A,b_ub=-np.ones(len(A)),
                      bounds=(None,None),method='highs')
        if opt.success:
            # Use Python integers for the exact certificate.
            ints = [round(float(a)*10000) for a in opt.x]
            if not all(sum(int(w)*v for w,v in zip(row,ints))>=1 for row in A):
                break
            cal = dict(zip(keys,ints))
            assert check_choice(rows,cal,protect)==remove
            if verbose:
                print('  protect local',protect,'variables / extra conflicts / min lost / max kept',
                      len(keys),step,len(remove),len(rows)-len(remove),'drop X',sorted(remove))
            return len(remove),len(remove)
        if opt.status!=2:
            break
        support = verify_infeasibility(A)
        if not support:
            break
        new = frozenset(kept[i-len(fixed)] for i in support if i>=len(fixed))
        assert new and new.isdisjoint(remove)
        cores.append(new)
    # If an LP certificate failed, identity is feasible for the original choices.
    lower = len(cover(cores))
    upper = len(check_choice(rows,{k:k[1] for k in keys},True))
    print('  partial result only, missed choices between',lower,upper)
    return lower,upper


def test():
    rows = [Trial(1,'a','b',1,4,3,2,1),Trial(2,'a','b',1,3,1,4,-1)]
    for protect in (False,True):
        assert solve(rows,protect,False)==(1,1)
        assert solve([rows[0]._replace(alt=5),rows[1]],protect,False)==(0,0)
        # Jointly incompatible despite no pair within one direction.
        cycle = [Trial(1,'a','b',1,4,4,1,1),Trial(2,'b','a',1,4,4,1,1)]
        assert not conflicts(cycle,True) and solve(cycle,protect,False)==(1,1)
    print('synthetic compatible, ordered conflict and two-direction cycle passed')


def main(dialogues,retagged):
    rows = cohort(dialogues,retagged)
    old = conflicts(rows,False)
    lost = len(matching(old))
    assert len(cover([frozenset(e) for e in old]))==lost
    print('fixed reference maximum',len(rows)-lost)
    assert len(rows)-lost==159
    test()
    by_day = defaultdict(list)
    for r in rows:
        by_day[r.tag[:5]].append(r)
    assert len(by_day)==4
    totals = {p:[0,0] for p in [False,True]}
    simple = 0
    for day,panel in sorted(by_day.items()):
        witnesses = matching(conflicts(panel,True))
        simple += len(witnesses)
        print(day,'n',len(panel),'forced by order alone',len(witnesses),'X pairs',witnesses)
        for p in (False,True):
            low,high = solve(panel,p)
            totals[p][0] += low
            totals[p][1] += high
    print('disjoint order conflicts',simple)
    for p,(low,high) in totals.items():
        print('all protect local',p,'min lost interval',low,high,'max retained interval',
              len(rows)-high,len(rows)-low)


if __name__=='__main__':
    main(*sys.argv[1:])
