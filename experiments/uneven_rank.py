"""UR-06 | python -IB uneven_rank.py S01_CSV"""
from bisect import bisect_left,bisect_right
from collections import defaultdict
from fractions import Fraction as Q
from pathlib import Path
from statistics import mean
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from uneven_next import data,rebuild,forecasts,ridge,sample,TAGS


def matched(recs):
    points = []
    for r in forecasts(recs):
        rows = [v for v in recs[r.a.rec] if 0<v.t-r.a.third<=5]
        if not rows or rows[0].role<=0 or sum(v.t==rows[0].t for v in rows)!=1:
            continue
        points.append((r.tag,r.a.rec,r.a.role,r.b1.role,abs(r.a.u-r.history),int(rows[0].role==r.b1.role)))
    return points


def model(tags,x,y,penalty):
    daily,signs,mixed = [],[],[]
    for d in TAGS:
        test = tags==d
        train = ~test
        rate = (1+y[train].sum())/(2+sum(train))
        scores = [np.mean((rate-y[test])**2)]
        for k in [slice(None,-1),slice(None),slice(-1,None)]:
            pred,b = ridge(x[train,k],y[train],x[test,k],penalty)
            scores.append(np.mean((pred-y[test])**2))
        signs.append(b<0)
        daily.append(scores)
        if len(set(y[test]))==2:
            mixed.append(scores)
        if penalty==2:
            print('day',d,f'{b:+.6f}',*(f'{v:.7f}' for v in scores))
    daily = np.array(daily)
    balanced = daily.mean(0)
    assert abs(balanced[0]-.23911150)<5.1e-9
    if penalty==2:
        np.testing.assert_allclose(balanced[1:3],[.27284900,.27358537],atol=5.1e-9,rtol=0)
    gains = daily[:,0:2]-daily[:,3,None]
    omitted = (gains.sum(axis=0)-gains)/(len(daily)-1)
    print('summary',penalty,'equal',*(f'{v:.8f}' for v in balanced))
    print('summary',penalty,'mixed',*(f'{v:.8f}' for v in np.mean(mixed,axis=0)))
    ok = min(gains.mean(0))>=.005 and np.min(omitted)>0 and 2*sum(signs)>len(signs)
    print('decision',penalty,ok,'negative slopes',sum(signs),'min omit',*(f'{v:+.6f}' for v in omitted.min(0)))


def rank(points):
    for k,name in [(0,'pooled'),(1,'day'),(2,'REC'),(4,'roles')]:
        groups = defaultdict(list)
        for z in points:
            groups[z[:k]].append(z)
        numer,denom = defaultdict(int),defaultdict(int)
        blocks = cases = 0
        for index,group in groups.items():
            yes,no = [[v[-2] for v in group if v[-1]==y] for y in (1,0)]
            if not yes or not no:
                continue
            n = len(yes)*len(no)
            total = sum(2*(x<y)+(x==y) for x in yes for y in no)
            no.sort()
            assert total==sum(2*len(no)-bisect_left(no,x)-bisect_right(no,x) for x in yes)
            date = index[0] if k else 'pooled'
            numer[date] += total
            denom[date] += 2*n
            blocks += 1
            cases += len(group)
        if not denom:
            print('support',name,'no eligible comparisons')
            continue
        result = {d:Q(numer[d],denom[d]) for d in denom}
        score = mean(result.values())
        count = sum(denom.values())//2
        print('support',name,'pairs cases days_or_pool blocks concordance',count,cases,len(result),blocks,f'{float(score):.7f}')
        if k:
            print('strata',name,*(f'{d}={float(v):.6f}/{denom[d]//2}' for d,v in sorted(result.items())))
        if k==4:
            enough = count>=30 and len(result)>=4
            ok = score>=Q(55,100) and len(result)>1 and min(mean(v for d,v in result.items() if d!=out) for out in result)>Q(1,2)
            print('decision ranking','insufficient' if not enough else 'pass' if ok else 'fail')


if __name__=='__main__':
    recs = data(Path(sys.argv[1]))
    rebuild(recs)
    tags,x,y = sample(recs)
    points = matched(recs)
    assert len(points)==len(tags)==119 and sum(y)==77
    assert all(d==p[0] and y0==p[-1] and x0[-1]==float(p[-2]) for d,x0,y0,p in zip(tags,x,y,points))
    print('check columns rate baseline extended single')
    for penalty in [2,.5,8]:
        model(tags,x,y,penalty)
    rank(points)
