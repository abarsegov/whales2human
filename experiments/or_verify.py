"""OR-04 arithmetic check with the original normal equations and explicit day sets."""
from pathlib import Path
from collections import defaultdict
from itertools import product
import csv
import sys
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from or_fits import predictions, loss
from or_extract import extract

PAIRINGS = [('2015-03-19','2015-03-26'),('2015-03-31','2015-04-01')]


def run(root,source):
    sys.path.insert(0, str(root))
    import study

    class Linked(study.Cases):
        def folds(self,pool,omitted,linked):
            left = sorted(set(self.days)-{d for pair in PAIRINGS for d in pair})
            for hold in PAIRINGS+[(day,) for day in left]:
                if hold != omitted:
                    active = ~np.isin(self.date, omitted)
                    target = np.isin(self.date, hold)
                    yield hold, pool & active & ~target, target & active

    data = Linked(source)
    with source.open(encoding='utf-8-sig',newline='') as f:
        raw=list(csv.DictReader(f))
    tags={r['date']: raw[r['anchor']]['Tag'] for r in data.rows}
    who=defaultdict(set)
    for day, tag in tags.items():
        labels={r['Name'].strip().upper() for r in raw if r['Tag']==tag}
        labels-=set(['','UNKNOWN','UNID','NA','NAN'])
        for label in labels:
            who[label].add(day)
    shared=sorted(tuple(sorted(days)) for days in who.values() if len(days)>1)
    assert shared==[PAIRINGS[0]]
    assert len({*tags.values()})==11
    other=extract(source)
    days=np.array([r['date'] for r in other])
    assert list(days)==list(data.date)
    group=np.array([next((p[0] for p in PAIRINGS if day in p),day) for day in days])
    x=np.array([r['base'] for r in other])
    z=np.array([r['base']+r['extra'] for r in other])
    labels=data.y[data.worlds["40"]]
    assert list(map(tuple,labels[:,data.free]))==list(product((0,1),repeat=5))
    passes=[]
    scores=0
    worst=0.
    for omit in [()]+[tuple(sorted(set(days[group==g]))) for g in sorted(set(group))]:
        use=~np.isin(days,omit)
        pred, n=predictions(x,z,labels.T,days,group,use)
        op,failed=study.operators(data, np.ones(len(days),bool),omit,False)
        assert not failed
        upstream=study.predict(op,labels)
        diff=np.abs(pred[:2,use]-upstream[:,:,use].transpose(0,2,1))
        scores+=diff.size
        worst=max(worst,float(diff.max()))
        for hold,train,test in data.folds(np.ones(len(days),bool),omit,True):
            rates=[labels[:,data.date==d].mean(axis=1) for d in set(data.date[train])]
            assert np.max(abs(pred[2,test]-np.mean(rates,axis=0)))<1e-12
        b,c,_=loss(pred,labels.T,days,use)
        passes.append([b-c>1e-10, .98*b-c>1e-10])
    assert worst<1e-10
    passed=np.asarray(passes).all(axis=0)
    bits=labels[:,data.free]
    assert np.array_equal(passed[1],(bits[:,1]==1)&(bits[:,3]==0)&(bits[:,4]==0))
    print('two linked sets, normal equations vs SVD, probabilities',scores)
    print('max difference',f'{worst:.3g}','training fractions also agree')
    print('above 0 and above 2% across all panels',*passed.sum(axis=1))
    print('same three-bit criterion for 2% verified')


if __name__=='__main__':
    run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]))
