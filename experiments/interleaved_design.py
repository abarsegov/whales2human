"""TO-01. Usage: python -I interleaved_design.py DIALOGUES_CSV RETAGGED_CSV."""
import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal, localcontext
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np
from scipy.optimize import linprog

if not __debug__:
    raise RuntimeError("Run with assertions")
DIALOGUES = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
RETAGGED = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
DAYS = '106a 114b 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b 133a 134a'.split()
ALT = dict(zip('106a 119a 078a 090a 091a 100a'.split(), '106b 119b 078c 090b 091b 100b'.split()))
DAY = {tag:i for i,d in enumerate(DAYS) for tag in (d,ALT.get(d,d))}
U = 10**19  # units per millisecond


def table(path, digest):
    data = Path(path).read_bytes()
    assert sha256(data).hexdigest()==digest
    return csv.DictReader(data.decode('utf-8-sig').splitlines())


def ticks(s):
    with localcontext() as ctx:
        ctx.prec = 60
        v = Decimal(s)*1000*U
        assert v==int(v)
        return int(v)


class Prefix(NamedTuple):
    line: int
    tag: str
    pace: int
    x: int
    y: int

    @property
    def day(self):
        return DAY[self.tag]


def prefixes(dialogues, retagged):
    rec = defaultdict(set)
    for r in table(dialogues,DIALOGUES):
        rec[r['REC'][:6],ticks(r['TsTo'])].add(r['REC'])
    repaired = Counter()
    events = defaultdict(list)
    starts = {}
    for i,r in enumerate(table(retagged,RETAGGED),2):
        name, tag = r['REC'], r['Tag']
        t = ticks(r['TsTo'])
        if name=='sw061b00':
            name, = rec[tag,t]
            repaired[name] += 1
        if tag[2:] not in DAY:
            continue
        group = (tag[2:],name)
        events[group].append((t,i,1))
        for j in range(1,min(40,int(r['nClicks']))):
            field = r['ICI'+str(j)]
            if not field or ticks(field)<=0:
                break
            gap = ticks(field)
            if j==1:
                starts[i] = (r['Focal'], t, gap)
            t += gap
            events[group].append((t,i,j+1))
    assert sorted(repaired.values())==[40,74,724]
    result = []
    for (tag,name),marks in events.items():
        marks.sort()
        times = [v[0] for v in marks]
        for t,b,k in marks:
            if k!=1 or b not in starts:
                continue
            kind,first,pace = starts[b]
            if kind!='1.0' or not 10*U<=pace<=600*U:
                continue
            lo,hi = bisect_left(times,t-500*U),bisect_right(times,t+pace)
            hits = [v for v in marks[lo:hi] if v[1]!=b]
            if len(hits)!=2:
                continue
            (p,a,i),(q,other,j) = hits
            if a!=other or (i,j)!=(1,2) or starts[a][0]!='0.0' or not 10*U<=q-p<=600*U:
                continue
            x,y = t-p,t+pace-q
            if x>=32*U and q-t>=25*U and y>=82*U:
                assert x-y==q-p-pace
                result.append(Prefix(b,tag,pace,x,y))
    return sorted(result)


def c4(z):
    return max(-40*U,min(40*U,z.x-z.y))


SPLITS = [(i,j,*[k for k in range(4) if k not in (i,j)]) for i,j in combinations(range(4),2)]


def score(rows):
    # Integer units of 1/(16 U) ms, from two divisions by four.
    C = [c4(z) for z in rows]
    X,Y = [z.x for z in rows],[z.y for z in rows]
    best = 0
    for i,j,k,l in SPLITS:
        value = C[i]+C[j]-C[k]-C[l]
        if value<=best:
            continue
        value -= max(0,min(X[i],X[j])-min(X[k],X[l]))
        value -= max(0,max(X[i],X[j])-max(X[k],X[l]))
        value -= max(0,min(Y[k],Y[l])-min(Y[i],Y[j]))
        value -= max(0,max(Y[k],Y[l])-max(Y[i],Y[j]))
        best = max(best,value)
    return best


def primal(rows):
    # f_1 ... f_4, g_1 ... g_4, absolute residuals 1 ... 4.
    basis = np.eye(12)
    constraints = []
    for i,z in enumerate(rows):
        a = basis[i]-basis[4+i]
        c = np.clip((z.x-z.y)/U/4,-10.,10.)
        constraints.extend([(a-basis[8+i],c),(-a-basis[8+i],-c)])
    for offset,coordinate in [(0,'x'),(4,'y')]:
        for i,j in combinations(range(4),2):
            diff = (getattr(rows[i],coordinate)-getattr(rows[j],coordinate))/U
            a = basis[offset+i]-basis[offset+j]
            constraints.extend([(a,max(diff/4,0.)),(-a,max(-diff/4,0.))])
    A,b = zip(*constraints)
    solution = linprog([0.]*8+[.25]*4,A_ub=A,b_ub=b,
                       bounds=[(0.,0.)]+[(None,None)]*7+[(0.,None)]*4,method='highs')
    assert solution.success
    return solution.fun


