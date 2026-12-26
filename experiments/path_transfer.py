"""PS-03. Same arguments as path_strength.py."""
from dataclasses import replace
from pathlib import Path
import sys
import numpy as np
from path_strength import check, load, reconstruct

def lower(values,weights):
    order = np.argsort(values)
    sums = np.cumsum(weights[order])
    return values[order[np.searchsorted(sums,sums[-1]/2)]]

def ordered(x,y,w):
    levels,ix = np.unique(x,return_inverse=True)
    if not len(levels): return levels,levels
    grid = np.unique(np.r_[0,y,1])
    costs = np.zeros((len(levels),len(grid)))
    np.add.at(costs,ix,w[:,None]*abs(y[:,None]-grid))
    for j in range(1,len(levels)):
        costs[j] += np.minimum.accumulate(costs[j-1])
    idx = len(grid)-1
    fit = np.zeros_like(levels)
    for j in reversed(range(len(levels))):
        idx = int(np.argmin(costs[j,:idx+1]))
        fit[j] = grid[idx]
    # Direct interval formula, independent of the DP recurrence.
    block = {}
    for j in range(len(levels)):
        for k in range(j,len(levels)):
            sel = (ix>=j)&(ix<=k)
            block[j,k] = lower(y[sel],w[sel])
    ref = [max(min(block[j,k] for k in range(t,len(levels)))
               for j in range(t+1)) for t in range(len(levels))]
    assert np.allclose(fit,ref,rtol=0,atol=1e-11)
    return levels,fit

def predict(rows,test,field='da',right=False):
    train = [r for r in rows if r.day!=test]
    counts = {r.day:sum(v.day==r.day for v in train) for r in train}
    x = np.array([getattr(r,field) for r in train])
    y = np.array([np.clip((r.y-r.m)/(1-r.m),0,1) for r in train])
    w = np.array([(1-r.m)/counts[r.day] for r in train])
    assert min(w)>0
    pos = x>0
    levels,fit = ordered(x[pos],y[pos],w[pos])
    const = lower(y[pos],w[pos]) if pos.any() else 0
    always = lower(y,w)
    pred = []
    for r in rows:
        if r.day!=test: continue
        q = getattr(r,field)
        u = 0
        if q>0 and len(fit):
            if right: u = fit[min(len(fit)-1,levels.searchsorted(q))]
            else: u = np.r_[0,fit][levels.searchsorted(q,side='right')]
        pred.append(r.m+(1-r.m)*np.array([0,u,const*(q>0),always]))
    return np.array(pred)

def report(rows,field='da',right=False):
    out = []
    print(field,'upper' if right else 'lower','day n changed MAE history curve constant always')
    for day in sorted({r.day for r in rows}):
        p = predict(rows,day,field,right)
        altered = [replace(r,y=1-r.y) if r.day==day else r for r in rows]
        assert np.array_equal(p,predict(altered,day,field,right))
        y = np.array([r.y for r in rows if r.day==day])
        err = abs(y[:,None]-p).mean(axis=0)
        out.append(err)
        print(day,len(y),int(sum(p[:,0]!=p[:,1])),*['%.9f'%v for v in err],'gain %.9f'%(err[0]-err[1]))
    avg = np.mean(out,axis=0)
    gain = [v[0]-v[1] for v in out]
    worst = min((sum(gain)-g)/2 for g in gain)
    ok = avg[0]-avg[1]>=.01 and avg[1]<min(avg[2:]) and worst>0
    print('mean',*['%.9f'%v for v in avg],'gain %.9f min omission %.9f'%(avg[0]-avg[1],worst),'pass',bool(ok))

if __name__=='__main__':
    table,*dirs = map(Path,sys.argv[1:])
    rows = reconstruct(*load(table,dirs))
    check(rows)
    report(rows)
    report(rows,'db')
    report(rows,right=True)
    print('outcome substitution and interval checks passed')
