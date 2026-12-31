"""FL87. Check two named targets and the score weight of encounter 259."""
from collections import Counter
from math import log
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from scores import acquire, gains, logistic, refit

FLAGGED = {44022,44140}


def calc(fc,panel,keys,exclude=()):
    scores = fc.evaluate(panel,subset=keys,exclude=exclude,rotation=False)
    assert set(scores)==keys
    for held in sorted({x['pair'] for x in scores.values()}):
        train = [r for r in panel.rows if r.key in scores and r.pair!=held]
        test = [r for r in panel.rows if r.key in scores and r.pair==held]
        X = np.array([r.design() for r in train])
        T = np.array([r.design() for r in test])
        base = refit(X,np.array([panel.y[r.key] for r in train]),T)
        repeat = refit(X,np.array([r.x for r in train]),T)
        for r,v,u in zip(test,base,repeat):
            assert abs(v-scores[r.key]['eta'])<1e-8
            assert abs(logistic(u)-scores[r.key]['q'])<1e-8
    return scores


def loss(r):
    c = logistic(r['eta'])
    f = logistic(r['eta']+log(1.5)*(r['x']-r['q']))
    v = gains(c,f,r['y'])
    assert abs(v[0]-r['G']) < 1e-10
    return v[:3]


def fmt(values):
    return ' '.join('%.9f'%v for v in values)


def bygroup(rows):
    return {k:np.mean([loss(r) for r in rows if r['pair']==k],0)
            for k in sorted({r['pair'] for r in rows})}


def weights(name,scores):
    values = list(scores.values())
    counts = Counter(r['pair'] for r in values)
    assert counts['259']==22 and len(values)==372
    g = bygroup(values)
    a = np.mean([v for k,v in g.items() if k!='259'],0)
    b = g['259']
    def line(w):
        pred = a*(1-w)+b*w
        tally = sum(loss(r)*(w if r['pair']=='259' else (1-w)/3)/counts[r['pair']]
                    for r in values)
        assert max(abs(pred-tally))<1e-12
        return pred
    print(name, 'log Brier lower')
    for w in (0,22/372,.25,1):
        print('w %.9f'%w,fmt(line(w)))
    print('equal rows',fmt(np.mean([loss(r) for r in values],0)))
    if a[0]*b[0] <= 0:
        w = -a[0]/(b[0]-a[0])
        assert 0<=w<=1 and abs(line(w)[0])<1e-12
        print('log gain zero at %.9f'%w)
    else:
        print('log gain has no zero on [0,1]')


def main(args):
    folder, raw, root = args
    inp = acquire(folder,'inputs','2af34a879145a8f18d1d9be5ad90350fccc4c178')
    fc = acquire(folder,'forecast','d165a0521713837422c20763566eb51f7134dbf5')
    tags = inp.load(raw,root)
    n,r = (fc.build(tags,age=age,rotate=False) for age in (None,30000))
    joint = set(n.y)&set(r.y)
    assert FLAGGED <= joint
    group259 = {v.key for v in n.rows if v.pair=='259'} & joint
    native, aligned = calc(fc,n,joint),calc(fc,r,joint)
    discordant = {k for k in joint if n.y[k] and native[k]['x']==1 and aligned[k]['x']==0}
    print('lost at start',len(discordant),'in 259',len(discordant&group259),
          'also flagged',len(discordant&group259&FLAGGED))
    for i in sorted(FLAGGED):
        print('published target',i,'in 259',i in group259,'lost at start',i in discordant)
    tests = []
    for name,panel,full in [('N',n,native),('R',r,aligned)]:
        weights(name,full)
        for key,remove,exclude in [('two',FLAGGED,()),('group',group259,('259',))]:
            keep = joint-remove
            fit = calc(fc,panel,keep,exclude)
            for label,records in [('fixed',full),('refit',fit)]:
                means = bygroup([records[k] for k in sorted(keep)])
                gain = np.mean(list(means.values()),0)
                print(name,key,label,len(keep),fmt(gain))
                if name=='R' and label=='refit':
                    tests.append(gain[0]<0 and gain[1]>0)
    print('both R refits preserve the score disagreement',all(tests))


if __name__=='__main__':
    main(sys.argv[1:])
