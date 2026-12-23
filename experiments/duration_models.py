"""ED-06 | python -IB duration_models.py CHECKOUT S19A_CSV S06_DIR [...]"""
from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from duration_reconcile import design,fmt,get_bins,load,pr_calls,select
from duration_forward import ridge


def estimates(data,g,small,ols):
    test = data[g]
    train = [v for k,v in data.items() if k!=g]
    w = np.concatenate([np.full(len(v),1/(len(v)*len(train))) for v in train])
    A = np.vstack(train)
    features = [1,2,3,4] if small else list(range(8))
    errors = []
    for side in [features,features+[8]]:
        x,q,y = A[:,side],test[:,side],A[:,-1]
        if ols:
            X = np.column_stack([np.ones(len(x)),x])*np.sqrt(w[:,None])
            Y = y*np.sqrt(w)
            Q = np.column_stack([np.ones(len(q)),q])
            pred = Q@np.linalg.lstsq(X,Y,rcond=None)[0]
            check = Q@(np.linalg.pinv(X)@Y)
            np.testing.assert_allclose(pred,check,rtol=1e-8,atol=1e-8)
        else:
            pred = ridge(x,y,w,q)[0]
        errors.append(np.mean(abs(pred-test[:,-1])))
    return errors+[np.mean(abs(test[:,2]-test[:,-1]))]


def audit(repo,table,*folders):
    rows,sensors = load(repo,table,*folders)
    chosen = select(rows,sensors)
    cohorts = [{g:[r for _,r in rec[2]] for g,rec in chosen.items()},pr_calls(rows,sensors,60)]
    tags = {r['Tag'] for c in cohorts for seq in c.values() for r in seq}
    bins = {t:get_bins(sensors[t],t,folders) for t in sorted(tags)}
    results = {}
    for c,p in product([0,1],repeat=2):
        data = design(cohorts[c],sensors,bins,p)
        for m,o in product([0,1],repeat=2):
            rows = []
            for g in data:
                errors = estimates(data,g,m,o)
                print('group',c,p,m,o,g,len(data[g]),fmt(errors))
                rows.append(errors)
            a,b,d = np.mean(rows,axis=0)
            results[c,p,m,o] = np.array([a,b,d,100*(1-b/a)])
    checked = 0
    with Path(__file__).with_name('ed5.txt').open(encoding='utf-8') as src:
        for line in src:
            v = line.split()
            if v[:2] not in [['summary','0'],['summary','1']]:
                continue
            c,p,m = map(int,v[1:4])
            diff = abs(np.array(list(map(float,v[4:8])))-results[c,p,m,m])
            assert np.max(diff[:3])<=1e-7 and diff[3]<=1e-6
            checked += 1
    assert checked==8
    print('check eight earlier results, unpenalized pseudoinverse and ridge solutions')
    print('audit selection timing compact unpenalized history joint carry gain_pct')
    for k,v in results.items():
        print('cell',*k,fmt(v))
    for i,label in [(2,'compact'),(3,'unpenalized')]:
        diffs = []
        counts = 0
        for k,v in results.items():
            if k[i]:
                continue
            z = results[k[:i]+(1,)+k[i+1:]]
            counts += int(v[-1]<5<=z[-1])
            diffs.append((z-v)[[0,1,3]])
        print('summary',label,'crossings',counts,'of',len(diffs),
              'min history joint pp',fmt(np.min(diffs,axis=0)),'max',fmt(np.max(diffs,axis=0)))
    print('decision beats persistence',sum(int(v[1]<v[2]) for v in results.values()),'of',len(results))


if __name__=='__main__':
    audit(*map(Path,sys.argv[1:]))
