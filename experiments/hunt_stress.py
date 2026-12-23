"""HP-05. Same arguments as HP-02."""
from collections import Counter
from itertools import permutations,product
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from hunt_prefix import load,TAGS,STARTS,DAYS,minutes,histories,block,fmt


def panels(streams):
    shifts = [-60,-30,0,30,60]
    changing = [day+'b' for day in DAYS[:2]]
    cache = {(tag,s):minutes(stream,STARTS[tag]+s) for tag,stream in streams.items()
             for s in (shifts if tag in changing else [0])}
    for shift in product(shifts,repeat=2):
        adjust = dict(zip(changing,shift))
        m = {tag:cache[tag,adjust.get(tag,0)] for tag in TAGS}
        pace,coverage = {},{}
        for a,b in permutations(sorted(TAGS),2):
            if a[:-1]!=b[:-1]:
                continue
            for k in range(0,max(m[b])+6,5):
                x,w = histories(m[b],k),histories(m[a],k-1)
                if x is None or w is None:
                    continue
                v = np.r_[x,w[2:],w[:2]]
                t = block(m[b],k+5)
                coverage[a,b,k] = (v,float(t is not None))
                if t is not None:
                    pace[a,b,k] = (v,t[0]-x[0])
        yield shift,(pace,coverage)


def predict(x,y,days,test,penalty):
    # Each training date contributes a unit of mass before normalization.
    n = Counter(days)
    w = np.array([1/(len(n)*n[d]) for d in days])
    center = np.average(x,axis=0,weights=w)
    intercept = np.average(y,weights=w)
    scale = np.sqrt(np.average((x-center)**2,axis=0,weights=w))
    scale[np.ptp(x,axis=0)==0] = 1
    root = np.sqrt(w)
    u,s,t = np.linalg.svd((x-center)/scale*root[:,None],full_matrices=False)
    b = t.T@((s/(s*s+penalty))*(u.T@(root*(y-intercept))))
    return intercept+(test-center)/scale@b


def evaluate(panel,keep,penalty,binary):
    keys = sorted(keep)
    dates = np.array([b[:-1] for a,b,k in keys])
    x = np.array([panel[k][0] for k in keys])
    y = np.array([panel[k][1] for k in keys])
    enough = min(sum(dates==d) for d in DAYS)>=10 and (len(y)-sum(y)>=30 if binary else len(y)>=80)

    def scores(drop):
        losses = []
        for day in DAYS:
            if day==drop:
                continue
            test = dates==day
            train = (~test)&(dates!=drop) if drop else ~test
            null = np.mean([y[dates==d].mean() for d in set(dates[train])]) if binary else 0.
            preds = [np.full(test.sum(),null)]
            for n in (6,10,12):
                p = predict(x[train,:n],y[train],dates[train],x[test,:n],penalty)
                preds.append(np.clip(p,0,1) if binary else p)
            losses.append(np.mean((np.array(preds)-y[test])**2,axis=1))
        avg = np.mean(losses,axis=0)
        return 100*(1-avg[-1]/avg[:-1]),sum(v[-1]<v[-2] for v in losses)

    gains,wins = scores(None)
    worst = min(scores(d)[0][-1] for d in DAYS)
    passed = enough and min(gains)>=2 and wins>=3 and worst>0
    return gains,wins,worst,enough,passed


if __name__=='__main__':
    allsets = dict(panels(load(*sys.argv[1:],subset=TAGS)))
    for i,name in enumerate(('pace','coverage')):
        common = set.intersection(*(set(p[i]) for p in allsets.values()))
        print(name,'common rows',len(common),'range',min(len(p[i]) for p in allsets.values()),
              max(len(p[i]) for p in allsets.values()))
        for common_only in (False,True):
            for penalty in (.1,.01,1.):
                results = []
                for shift,p in allsets.items():
                    g,n,m,ok,passed = evaluate(p[i],common if common_only else p[i],penalty,i)
                    if shift==(0,0) and penalty==.1 and not common_only:
                        expected = [[11.47120328,-6.75951050,-2.87331095],[43.57867230,-1.34284327,2.30119440]]
                        assert max(abs(g-expected[i]))<1e-5
                        print('check',name,fmt(g))
                    results.append([g[1],g[2],m,n,ok,passed])
                r = np.array(results)
                print('common only',common_only,'penalty',penalty,'min',fmt(r.min(0)[:4]),'max',fmt(r.max(0)[:4]),
                      'supported',int(r[:,4].sum()),'passes',int(r[:,5].sum()))
