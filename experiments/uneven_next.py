"""UR-05 | python -IB uneven_next.py S01_CSV"""
from collections import Counter
from math import log
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

sys.path.insert(0,str(Path(__file__).resolve().parent))
from uneven_context import TAGS,data,forecasts,rebuild


def inputs(r):
    v,w,a = r.b0,r.b1,r.a
    return [log(w.t-v.t),log(a.t-w.t),log(w.third-w.t),log(a.third-a.t),
            float(r.history),float(a.u),float(abs(a.u-r.history))]


def sample(recs):
    counts = Counter()
    rows = []
    for r in forecasts(recs):
        pre = inputs(r)
        seq = recs[r.a.rec]
        i = seq.index(r.a)+1
        if i==len(seq) or seq[i].t>r.a.third+5:
            counts['no_start'] += 1
        elif i+1<len(seq) and seq[i+1].t==seq[i].t:
            counts['tied'] += 1
        elif seq[i].role==0:
            counts['no_role'] += 1
        else:
            z = seq[i]
            assert z.t>r.a.third
            name = 'B' if z.role==r.b1.role else 'A' if z.role==r.a.role else 'third_role'
            counts[name] += 1
            rows.append((r.tag,pre,int(name=='B')))
    assert sum(counts.values())==140
    print('check',*(f'{key}={counts[key]}' for key in ['B','A','third_role','no_start','tied','no_role']))
    return tuple(np.array(x) for x in zip(*rows))


def ridge(train,y,test,penalty):
    center = train.mean(axis=0)
    sd = train.std(axis=0)
    sd[np.ptp(train,axis=0)==0] = 1
    X = np.column_stack([np.ones(len(train)),(train-center)/sd])
    W = np.column_stack([np.ones(len(test)),(test-center)/sd])
    if len(set(y))==1:
        return np.full(len(test),(1+y.sum())/(2+len(y))),0.
    reg = np.full(X.shape[1],float(penalty))
    reg[0] = 0.
    def loss(beta):
        z = X@beta
        return np.logaddexp(0,z).sum()-y@z+reg@(beta**2)
    def grad(beta):
        return X.T@(expit(X@beta)-y)+2*reg*beta
    # Newton steps on the strictly convex penalized likelihood.
    b = np.zeros(X.shape[1])
    for _ in range(80):
        p = expit(X@b)
        hess = X.T@((p*(1-p))[:,None]*X)+np.diag(2*reg)
        step = np.linalg.solve(hess,grad(b))
        if np.max(abs(step))<1e-11:
            break
        alpha = 1.
        while loss(b-alpha*step)>loss(b)+1.e-12:
            alpha *= .5
            assert alpha>1.e-10
        b = b-alpha*step
    assert np.max(abs(grad(b)))<1.e-8
    # Distinct quasi-Newton optimizer with numerical gradients.
    alt = minimize(loss,np.zeros_like(b),method='BFGS',jac='3-point',options={'gtol':1.e-8})
    assert max(abs(grad(alt.x)))<1.e-5
    np.testing.assert_allclose(expit(W@b),expit(W@alt.x),rtol=0,atol=1.e-6)
    return expit(W@b),b[-1]


def assess(tags,x,y,penalty):
    by_day,mixed,signs,losses = [],[],[],[]
    for d in TAGS:
        test = tags==d
        if not test.any():
            continue
        train = ~test
        base = (y[train].sum()+1)/(sum(train)+2)
        p,_ = ridge(x[train,:-1],y[train],x[test,:-1],penalty)
        q,slope = ridge(x[train],y[train],x[test],penalty)
        scores = (np.stack([np.full(len(p),base),p,q],axis=1)-y[test,None])**2
        by_day.append(scores.mean(axis=0))
        losses.extend(scores)
        signs.append(slope<0)
        if len(set(y[test]))==2:
            mixed.append(by_day[-1])
        if penalty==2:
            print('day',d,'n B slope',sum(test),sum(y[test]),f'{slope:+.6f}',*(f'{k:.7f}' for k in by_day[-1]))
    daily = np.array(by_day)
    overall = daily.mean(axis=0)
    gains = daily[:,:2]-daily[:,2,None]
    omitted = (gains.sum(axis=0)-gains)/(len(gains)-1)
    ok = (sum(signs)*2>len(daily) and min(gains.mean(axis=0))>=.005 and np.min(omitted)>0)
    support = len(y)>=50 and min(y.sum(),len(y)-y.sum())>=15 and len(mixed)>=4
    print('support penalty',penalty,'n B mixed dates negative slopes',len(y),sum(y),len(mixed),len(signs),sum(signs))
    for label,z in [('equal',overall),('pooled',np.mean(losses,axis=0)),('mixed',np.mean(mixed,axis=0) if mixed else [])]:
        print('summary',label,*(f'{k:.8f}' for k in z))
    print('check min omit gain',*(f'{k:+.8f}' for k in omitted.min(axis=0)))
    print('decision',penalty,'insufficient' if not support else 'pass' if ok else 'fail')


if __name__=='__main__':
    records = data(Path(sys.argv[1]))
    rebuild(records)
    sample0 = sample(records)
    print('check columns smoothed-rate baseline mismatch')
    for reg in [2,.5,8]:
        assess(*sample0,reg)
