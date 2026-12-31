"""FL158. Paired contrasts with identical B minutes and real training data."""
from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from replay import original
from clocks import cache_panels, combine

NAMES = 'RCJG'
BASE = 'CJR'


def predict(p,train,test):
    # Fit once per model and date. The only test inputs to the transform
    # use location and scale estimated on the observed training dates.
    w = p.weights(train,np.arange(len(train['y'])))
    y = train['y']
    scores = {}
    for name,cols in zip(NAMES,(7,16,16,16)):
        x,z = p.context(train['X'][:,:cols],test['X'][:,:cols],w)
        if name in 'CG':
            def extra(d):
                cue = d['C']
                return np.column_stack([cue,cue*d['X'][:,6]]) if name=='G' else cue[:,None]
            a,b,_ = p.standard(extra(train),extra(test),w)
            x,z = np.column_stack([x,a]),np.column_stack([z,b])
        gram = x.T@(w[:,None]*x)
        gram.flat[::len(gram)+1] += .1
        gram[0,0] -= .1
        scores[name] = np.clip(z@np.linalg.solve(gram,x.T@(w*y)),0,1)
    return np.column_stack([scores[name] for name in NAMES])


def index(d,delta):
    ans = {}
    for i,(di,t) in enumerate(zip(d['direction'],d['t'])):
        key = di,int(t)-delta.get(di.split('>')[1],0)
        assert key not in ans
        ans[key] = i
    return ans


def compare(p,r,v,offset,pr,pv,shared):
    bi,bj = index(r,{}),index(v,offset)
    keys = sorted(bi.keys() & bj.keys())
    assert len(keys)==shared
    a = np.array([bi[k] for k in keys],dtype=int)
    b = np.array([bj[k] for k in keys],dtype=int)
    assert np.array_equal(r['y'][a],v['y'][b])
    assert np.array_equal(r['X'][a,:7],v['X'][b,:7])
    assert np.max(np.abs(pr[a,0]-pv[b,0]))<1e-12
    ds = r['direction'][a]
    dirs = np.unique(r['direction'])
    counts = [sum(ds==di) for di in dirs]
    changed = int(sum(r['C'][a]!=v['C'][b]))
    if not min(counts):
        return None,counts,changed
    w = p.weights(r,a)
    losses = np.stack([(pr[a]-r['y'][a,None])**2,(pv[b]-v['y'][b,None])**2],axis=-1)
    means = np.einsum('i,ijk->jk',w,losses)
    check = np.mean([losses[ds==di].mean(axis=0) for di in dirs],axis=0)
    assert np.max(abs(means-check))<1e-12
    assert abs(means[0,0]-means[0,1])<1e-12
    diffs = []
    for name in BASE:
        j = NAMES.index(name)
        real,shifted = means[j]-means[-1]
        direct = losses[:,j,:]-losses[:,-1,:]
        val = float(np.mean([np.mean((direct[:,0]-direct[:,1])[ds==di]) for di in dirs]))
        assert abs(real-shifted-val)<1e-12
        diffs.append([real,shifted,val])
    return (means,np.array(diffs)),counts,changed


def main(root):
    p,tables,d,_ = original(root)
    _,ref = p.score(d,return_predictions=True)
    variants = cache_panels(p,tables,d)
    all_scores,all_changes,mins = [],[],[]
    missing = 0
    coverage = []
    for g,group in enumerate(variants):
        mask = d['g']==g
        r = p.subset(d,mask)
        train = p.subset(d,~mask)
        panels = [r]+[q[0] for q in group]
        z = combine(panels)
        assert set(train['g']).isdisjoint(set(z['g'])) and set(z['g'])=={g}
        forecasts = predict(p,train,z)
        cuts = np.cumsum([len(q['C']) for q in panels])[:-1]
        pr,*pv = np.split(forecasts,cuts)
        for j,name in enumerate(NAMES):
            assert np.max(abs(pr[:,j]-ref[name][mask]))<1e-12
        means,changes,num = [],[],[]
        for alt,(v,move,shared,complete) in zip(pv,group,strict=True):
            got,counts,changed = compare(p,r,v,move,pr,alt,shared)
            mins.extend(counts)
            num.append([shared,changed])
            if got is None:
                missing += 1
                continue
            assert complete
            means.append(got[0])
            changes.append(got[1])
        coverage.append(np.array(num))
        print('paired',p.GROUPS[g][0],len(r['C']),'shared,changed per offset',*('%d,%d'%tuple(x) for x in num))
        all_scores.append(means)
        all_changes.append(np.array(changes))
    print('direction counts min max',min(mins),max(mins),'incomplete date/offsets',missing)
    if missing:
        return
    joint = np.array([np.mean(combo,axis=0) for combo in product(*all_changes)])
    cover = np.array([np.sum(combo,axis=0) for combo in product(*coverage)])
    assert len(joint)==len(cover)==1152
    for lab,x in zip(('shared','changed'),cover.T):
        print(lab,'min mean max',min(x),'%.6f'%np.mean(x),max(x))
    daily = np.array([c.mean(axis=0) for c in all_changes])
    scores = np.mean([np.mean(s,axis=0) for s in all_scores],axis=0)
    assert np.max(abs(joint.mean(axis=0)-daily.mean(axis=0)))<1e-12
    def fmt(x):
        return ' '.join('%.12f'%v for v in x)
    print('paired losses real displaced')
    for j,k in enumerate(NAMES):
        print(k,fmt(scores[j]))
    print('contrast per date C-G J-G R-G, real gain minus displaced gain')
    for g,row in enumerate(daily):
        print(p.GROUPS[g][0],fmt(row[:,2]))
    for i,name in enumerate(BASE):
        col = daily[:,i,2]
        loo = (sum(col)-col)/6
        win = int(sum(col>0))
        broad = col.mean()>0 and win>=6 and min(loo)>0
        print(name+'-G real displaced difference',fmt(daily[:,i,:].mean(axis=0)),
              'dates',win,'omit range',fmt((min(loo),max(loo))),
              'displaced at least paired real',int(sum(joint[:,i,2]<=1e-12)),'of',len(joint),
              'stable',bool(broad))
        assert np.max(abs(scores[NAMES.index(name)]-scores[-1]-daily[:,i,:2].mean(axis=0)))<1e-12
    rel = 1-scores[-1,0]/scores[1,0]
    print('relative C-G real %.12f'%rel,'beats R, J',bool(scores[-1,0]<scores[0,0]),bool(scores[-1,0]<scores[2,0]))
    print('observed forecasts verified, recipient inputs, outcomes and R predictions identical')


if __name__=='__main__':
    main(Path(sys.argv[1]))
