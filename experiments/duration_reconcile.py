"""ED-05 | python -IB duration_reconcile.py CHECKOUT S19A_CSV S06_DIR [...]"""
from collections import Counter,defaultdict
from itertools import product
from math import ceil,log
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0,str(Path(__file__).resolve().parent))
from duration_clock import Sensor,block,load,valid
from duration_forward import fold,observe,select,timing


def pr_end(r):
    return ceil(float(r['TsTo'])+float(r['Duration']))


def pr_calls(rows,sensors,gap):
    best = defaultdict(list)
    for tag,seq in rows.items():
        keep = [r for r in seq if r['decision_tree_coda_type']=='1+1+3'
                and r['Focal'] in ('','0','0.0')]
        best[tag[2:5]].append((len(keep),tag,keep))
    chosen = defaultdict(list)
    for candidates in best.values():
        _,tag,keep = max(candidates,key=lambda tup:tup[:2])
        start,end = sensors[tag].t[[0,-1]]
        last = -10**12
        for r in sorted(keep,key=lambda r:(float(r['TsTo']),float(r['Duration']))):
            e = pr_end(r)
            if int(r['nClicks'])!=5 or float(r['TsTo'])<start+80 or e+30>end or e-last<gap:
                continue
            chosen[block(tag)].append(r)
            last = e
    return {g:v for g,v in sorted(chosen.items()) if len(v)>=5}


def get_bins(sensor,tag,folders):
    path = next(f for d in folders for f in d.glob('sw??_'+tag[2:]+'prh*.mat'))
    mat = loadmat(path,variable_names=['fs','p'])
    fs = float(np.ravel(mat['fs'])[0])
    raw = np.ravel(mat['p'])
    t = sensor.t
    ix = np.minimum(np.floor(np.arange(t[0],t[-1]+2)*fs).astype(int),len(raw)-1)
    assert np.all(np.diff(ix)>0)
    np.testing.assert_allclose(raw[ix[:-1]],sensor.z,equal_nan=True)
    p = np.nan_to_num(raw)
    depth = np.add.reduceat(p[:ix[-1]],ix[:-1])/np.diff(ix)
    return Sensor(t,depth)


def design(groups,sensors,bins,which):
    data = {}
    for g,seq in groups.items():
        X = []
        for r in seq:
            tag = r['Tag']
            if which==0:
                x,y = observe(sensors[tag],timing(r)[1])
            else:
                # Mean over the second starting at e is available only at e+1.
                e = pr_end(r)
                p = bins[tag].at(e,e-15,e-30,e-60,e+30)
                assert p is not None
                v = (p[:3]-p[1:4])/np.array([15,15,30])
                x = [p[0],log(1+max(0,p[0])),*v,*abs(v)]
                y = (p[4]-p[0])/30
            X.append([*x,log(float(r['Duration'])),y])
        data[g] = np.asarray(X)
        assert np.isfinite(data[g]).all()
    return data


def fit_ols(data,g):
    train = [v for k,v in data.items() if k!=g]
    w = np.concatenate([np.full(len(v),len(v)**(-.5)) for v in train])
    A = np.vstack(train)
    test = data[g]
    err = []
    for cols in [[1,2,3,4],[1,2,3,4,8]]:
        z = np.column_stack([np.ones(len(A)),A[:,cols]])
        q = np.column_stack([np.ones(len(test)),test[:,cols]])
        beta = np.linalg.lstsq(w[:,None]*z,w*A[:,-1],rcond=None)[0]
        err.append(np.mean(abs(q@beta-test[:,-1])))
    return [*err,np.mean(abs(test[:,2]-test[:,-1]))]


def score(data,model):
    parts = {}
    for g in data:
        if model==0:
            errors = fold(data,g)[0]
            parts[g] = errors[[4,5,2]]
        else:
            parts[g] = fit_ols(data,g)
    matrix = np.array(list(parts.values()))
    a,b,c = matrix.mean(axis=0)
    return np.array([a,b,c,100*(1-b/a),int(sum(matrix[:,1]<matrix[:,0]))]),parts


