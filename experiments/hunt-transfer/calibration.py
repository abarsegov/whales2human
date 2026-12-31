"""FL135. Date-blocked calibration above movement and geometry."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import gate


def data(panel):
    return np.array([(r.row.error,int(r.immediate),int(r.late),ord(who[-1]),r.row.h)
                     for who,v in panel.items() for r in v if np.isfinite(r.row.error)])


def fit(sources):
    z = np.concatenate(sources)
    w = np.concatenate([np.ones(len(d))/len(d) for d in sources])
    y = z[:,0]
    c = np.average(y,weights=w)
    assert abs(c-np.mean([np.mean(d[:,0]) for d in sources]))<1e-9
    params = [c]
    for j in (1,2):
        idx = z[:,j]==1
        if not idx.any() or idx.all():
            return None
        a,b = [np.average(y[u],weights=w[u]) for u in (~idx,idx)]
        design = np.column_stack((np.ones(len(y)),idx))
        wt = np.sqrt(w)
        beta,_,rank,_ = np.linalg.lstsq(design*wt[:,None],y*wt,rcond=None)
        assert rank==2
        np.testing.assert_allclose(beta,[a,b-a],rtol=0,atol=1e-9)
        params.extend([a,b])
    return params


def predictions(d,params):
    c,a,b,e,f = params
    return np.column_stack((np.full(len(d),c),np.where(d[:,1],b,a),np.where(d[:,2],f,e)))


def score(d,params):
    n = len(d)
    y = d[:,0]
    hat = predictions(d,params)
    residual = y[:,None]-hat
    loss = residual**2
    mse = loss.mean(axis=0)
    diff = loss[:,[0,2]]-loss[:,1:2]
    gains = diff.mean(axis=0)
    # Independent cell identity: the common sum of y^2 cancels.
    check = np.zeros(2)
    for i in (0,1):
        for j in (0,1):
            v = y[(d[:,1]==i)&(d[:,2]==j)]
            c = np.array([params[0],params[3+j]])
            k = params[1+i]
            check += (c-k)*((c+k)*len(v)-2*v.sum())/n
    np.testing.assert_allclose(check,gains,rtol=0,atol=1e-8)
    split = [diff[d[:,1]==i,0].sum()/n for i in (1,0)]
    assert abs(sum(split)-gains[0])<1e-8
    return gains,np.sqrt(mse[[0,2]])-np.sqrt(mse[1]),split


def ceiling(d):
    x,y = d[:,1]==1,d[:,0]
    if not x.any() or x.all():
        return 0.,0.
    a,b = y[~x].mean(),y[x].mean()
    best = y.var()-np.mean((y-np.where(x,b,a))**2)
    assert abs(best-x.mean()*(1-x.mean())*(b-a)**2)<1e-8
    return b-a,best


def fmt(*parts):
    return ' '.join('%+.8f'%z for x in parts for z in x)


def evaluate(panel):
    dates = sorted({k[:3] for k in panel},reverse=True)
    bydate = {d:data({k:v for k,v in panel.items() if k[:3]==d}) for d in dates}
    summaries = []
    print('parameters C I0 I1 D0 D1 incrementI incrementD')
    print('row n confirmed delayed, MSE gain C D, RMSE gain C D, C gain from immediate and other')
    for date,d in bydate.items():
        train = {k:z for k,z in bydate.items() if k!=date}
        assert date not in train and len(train)==2
        p = fit(list(train.values()))
        if p is None:
            print('unsupported',date)
            continue
        print('parameters',date,fmt(p,[p[2]-p[1],p[4]-p[3]]))
        summaries.append(score(d,p)[0])
        for name,q in [(date,d)]+[(date+chr(int(i)),d[d[:,3]==i]) for i in np.unique(d[:,3])]:
            print('row',name,len(q),int(q[:,1].sum()),int(q[:,2].sum()),fmt(*score(q,p)))
        omit = np.array([score(
            d[(d[:,3]!=a)|(d[:,4]!=h)],p)[0] for a,h in sorted(set(map(tuple,d[:,3:])))])
        print('omit',date,len(omit),'min max',fmt(omit.min(axis=0),omit.max(axis=0)))
        for k,u in train.items():
            other = fit([u])
            if other is None:
                print('single unsupported',date,k)
            else:
                print('single test train',date,k,'coef gains',fmt(other,score(d,other)[0]))
        print('in-sample increment and ceiling',date,fmt(ceiling(d)))
    if len(summaries)==3:
        print('equal dates',fmt(np.mean(summaries,axis=0)),'all positive',bool(np.all(np.array(summaries)>0)))


if __name__=='__main__':
    evaluate(gate.reconstruct(Path(sys.argv[1])))
