"""FL169. Retrospective per-date upper bounds, not deployable fits."""
from pathlib import Path
import sys

import numpy as np

from audit import inputs
from prefix import masks


def close(a,b):
    np.testing.assert_allclose(a,b,atol=1e-8,rtol=0)


def fit(train,test,w,y):
    # An explicit intercept and extra penalty rows rather than normal equations.
    avg = w @ train / w.sum()
    fixed = np.ptp(train,axis=0)==0
    avg[fixed] = train[0,fixed]
    sd = np.sqrt(w @ (train-avg)**2/w.sum())
    sd[fixed] = 1.
    def design(x):
        return np.column_stack([np.ones(len(x)),(x-avg)/sd])
    weight = np.sqrt(w)
    k = train.shape[1]
    regularizer = np.column_stack([np.zeros(k),np.sqrt(20.)*np.eye(k)])
    a = np.vstack([weight[:,None]*design(train),regularizer])
    b = np.r_[weight*y,np.zeros(k)]
    c = np.linalg.lstsq(a,b,rcond=None)[0]
    return design(test)@c, c[-1]/sd[-1]


def median(r,d):
    keep = d!=0.
    if not np.any(keep):
        return 0.
    coeff,wt = r[keep]/d[keep], np.abs(d[keep])
    order = np.argsort(coeff)
    return coeff[order[np.searchsorted(np.cumsum(wt[order]),wt.sum()/2)]]


def main(file,root):
    p,tables,groups = inputs(file,root)
    rows,_ = p.cases(masks(root,tables,groups)['prefix'],groups)
    scores = p.losses(rows)
    assert len(rows)==len(scores)==851
    X = np.asarray([r.features for r in rows],float)
    x = np.asarray([r.mark for r in rows],float)
    y = np.asarray([r.target for r in rows],float)
    labels,ids,counts = np.unique([r.group for r in rows],return_inverse=True,return_counts=True)
    assert X.shape==(851,13) and len(labels)==7 and x.sum()==380
    items = []
    print('date n training_b zero history best_nonnegative_b MAE gain best_signed_b MAE gain')
    for k,day in enumerate(labels):
        te = ids==k
        tr = ~te
        w = 1./counts[ids[tr]]
        w *= tr.sum()/w.sum()
        def nuisance(t):
            return fit(X[tr],X[te],w,t)[0]
        h,q = nuisance(y[tr]),nuisance(x[tr])
        r,d = y[te]-h,x[te]-q
        full = np.column_stack([X,x])
        free,bfit = fit(full[tr],full[te],w,y[tr])
        close(h+bfit*d,free)
        close(free,p.predict(full[tr],y[tr],w,full[te]))
        records = [a for a in scores if a[1]==day]
        assert [a[0] for a in records]==[row.key for row in rows if row.group==day]
        close(h,[a[4] for a in records])
        close(h+max(0.,bfit)*d,[a[5] for a in records])
        best = median(r,d)
        knots = np.r_[0.,r[d!=0]/d[d!=0]]
        losses = np.mean(abs(r-knots[:,None]*d),axis=1)
        zero,base = np.mean(abs(y[te])),np.mean(abs(r))
        values = [zero,base]
        for b,ok in [(max(best,0.),knots>=0),(best,np.ones_like(knots,bool))]:
            loss = np.mean(abs(r-b*d))
            close(loss,losses[ok].min())
            close(h+b*d,nuisance(y[tr]-b*x[tr])+b*x[te])
            close(h+b*d,p.predict(X[tr],y[tr]-b*x[tr],w,X[te])+b*x[te])
            values.extend([b,loss,base-loss])
        items.append(values)
        print(day,te.sum(),*(f'{s:.8f}' for s in [bfit,*values]))
    a = np.asarray(items)
    close(a[:,1].mean(),p.report(scores)['mae'][1])
    for name,j in [('nonnegative',4),('signed',7)]:
        loss,gain = a[:,j-1],a[:,j]
        print(name,'min MAE, max gain, dates improving, excess over zero, shortfall from 1 m',
              f'{loss.mean():.8f}',f'{gain.mean():.8f}',(gain>1e-8).sum(),
              f'{(loss-a[:,0]).mean():.8f}',f'{1-gain.mean():.8f}')
    print('all predictions, exact breakpoints and refits agree within 1e-8 m')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