def rows_of_days(rows):
    byday = defaultdict(list)
    for z in rows:
        byday[z.day].append(z)
    for days in combinations(sorted(byday),4):
        yield from product(*(byday[d] for d in days))


def span(q):
    gaps = [z.pace for z in q]
    return max(gaps)-min(gaps)


def scan(label,rows,verify,distinct=True,full=True):
    widths = (10,20,40,1000) if full else (20,)
    bucket = {w:[0,0,0] for w in widths}
    winners, narrow = {},{}
    n = 0
    for q in (rows_of_days(rows) if distinct else combinations(rows,4)):
        width = span(q)
        if width>widths[-1]*U:
            continue
        n += 1
        q = tuple(sorted(q))
        s = score(q)
        for w in widths:
            if width>w*U:
                continue
            a = bucket[w]
            a[0] += 1
            a[1] += int(s>=16*U)
            a[2] += int(s>=32*U)
            if w not in winners or (-s,q)<winners[w]:
                winners[w] = (-s,q)
        if full:
            for target in (1,2):
                if s>=target*16*U and (target not in narrow or (width,q)<narrow[target]):
                    narrow[target] = (width,q)
    print(label,'prefixes',len(rows),'dates',len(set(z.day for z in rows)))
    def describe(q):
        verify.add(q)
        return (' '.join(str(z.line) for z in q)+' span %.7f best-fit MAE %.9f' %
                (span(q)/U,score(q)/(16*U)))
    for w in widths:
        print(' ',w if w!=1000 else 'any', 'eligible / >=1 / >=2',*bucket[w],
              describe(winners[w][1]) if w in winners else 'no support')
    if full:
        for target in (1,2):
            print('  narrowest',target,describe(narrow[target][1]) if target in narrow else 'none')
        assert n==bucket[1000][0]
        if n:
            take = set(np.linspace(0,n-1,num=min(n,40),dtype=int))
            for i,q in enumerate(rows_of_days(rows)):
                if i in take:
                    verify.add(tuple(sorted(q)))
    return winners


def main(dialogues, retagged):
    all_rows = prefixes(dialogues, retagged)
    primary = [z for z in all_rows if z.tag in DAYS]
    alternate = [z for z in all_rows if z.tag==ALT.get(DAYS[z.day],DAYS[z.day])]
    for rows,expected in [(primary,[51,8]),(alternate,[39,7])]:
        n = [sum(z.day//7==panel for z in rows) for panel in (0,1)]
        print('panels',n)
        assert n==expected
    assert len(set(primary).union(alternate))==len(all_rows)
    example = tuple(z for z in primary if z.line in (1420,1755,2584,3099))
    synthetic = tuple(Prefix(i,'106a',360*U,x*U,y*U)
                      for i,(x,y) in enumerate(product((90,230),(160,300))))
    assert len(example)==4 and score(example)==int(Decimal('3.8618375')*16*U)
    assert score(synthetic)==5*16*U
    print('published and synthetic',score(example)/(16*U),score(synthetic)/(16*U))
    verify = {example,synthetic}
    winners = scan('primary',primary,verify)
    scan('either tag',all_rows,verify)
    for i in (0,1):
        scan(['earlier','later'][i],[z for z in primary if z.day//7==i],verify,full=False)
    scan('primary allowing repeated dates',primary,verify,distinct=False,full=False)
    errors = [abs(primal(q)-score(q)/(16*U)) for q in sorted(verify)]
    print('LP checks / max error',len(errors),'%.3g' % max(errors))
    assert max(errors)<=1e-6
    if 20 in winners:
        neg,q = winners[20]
        for z in q:
            print('  row / tag / pace / x / y / C',z.line,z.tag,
                  '%.6f %.6f %.6f %.6f' % (z.pace/U,z.x/U,z.y/U,c4(z)/(4*U)))
        print('primary >=1',-neg>=16*U)
        for delta in (2,10):
            print('  delta / guaranteed MAE floor',delta,'%.9f' % max(0,-neg/(16*U)-delta/2))
    else:
        print('primary no quartet on four dates at 20 ms')


if __name__=='__main__':
    main(*sys.argv[1:])
