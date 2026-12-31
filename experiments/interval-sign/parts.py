"""FL115. Separate the change in timing from the chance of another mark."""
from collections import Counter
from itertools import combinations_with_replacement
from math import fsum
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import cdf
from cdf import H,aggregate,vector
from support import load_inputs


def project(x,y):
    # Construct the lower convex envelope of cumulative time-weighted sums.
    # Its right slopes are the fitted nondecreasing forecast.
    values = np.r_[0.,np.cumsum(np.diff(x)*y)]
    def slope(a,b):
        return (values[b]-values[a])/(x[b]-x[a])
    out = np.empty(len(y))
    a = 0
    while a<len(y):
        b = min(range(a+1,len(x)),key=lambda j:slope(a,j))
        out[a:b] = np.clip(slope(a,b),0.,1.)
        a = b
    # At exactly zero cumulative terminal slopes avoid recreating an
    # unidentified probability from cancellation in cumulative sums.
    ref = cdf.pava(y,np.diff(x))
    assert np.max(np.abs(out-ref))<1e-9
    return ref


def predict(train,test,arm):
    counts = Counter(z.day for z in train)
    w = np.array([1/(len(counts)*counts[t.day]) for t in train])
    x,e = [np.array([vector(z,arm) for z in data]) for data in (train,test)]
    avg = np.average(x,axis=0,weights=w)
    scale = np.sqrt(np.average((x-avg)**2,axis=0,weights=w))
    scale[scale<1e-10] = 1.
    def design(v):
        return np.column_stack((np.ones(len(v)),(v-avg)/scale))
    x,e = design(x),design(e)
    y = np.array([z.across for z in train])
    edges = np.unique([0.,*y,H])
    rhs = (y[:,None]<=edges[:-1]).astype(float)
    ridge = np.diag([0.]+[.05]*(x.shape[1]-1))
    raw = e@np.linalg.solve(x.T@(x*w[:,None])+ridge,x.T@(rhs*w[:,None]))
    # Use FL114 arithmetic for exact zero decisions, checked independently.
    root = np.sqrt(w[:,None])
    train_x = np.asarray([vector(z,arm) for z in train])
    test_x = np.asarray([vector(z,arm) for z in test])
    centre = w@train_x
    sd = np.sqrt(w@(train_x-centre)**2)
    sd[sd<1e-10] = 1.
    scaled = (train_x-centre)/sd
    aug = np.vstack([root*np.column_stack((np.ones(len(w)),scaled)),np.sqrt(.05)*np.eye(len(sd)+1)[1:]])
    beta = np.linalg.lstsq(aug,np.vstack([root*rhs,np.zeros((len(sd),len(edges)-1))]),rcond=None)[0]
    ref = beta[0]+((test_x-centre)/sd)@beta[1:]
    assert np.max(np.abs(ref-raw))<1e-9
    result = []
    for original,alternate in zip(ref,raw):
        forecast = project(edges,original)
        assert np.max(np.abs(project(edges,alternate)-forecast))<1e-9
        result.append(forecast)
    return edges,result


def bounds(q,y):
    late = H-y
    return (1-q)**2*late,max(q*q*y+(1-q)**2*late,late)


def crps(edges,f,y):
    # Integrate the squared error directly on the two sides of each break.
    return fsum(float(v)**2*max(0,min(y,b)-a)+(1-float(v))**2*max(0,b-max(y,a))
                for a,b,v in zip(edges,edges[1:],f))


def cross(edges,q,forecast,y):
    if forecast[-1]==0:
        return bounds(q,y)
    value = crps(edges,q*(forecast/forecast[-1]),y)
    return value,value


def split(edges,l,r,y):
    ll,rr = (crps(edges,f,y) for f in (l,r))
    lr = cross(edges,l[-1],r,y)
    rl = cross(edges,r[-1],l,y)
    timing = ((ll-lr[1]+rl[0]-rr)/2,(ll-lr[0]+rl[1]-rr)/2)
    event = ((ll-rl[1]+lr[0]-rr)/2,(ll-rl[0]+lr[1]-rr)/2)
    diff = ll-rr
    assert timing[1]>=timing[0]-1e-13 and event[1]>=event[0]-1e-13
    assert max(abs(diff-t-p) for t,p in zip(timing,reversed(event)))<1e-12
    assert abs(cdf.score(edges,l,y)[0]-ll)<1e-10 and abs(cdf.score(edges,r,y)[0]-rr)<1e-10
    brier = (l[-1]-float(y<H))**2-(r[-1]-float(y<H))**2
    return (1000*diff,*(1000*t for t in timing),*(1000*p for p in event),brier)


