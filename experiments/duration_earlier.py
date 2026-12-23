"""ED-03 | python -IB duration_earlier.py CHECKOUT S19A_CSV S06_DIR [...]"""
from math import floor,log
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from duration_forward import fmt,load,ridge,select,timing


def measure(sensor,a):
    z = sensor.at(a-15,a,a+1,a+31)
    if z is not None:
        return (z[1]-z[0])/15,(z[3]-z[2])/30


def paired(chosen,sensors):
    pairs = [{},{}]
    for g,(tag,_,kept) in chosen.items():
        records = [[],[]]
        for a,r in kept:
            start,end = timing(r)
            prior = floor(start)-32
            assert prior+31<start and end==a
            both = [measure(sensors[tag],i) for i in [a,prior]]
            if any(val is None for val in both):
                continue
            for side,val in zip(records,both):
                side.append([log(float(r['Duration'])),*val])
        for table,rows in zip(pairs,records):
            table[g] = np.array(rows)
    return pairs


def desc(x,v):
    centered = x-x.mean()
    return (centered@v)/(centered@centered) if np.ptp(x)>0 else float('nan')


def estimate(data,label=None):
    scores = []
    slopes = []
    for g,test in data.items():
        other = [z for k,z in data.items() if k!=g]
        x,v,y = np.vstack(other).T
        w = np.concatenate([np.full(len(a),1./(len(a)*len(other))) for a in other])
        r = y-v
        xt,vt,yt = test.T
        delta,b = ridge(x[:,None],r,w,xt[:,None])
        mu = w@r
        mx = w@x
        sd = np.sqrt(w@((x-mx)**2))
        if np.ptp(x)>0:
            std = (x-mx)/sd
            beta = (w*std)@(r-mu)/(w@(std**2)+.05)
            expected = mu+(xt-mx)*beta/sd
        else:
            expected = np.full(len(xt),mu)
        np.testing.assert_allclose(delta,expected,atol=1e-9,rtol=1e-9)
        err = np.mean(np.abs(np.array([vt,vt+mu,vt+delta])-yt),axis=1)
        scores.append(err)
        slopes.append(b)
        if label:
            print('day',label,g,len(test),fmt([*err,b,desc(xt,yt),desc(xt,yt-vt)]))
    errs = np.array(scores)
    mae = errs.mean(axis=0)
    gains = mae[:2]-mae[-1]
    wins = sum(errs[:,2]<errs[:,1])
    neg = sum(b<0 for b in slopes)
    if label:
        print('summary',label,fmt(mae),'gains',fmt(gains),'pct',fmt(100*gains/mae[:2]),
              'mean wins',wins,'negative',neg,'of',len(data))
    return mae,gains,wins,neg


def evaluate(pairs):
    sizes = [len(v) for v in pairs[0].values()]
    n = len(sizes)
    print('support paired',sum(sizes),n,sizes)
    if n<3 or min(sizes)<1:
        print('decision insufficient pairs')
        return
    support = n>=5 and min(sizes)>=5 and sum(sizes)>=50
    print('audit window group n v mean joint train_slope_per_SD test_raw_slope test_departure_slope')
    mae,gains,wins,neg = estimate(pairs[0],'forward')
    past = estimate(pairs[1],'earlier')[1]
    excess = gains[1]-past[1]
    deleted = []
    for g in pairs[0]:
        forward,earlier = (estimate({k:v for k,v in table.items() if k!=g})[1][1] for table in pairs)
        deleted.append(forward-earlier)
        print('omit',g,fmt([forward,earlier,forward-earlier]))
    print('summary gain difference overall and deletion range',fmt([excess,min(deleted),max(deleted)]))
    print('check scalar and matrix forecasts agree')
    passes = all(gains>=.05*mae[:2]) and 2*wins>n and 2*neg>n and min(excess,min(deleted))>0
    print('decision',('lead' if passes else 'stop correction') if support else 'insufficient support')


if __name__=='__main__':
    rows,sensors = load(*map(Path,sys.argv[1:]))
    evaluate(paired(select(rows,sensors),sensors))
