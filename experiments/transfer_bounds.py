"""CT-03. python -IB transfer_bounds.py CU_DATA MAY_DATA LOCAL_CANDIDATES_JSON."""
import itertools
import json
import math
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from two_click_transfer import (training,cu,recordings,Row,annotation_features,STEP,LIMIT,
                                DATES)


def predictors(root):
    x,y,day = training(root)
    fits = []
    for omit in (None,cu.BIG):
        keep = day!=omit
        for cols in ([],[10],[11]):
            use = list(range(10))+cols
            b = np.zeros(x.shape[1])
            b[use] = cu.fit(x[keep][:,use],y[keep,0])
            fits.append(b)
    return np.stack(fits).T


def original_anchors(frames,own):
    return {r.line for j,r in enumerate(own) if r.end+LIMIT<=frames and
            (j+1==len(own) or own[j+1].start>r.end)}


def evaluate(rows,anchors,inserted,beta):
    own = [r for r in rows if r.wearer]
    for r in inserted:
        if r.wearer:
            if any(p.start<=r.end and r.start<=p.end for p in own):
                return None
            own.append(r)
    own.sort(key=lambda p:(p.start,p.line))
    other = [r for r in rows+inserted if not r.wearer]
    xs,ys = [],[]
    for j,p in enumerate(own):
        if p.line not in anchors:
            continue
        gap = own[j+1].start-p.end if j+1<len(own) else LIMIT+1
        assert gap>0
        for k in range(1,min(98,(gap-1)//STEP)+1):
            xs.append(annotation_features(p.end+k*STEP,p,own[j-1] if j else None,own,other))
            ys.append(gap<=(k+1)*STEP)
    if not xs:
        return np.zeros(6)
    x,y = np.asarray(xs),np.asarray(ys,int)
    ll = -np.logaddexp(0,(1-2*y[:,None])*(x@beta))
    v = ll.sum(0)
    return np.array([len(y),y.sum(),y@(x[:,10]>0),v[1]-v[0],v[2]-v[0],v[4]-v[3]])


def file_cases(key,frames,rows,candidates,beta):
    anchors = original_anchors(frames,[r for r in rows if r.wearer])
    base = evaluate(rows,anchors,[],beta)
    if len(candidates)>10:
        raise ValueError('too many candidates in '+key)
    labels,stats = [],[]
    for roles in itertools.product('-OW',repeat=len(candidates)):
        inserted = [Row(-i-1,r=='W',np.array(ts,int)) for i,(r,ts)
                    in enumerate(zip(roles,candidates,strict=True)) if r!='-']
        result = evaluate(rows,anchors,inserted,beta)
        if result is not None:
            labels.append(''.join(roles))
            stats.append(result)
    check = np.array(stats)
    np.testing.assert_allclose(check[0],base,atol=1e-10,rtol=0)
    print('variants',key,'anchors',len(anchors),'candidates',len(candidates),'valid',len(check))
    return check,labels


def extreme(tables,col=3,sign=1):
    # min of (sign * summed numerator)/summed targets. A sign flip gives max.
    assert sum(a[:,1].min() for a in tables)>0
    def choose(r):
        return np.stack([a[(sign*a[:,col]-r*a[:,1]).argmin()] for a in tables]).sum(0)
    lo,hi = -1.,1.
    while sign*choose(lo)[col]-lo*choose(lo)[1]<0:
        lo *= 2
    while sign*choose(hi)[col]-hi*choose(hi)[1]>0:
        hi *= 2
    for _ in range(70):
        r = (lo+hi)*.5
        s = choose(r)
        if sign*s[col]-r*s[1]>0:
            lo = r
        else:
            hi = r
    # Verify an attaining assignment, and that none beats it.
    s = choose(hi)
    value = s[col]/s[1]
    lower = sum((sign*(a[:,col]-value*a[:,1])).min() for a in tables)
    assert abs(value-sign*hi)<1e-9 and abs(lower)<1e-9
    return value


def assess(data,label):
    keys = list(data)
    total = math.prod(len(a) for a,_ in data.values())
    print('check',label,'valid joint assignments',total)
    def score(which):
        a = np.stack([v[l.index(which*len(l[0]))] for v,l in data.values()]).sum(0)
        print('check',label,which,'bins hits Qhits',*a[:3].astype(int),'Q D Q_drop',*(a[3:]/a[1]))
        return a
    base = score('-')
    assert tuple(base[:3])==(3466,166,28)
    np.testing.assert_allclose(base[3:]/base[1],[.03876251,.00699815,.04301559],atol=1e-8,rtol=0)
    score('O')
    passed = True
    for d in ['pooled',*sorted(set(DATES.values()))]:
        tables = [a for key,(a,_) in data.items() if d=='pooled' or DATES[key[:6]]==d]
        hits = sum(a[:,1].min() for a in tables)
        support = sum(a[:,2].min() for a in tables)
        margin = sum((a[:,3]-.01*a[:,1]).min() for a in tables)
        beat = sum((a[:,3]-a[:,4]).min() for a in tables)
        gain = sum(a[:,3].min() for a in tables)
        drop = sum(a[:,5].min() for a in tables)
        print('range',label,d,'Q',extreme(tables),extreme(tables,sign=-1),
              'min targets Qhits',int(hits),int(support))
        print('check',label,d,'min nats Q Q-D Q-.01N Q_drop',gain,beat,margin,drop)
        passed &= hits>0 and gain>0 and beat>0 and support>=(20 if d=='pooled' else 5)
        if d=='pooled':
            passed &= margin>=0 and drop>0
    loo = []
    for key in keys:
        tables = [a for k,(a,_) in data.items() if k!=key]
        loo.append((extreme(tables),key))
    print('range',label,'worst deletion',*min(loo))
    print('decision',label,'all assignments',bool(passed and min(loo)[0]>0))


def main(train,may,candidate_path):
    found = json.loads(candidate_path.read_text(encoding='utf-8'))
    beta = predictors(train)
    clips = list(recordings(may))
    assert set(found)=={k for k,_,_ in clips}
    for label in ['accepted','all']:
        candidates = {k:[ts for keep,ts in cases if keep or label=='all']
                      for k,cases in found.items()}
        if max(map(len,candidates.values()))>10:
            print('decision',label,'unresolved, too many candidates')
            continue
        data = {key:file_cases(key,n,rows,candidates[key],beta) for key,n,rows in clips}
        assess(data,label)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
