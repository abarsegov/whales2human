"""TA-03. python -IB tempo_wearer.py S19A_CSV"""
from bisect import bisect_left, bisect_right
from collections import Counter,defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import fmean
import csv
import sys

import numpy as np
from scipy.linalg import hadamard

sys.path.insert(0,str(Path(__file__).resolve().parent))
from tempo_pair_weights import select

PAD = Decimal('.2')


def metadata(path,rows):
    start,end,role = {},{},{}
    with path.open(encoding='utf-8-sig',newline='') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            if i not in rows:
                continue
            role[i] = {'1.0':1,'0.0':0}.get(r['Focal'].strip())
            start[i] = Decimal(r['TsTo'])
            end[i] = start[i]+sum(Decimal(r['ICI'+str(j+1)]) for j in range(len(rows[i].gaps)))
            assert float(start[i])==rows[i].start and end[i]>start[i]
    print('screen',len(rows),'roles',dict(Counter(role.values())))
    return start,end,role


def membership(rows,start,end,role):
    eps = defaultdict(list)
    for i,r in rows.items():
        eps[r.episode].append(i)
    units = []
    for key,ids in eps.items():
        own = [i for i in ids if role[i]==1]
        other = [i for i in ids if role[i]==0]
        if not own or not other:
            continue
        def permitted(i,j):
            return rows[i].caller!=rows[j].caller
        def sweep(times,at,left,right):
            group = sorted(own,key=times.get)
            ts = list(map(times.get,group))
            result = defaultdict(set)
            for j in other:
                a = bisect_left(ts,at[j]+left)
                b = bisect_right(ts,at[j]+right)
                for i in group[a:b]:
                    if permitted(i,j):
                        result[i].add(j)
            return result
        pre = sweep(start,end,PAD,5)
        post = sweep(end,start,-5,-PAD)
        targets = []
        for i in own:
            pool = [j for j in other if permitted(i,j)]
            p = [j for j in pool if PAD<=start[i]-end[j]<=5]
            f = [j for j in pool if PAD<=start[j]-end[i]<=5]
            assert pre[i]==set(p) and post[i]==set(f) and not pre[i]&post[i]
            if p and f and any(abs(start[j]-start[i])>15 for j in pool):
                p.sort(key=lambda j:(-end[j],j))
                f.sort(key=lambda j:(start[j],j))
                targets.append((i,p,f))
        if targets:
            units.append((other,targets))
    return units


def synthetic(other,targets):
    table = hadamard(1<<len(other).bit_length(),dtype=np.int8)
    marks = {j:table[k+1] for k,j in enumerate(other)}
    for i,p,f in targets:
        chosen = marks[p[0]]
        past = np.mean([np.abs(chosen-marks[k]).mean() for k in p])
        future = np.mean([np.abs(chosen-marks[k]).mean() for k in f])
        assert abs(past-(1-1/len(p)))<1e-14 and future==1


def collect(rows,units):
    cohorts = {k:defaultdict(list) for k in ('primary','same','nearest')}
    pairs = [set(),set()]
    for other,targets in units:
        synthetic(other,targets)
        for i,p,f in targets:
            def diff(j):
                return abs(rows[i].z-rows[j].z)
            def label(j):
                return rows[j].caller
            for side,partners in enumerate([p,f]):
                pairs[side].update((i,k) for k in partners)
            d = rows[i].day
            cohorts['primary'][d].append([fmean(map(diff,p)),fmean(map(diff,f)),1/len(p)])
            cohorts['nearest'][d].append([diff(p[0]),diff(f[0])])
            shared = set(map(label,p))&set(map(label,f))
            if shared:
                cohorts['same'][d].append([
                    fmean(fmean(diff(j) for j in ids if label(j)==a) for a in sorted(shared))
                    for ids in [p,f]])
    assert not pairs[0]&pairs[1]
    print('check episodes, pairs prior later, common',len(units),len(pairs[0]),len(pairs[1]),0)
    return cohorts


def report(key,data):
    if not data:
        print('empty',key)
        return False,False
    days = {d:np.mean(a,axis=0) for d,a in sorted(data.items())}
    n = sum(map(len,data.values()))
    big = [d for d in days if len(data[d])>=10]
    v = np.mean(list(days.values()),axis=0)
    win = sum(days[d][1]>days[d][0] for d in big)
    print('summary',key,'n groups large wins',n,len(days),len(big),int(win),
          'prior later diff',*(f'{a:+.8f}' for a in [v[0],v[1],v[1]-v[0]]))
    leave = []
    for d,w in days.items():
        print('day',key,d,len(data[d]),*(f'{a:+.8f}' for a in [w[0],w[1],w[1]-w[0]]))
        if len(days)>1:
            leave.append((fmean(x[1]-x[0] for j,x in days.items() if j!=d),d))
    if leave:
        print('omit',key,*min(leave),*max(leave))
    if key=='primary':
        print('synthetic',f'{v[2]:.8f}')
        support = n>=100 and len(big)>=6 and v[2]>=.2
        ok = v[1]-v[0]>=.02 and 3*win>=2*len(big) and bool(leave) and min(leave)[0]>0
        return support,ok


def main(path):
    rows = select(path,'S19A')
    units = membership(rows,*metadata(path,rows))
    arms = collect(rows,units)
    support,passed = report('primary',arms['primary'])
    report('same',arms['same'])
    report('nearest',arms['nearest'])
    print('decision support',bool(support),'criteria',bool(passed),
          'inconclusive' if not support else ('pass' if passed else 'failed'))


if __name__=='__main__':
    main(Path(sys.argv[1]))