def fixtures():
    grid = np.linspace(0,H,5)
    for q in (0,.3,1):
        for y in grid[1:]:
            scores = [crps(grid,q*np.array(v)/4,y) for v in combinations_with_replacement(range(5),4)]
            assert np.allclose((min(scores),max(scores)),bounds(q,y),rtol=0,atol=1e-12)
    for v in ([.9,.5,.7,1.2],[-.2,.6,.2,.2]):
        project(grid,np.array(v))
    a = np.array([0.,.1,.1,.3])
    assert max(abs(v) for v in split(grid,a,a,.31))<1e-11
    assert max(abs(v) for v in split(grid,a,2*a,.31)[1:3])<1e-11
    assert max(abs(v) for v in split(grid,a,np.array([.1,.2,.25,.3]),.25)[3:5])<1e-11
    assert split(grid,np.zeros(4),a,H)[1]<split(grid,np.zeros(4),a,H)[2]


def collect(rows):
    results = []
    for block in sorted({r.block for r in rows}):
        train = [r for r in rows if r.block!=block]
        test = [r for r in rows if r.block==block]
        assert len({r.block for r in train})>=2
        predictions = {arm:predict(train,test,arm) for arm in 'ABDS'}
        edges = predictions['A'][0]
        assert all(np.array_equal(e,edges) for e,_ in predictions.values())
        for j,r in enumerate(test):
            obs = {arm:v[j] for arm,(_,v) in predictions.items()}
            gains = [split(edges,obs[l],obs[h],r.across) for l,h in ['AB','DS']]
            results.append((r,gains,tuple(int(obs[k][-1]==0) for k in 'ABDS')))
    return results


def report(tag,parts,by_block=False):
    assert parts
    n = len(parts)
    dates = len({r.day for r,_,_ in parts})
    bs = len({r.block for r,_,_ in parts})
    zeros = [sum(col) for col in zip(*(v for _,_,v in parts))]
    print(tag,n,dates,bs,'zero ABDS',*zeros)
    out = []
    for j,key in enumerate(['AB','DS']):
        summary = [aggregate([(r,float(g[j][i])) for r,g,_ in parts],by_block) for i in range(6)]
        print(key,'%+.8f tim [%+.8f,%+.8f] pr [%+.8f,%+.8f] br %+.8f'%tuple(summary))
        out.append(summary)
    return out


def unresolved(items):
    return [p for p in items if p[0].inferred is None]


def main(args):
    fixtures()
    rows = cdf.panel(args)
    _,cases,_ = load_inputs(args)
    assert all(r.day==c.date and r.x==c.features and r.within==c.y for c,r in zip(cases,rows))
    near = {id(r) for r,c in zip(rows,cases) if c.endpoint_near_mark}
    unlinked = [r for r,c in zip(rows,cases) if not c.linked]
    assert len(unlinked)==102
    results = collect(rows)
    whole = report('full',results)
    chosen = unresolved(results)
    selected = report('unresolved',chosen)
    assert np.allclose([v[0] for v in whole+selected],[-.22419535,-.38260302,.18727788,1.52189308],
                       atol=1e-7,rtol=0)
    groups = report('by block unresolved',chosen,True)
    report('no close endpoint unresolved',[p for p in chosen if id(p[0]) not in near])
    checks = [groups[1]]
    for tag,sub in [('unlinked',unlinked)]+[
                ('omit '+k,[r for r in rows if r.block!=k]) for k in sorted({r.block for r in rows})]:
        if len({r.block for r in sub})<3:
            print(tag,'insufficient training blocks')
            checks.append([0.,0.])
            continue
        refit = unresolved(collect(sub))
        checks.append(report(tag,refit)[1])
    print('stable timing',selected[1][1]>=1 and selected[1][0]>0 and
          all(v[0]>0 and v[1]>0 for v in checks))
    print('finite-grid bounds, projections, regression, earlier gains and attribution sums verified')


if __name__=='__main__':
    main(sys.argv[1:])