def fmt(vals):
    return ' '.join(f'{x:.7f}' for x in vals)


def control(data,method,dense):
    n = sum(map(len,data.values()))
    scores,parts = score(data,method)
    print('check endpoint',method,int(dense),n,len(data),fmt(scores))
    for k,v in parts.items():
        print('group',method,int(dense),k,len(data[k]),fmt(v))
    if method:
        ref = (1027,9,[.1020,.1026,.0959],-.6,5,[-.24,-.36]) if dense else (102,5,[.1098,.1040,.0956],5.3,4,[-.43,-.57])
        corr = np.mean([[np.corrcoef(v[:,-2],m)[0,1] for m in [(v[:,2]+v[:,3])/2,v[:,-1]]]
                        for v in data.values()],axis=0)
        print('check correlation',fmt(corr))
        assert (n,len(data))==ref[:2]
        assert list(np.round(scores[:3],4))==ref[2]
        assert round(scores[3],1)==ref[3] and scores[4]==ref[4] and list(np.round(corr,2))==ref[5]
    else:
        ref = (942,[.0981173,.0997218,.0885640],-1.6353,2) if dense else (101,[.1109937,.1091087,.0977264],1.6983,3)
        assert n==ref[0] and len(data)==5 and list(np.round(scores[:3],7))==ref[1]
        assert round(scores[3],4)==ref[2] and scores[4]==ref[3]


def audit(repo,table,*folders):
    rows,sensors = load(repo,table,*folders)
    chosen = select(rows,sensors)
    pair = {}
    for dense in (False,True):
        pair[0,dense] = {g:[r for _,r in rec[1 if dense else 2]] for g,rec in chosen.items()}
        pair[1,dense] = pr_calls(rows,sensors,0 if dense else 60)
    tags = {r['Tag'] for c in pair.values() for seq in c.values() for r in seq}
    bins = {t:get_bins(sensors[t],t,folders) for t in sorted(tags)}
    for method,dense in product((0,1),(False,True)):
        control(design(pair[method,dense],sensors,bins,method),method,dense)
    print('check endpoints pass')
    for dense in (False,True):
        a,b = [{id(r):r for seq in pair[m,dense].values() for r in seq} for m in [0,1]]
        print('support dense',int(dense),'common ED-only PR-only',len(a.keys()&b.keys()),
              len(a.keys()-b.keys()),len(b.keys()-a.keys()))
        for name,X,Y in [('ED',a,b),('PR',b,a)]:
            for label,ids in [('both',X.keys()&Y.keys()),('only',X.keys()-Y.keys())]:
                counts = Counter((X[i]['Tag'],X[i]['Focal'],int(valid(X[i]))) for i in ids)
                print('members',int(dense),name,label,'tag Focal valid n',sorted(counts.items()))
    cells = {}
    print('audit bits selection pressure fit. 0 ED, 1 PR. MAE history joint carry gain% wins')
    for c,p,m in product([0,1],repeat=3):
        scores,_ = score(design(pair[c,False],sensors,bins,p),m)
        print('summary',c,p,m,fmt(scores))
        cells[c,p,m] = scores
    for i,label in enumerate(['selection','pressure','model']):
        effect = []
        crossings = 0
        for k,start in cells.items():
            if k[i]:
                continue
            finish = cells[k[:i]+(1,)+k[i+1:]]
            effect.append(finish[3]-start[3])
            crossings += int(start[3]<5<=finish[3])
        print('summary',label,'gain change pp range',fmt([min(effect),max(effect)]),'upward crossings',crossings)
    print('decision joint beats carry',sum(int(v[1]<v[2]) for v in cells.values()),'of',len(cells))


if __name__=='__main__':
    audit(*map(Path,sys.argv[1:]))
