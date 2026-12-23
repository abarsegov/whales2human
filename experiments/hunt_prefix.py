"""HP-02. Same command line arguments as hunt_clock.py."""
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from hunt_clock import load, STARTS, PAIRS

DAYS = ('pm10_222','pm10_228','sw03_253','sw14_114')
TAGS = {k for k in STARTS if k[:-1] in DAYS}


@dataclass
class Decision:
    a: str
    b: str
    tick: int
    features: np.ndarray
    y: float


def minutes(stream,offset):
    t,z = stream
    gaps = np.diff(t)
    new = np.r_[True,gaps>300]
    age = t-np.maximum.accumulate(np.where(new,t,-np.inf))
    good = np.flatnonzero((gaps>.3)&(gaps<2)&(z[1:]>150)&(age[1:]>=300))
    q = np.floor((t[1:]+offset)/60).astype(int)
    out = {}
    for idx in np.split(good,1+np.flatnonzero(np.diff(q[good]))):
        if len(idx)>=15:
            out[int(q[idx[0]])] = np.log([np.median(gaps[idx]),np.median(z[1:][idx])])
    return out


def block(m,k):
    v = [m[j] for j in range(k-5,k) if j in m]
    if len(v)>=3:
        return np.r_[np.mean(v,axis=0),len(v)]


def histories(m,k):
    old,recent = block(m,k-5),block(m,k)
    if old is not None and recent is not None:
        return np.column_stack((recent,recent-old)).ravel()


def panel(streams,starts=STARTS):
    by_tag = {tag:minutes(streams[tag],starts[tag]) for tag in sorted(TAGS)}
    scheduled = Counter()
    rows = []
    for u,v in PAIRS:
        if u not in TAGS:
            continue
        for a,b in [(u,v),(v,u)]:
            am,bm = by_tag[a],by_tag[b]
            # Only has to extend through the last possible eligible history.
            for k in range(0,max(bm,default=0)+6,5):
                x = histories(bm,k)
                if x is None:
                    continue
                w = histories(am,k-1)
                if w is None:
                    continue
                scheduled[b[:-1]] += 1
                y = block(bm,k+5)
                if y is not None:
                    rows.append(Decision(a,b,k,np.r_[x,w[2:],w[:2]],y[0]-x[0]))
    return rows,scheduled


def fit(x,y,days,held):
    w = np.array([1/(days==s).sum() for s in days])
    w /= w.sum()
    mu = w@x
    sd = np.sqrt(w@((x-mu)**2))
    sd[np.ptp(x,axis=0)==0] = 1.
    z = (x-mu)/sd
    intercept = w@y
    b = np.linalg.solve(z.T@(w[:,None]*z)+.1*np.eye(z.shape[1]),z.T@(w*(y-intercept)))
    pred = intercept+((held-mu)/sd)@b
    # Augmented least squares with explicit intercept.
    design = np.c_[np.ones(len(y)),z]
    reg = np.diag([0.]+[.1**.5]*len(b))
    aug = np.vstack((np.sqrt(w[:,None])*design,reg))
    beta = np.linalg.lstsq(aug,np.r_[np.sqrt(w)*y,np.zeros(len(b)+1)],rcond=None)[0]
    alt = np.c_[np.ones(len(held)),(held-mu)/sd]@beta
    assert np.max(abs(alt-pred))<1e-10
    return pred,b


def fmt(v):
    return ' '.join(f'{x:.8f}' for x in v)


def score(rows,report=False):
    dates = np.array([r.b[:-1] for r in rows])
    x,y = np.array([r.features for r in rows]),np.array([r.y for r in rows])
    assert all(r.a[:-1]==r.b[:-1] and r.a!=r.b for r in rows)
    daily,losses = [],[]
    for d in sorted(set(dates)):
        test = dates==d
        preds = [np.zeros(test.sum())]
        for n in [6,10,12]:
            p,b = fit(x[~test,:n],y[~test],dates[~test],x[test,:n])
            preds.append(p)
        err = (np.array(preds).T-y[test,None])**2
        losses.extend(err)
        daily.append(err.mean(axis=0))
        if report:
            print(d,test.sum(),'MSE',fmt(daily[-1]),'A pace coefficients',fmt(b[-2:]))
    avg = np.mean(daily,axis=0)
    if report:
        print('equal',fmt(avg),'pooled',fmt(np.mean(losses,axis=0)))
    return 100*(1-avg[-1]/avg[:-1]),sum(e[-1]<e[-2] for e in daily)


def evaluate(rows,scheduled):
    n = Counter(r.b[:-1] for r in rows)
    print('history and scoreable',[(day,scheduled[day],n[day]) for day in DAYS])
    print('totals',sum(scheduled.values()),len(rows))
    if len(n)<3:
        print('insufficient dates')
        return
    gains,wins = score(rows,True)
    print('gains pct',fmt(gains),'wins vs joint depth',wins)
    deleted = []
    for day in DAYS:
        g,_ = score([r for r in rows if r.b[:-1]!=day])
        print('omit',day,fmt(g))
        deleted.append(g[-1])
    enough = len(rows)>=80 and all(n[day]>=10 for day in DAYS)
    passes = min(gains)>=2 and wins>=3 and min(deleted)>0
    print('decision',('advance' if passes else 'failed') if enough else 'insufficient')


if __name__=='__main__':
    evaluate(*panel(load(*sys.argv[1:],subset=TAGS)))
