"""ED-02 | python -IB duration_forward.py CHECKOUT S19A_CSV S06_DIR [...]"""
from collections import defaultdict
from decimal import Decimal
from math import floor,log,log1p
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from duration_clock import block,load,valid

LABELS = 'zero mean persist duration history joint'


def timing(r):
    start = Decimal(r['TsTo'])
    duration = Decimal(r['Duration'])
    gaps = sum(Decimal(r[f'ICI{i}']) for i in range(1,5))
    return start,floor(start+max(duration,gaps))


def features(sensor,a):
    # This helper sees only the four past samples.
    past = sensor.at(a,a-15,a-30,a-60)
    if past is None:
        return None
    v = (past[:-1]-past[1:])/np.array([15.,15.,30.])
    return np.array([past[0],log1p(max(0,past[0])),*v,*abs(v)])


def observe(sensor,a):
    x = features(sensor,a)
    y = sensor.at(a+1,a+31)
    if x is not None and y is not None:
        return x,(y[1]-y[0])/30


def select(rows,sensors):
    groups = defaultdict(dict)
    for tag,seq in sorted(rows.items()):
        valid_n = 0
        available = []
        for r in seq:
            if not valid(r):
                continue
            valid_n += 1
            start,a = timing(r)
            if start<int(sensors[tag].t[0]):
                continue
            if observe(sensors[tag],a) is not None:
                available.append((a,r))
        available.sort(key=lambda item:item[0])
        spaced = []
        for a,r in available:
            if not spaced or a>=spaced[-1][0]+60:
                spaced.append((a,r))
        groups[block(tag)][tag] = valid_n,available,spaced
    total = np.zeros(5,dtype=int)
    chosen = {}
    print('audit group tag valid covered spaced used')
    for g,tags in sorted(groups.items()):
        best = min(tags,key=lambda k:(-len(tags[k][2]),k))
        for tag,(n,eligible,kept) in tags.items():
            use = tag==best and len(kept)>=5
            print('tag',g,tag,n,len(eligible),len(kept),int(use))
            total += [n,len(eligible),len(kept),len(eligible)*use,len(kept)*use]
            if use:
                chosen[g] = tag,eligible,kept
    print('support valid covered spaced selected-all selected-spaced groups',*total,len(chosen))
    return chosen


def design(chosen,sensors,thin=True):
    data = {}
    for g,(tag,eligible,kept) in chosen.items():
        records = []
        for a,r in kept if thin else eligible:
            x,y = observe(sensors[tag],a)
            records.append([*x,log(float(r['Duration'])),y])
        data[g] = np.array(records)
    return data


def ridge(x,y,w,test):
    assert abs(w.sum()-1)<1e-10
    center = w @ x
    sd = np.sqrt(w @ ((x-center)**2))
    use = np.ptp(x,axis=0)>0
    z = (x[:,use]-center[use])/sd[use]
    q = (test[:,use]-center[use])/sd[use]
    mu = w @ y
    unit = np.eye(sum(use))
    beta = np.linalg.solve(z.T @ (w[:,None]*z)+.05*unit,z.T @ (w*(y-mu)))
    prediction = mu + q @ beta
    # Augment with penalty rows and an explicit unpenalized intercept.
    X = np.column_stack([np.ones(len(w)),z])
    X1 = np.vstack([X*np.sqrt(w[:,None]),np.column_stack([np.zeros(len(unit)),np.sqrt(.05)*unit])])
    y1 = np.r_[y*np.sqrt(w),np.zeros(len(unit))]
    fit = np.linalg.lstsq(X1,y1,rcond=None)[0]
    np.testing.assert_allclose(prediction,fit[0]+q@fit[1:],rtol=1e-9,atol=1e-9)
    return prediction,beta[-1] if use[-1] else 0.


def fold(data,g):
    remaining = [v for k,v in data.items() if g!=k]
    train = np.vstack(remaining)
    w = np.concatenate([np.full(len(t),1./(len(t)*len(remaining))) for t in remaining])
    x,y = train[:,:-1],train[:,-1]
    test = data[g][:,:-1]
    p = [np.zeros(len(test)),np.full(len(test),w@y),test[:,2]]
    for cols in [slice(-1,None),slice(None,-1),slice(None)]:
        pred,b = ridge(x[:,cols],y,w,test[:,cols])
        p.append(pred)
    return np.mean(abs(np.array(p)-data[g][:,-1]),axis=1),b


def fmt(values):
    return ' '.join(f'{v:.7f}' for v in values)


def score(data,label=None):
    results,betas = [],[]
    if label:
        print('audit',label,'group n',LABELS,'logDuration_slope_per_SD')
    for g in data:
        errors,b = fold(data,g)
        if label:
            print('day' if label=='primary' else 'dense',g,len(data[g]),fmt(errors),f'{b:+.7f}')
        results.append(errors)
        betas.append(b)
    errors = np.array(results)
    means = errors.mean(axis=0)
    gain = 1-means[-1]/means[-2]
    wins = sum(errors[:,-1]<errors[:,-2])
    negative = sum(b<0 for b in betas)
    if label:
        print('summary',label,fmt(means),'gain %',f'{100*gain:+.4f}','wins',wins,'negative',negative,'of',len(data))
    return means,gain,wins,negative


def evaluate(chosen,sensors):
    primary = design(chosen,sensors)
    n = len(primary)
    support = n>=5 and sum(map(len,primary.values()))>=50
    if n<3:
        print('decision insufficient groups for deletion')
        return
    means,gain,wins,negative = score(primary,'primary')
    dense = score(design(chosen,sensors,False),'all')[1]
    deletions = []
    for omit in primary:
        m,g,_,_ = score({k:v for k,v in primary.items() if k!=omit})
        deletions.append(g)
        print('omit',omit,fmt(m),f'{100*g:+.5f}%')
    print('summary refit deletion %',fmt(np.array([min(deletions),max(deletions)])*100))
    passes = (gain>=.05 and means[-1]<min(means[:3]) and wins*2>n and negative*2>n
              and min(deletions)>0 and dense>0)
    print('check ridge dual implementation OK')
    print('decision',('advance' if passes else 'fails forecast gate') if support else 'insufficient support')


if __name__=='__main__':
    rows,sensors = load(*map(Path,sys.argv[1:]))
    evaluate(select(rows,sensors),sensors)
