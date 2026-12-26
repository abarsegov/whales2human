"""OR-03/04. Independent selection and a rectangular SVD without PR code."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import csv
import hashlib
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from or_extract import extract, _date

PAIR = ('2015-03-31','2015-04-01')
FIRST, SECOND = '2015-03-02','2015-03-26'
PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


def components(source, rows):
    with source.open(encoding='utf-8-sig',newline='') as f:
        raw = list(csv.DictReader(f))
    chosen = {r['date']:raw[r['anchor']]['Tag'] for r in rows}
    names, focal = defaultdict(set), defaultdict(set)
    missing = 0
    for record in raw:
        date = _date(record['Date'],record['Tag'])
        if chosen.get(date) != record['Tag']:
            continue
        name = record['Name'].strip().upper()
        if name in {'', 'UNKNOWN','UNID','NA','NAN'}:
            missing += 1
            continue
        names[date].add(name)
        if record['Focal'].strip() in ('1','1.0'):
            focal[date].add(name)
    print('tags, single Name, single same focal Name, missing rows',len(chosen),
          sum(len(names[d])==1 for d in chosen),
          sum(len(names[d])==1 and focal[d]==names[d] for d in chosen),missing)
    linked = [set(PAIR)]
    for tag in sorted(set.union(*names.values())):
        group = {d for d in chosen if tag in names[d]}
        if len(group)>1:
            print('shared Name on',*sorted(group))
            linked.append(group)
    partitions = [{d} for d in sorted(chosen)]
    for group in linked:
        touched = [s for s in partitions if s & group]
        partitions = [s for s in partitions if not s & group]+[set.union(*touched)]
    return sorted(tuple(sorted(p)) for p in partitions if len(p)>1)


def weight(dates):
    counts = Counter(dates)
    return np.asarray([1/(len(counts)*counts[d]) for d in dates])


def svd(train, test, w, y):
    # Fit both classes across all completions in one augmented design.
    mean = np.average(train,axis=0,weights=w)
    spread = np.average((train-mean)**2,axis=0,weights=w)**.5
    spread[spread<1e-12] = 1.
    design = lambda x: np.column_stack((np.ones(len(x)),(x-mean)/spread))
    p = train.shape[1]
    penalty = np.column_stack((np.zeros(p),np.eye(p)*np.sqrt(.1)))
    a = np.vstack((design(train)*np.sqrt(w[:,None]),penalty))
    b = np.column_stack((y,1-y))*np.sqrt(w[:,None])
    rhs = np.vstack((b,np.zeros((p,b.shape[1]))))
    beta,_,rank,_ = np.linalg.lstsq(a,rhs,rcond=None)
    assert rank == p+1
    chk = a.T@(a@beta-rhs)
    assert np.max(np.abs(chk))<1e-10
    pos, neg = np.split(np.clip(design(test)@beta,0,1),2,axis=1)
    assert np.min(pos+neg) > 0
    return pos/(pos+neg)


def predictions(x, z, y, dates, group, use):
    result = np.full((3,*y.shape),np.nan)
    support = []
    for hold in sorted(set(group[use])):
        train = use & (group!=hold)
        test = use & (group==hold)
        assert not set(dates[train]) & set(dates[test])
        support.append((int(sum(train)),len(set(dates[train]))))
        if sum(train)<20 or len(set(dates[train]))<4:
            continue
        w = weight(dates[train])
        for i,m in enumerate((x,z)):
            result[i,test] = svd(m[train],m[test],w,y[train])
        result[2,test] = np.average(y[train],axis=0,weights=w)
    return result, min(support)


def loss(pred, y, dates, use):
    w = weight(dates[use])
    return np.stack([np.average(2*(y[use]-p[use])**2,axis=0,weights=w) for p in pred])


def report(rows, linked, clock, label, detail=False):
    x = np.array([r[clock] for r in rows])
    z = np.column_stack((x,[r['extra'] for r in rows]))
    dates = np.array([r['date'] for r in rows])
    groups = np.array([next((p[0] for p in linked if d in p),d) for d in dates])
    free = [i for i,r in enumerate(rows) if r['y'] is None]
    worlds = np.array(list(product((0,1),repeat=len(free))))
    y = np.tile([float(r['y'] or 0) for r in rows],(len(worlds),1)).T.copy()
    y[free] = worlds.T
    removals = [(),*((d,) for d in sorted(set(dates))),*linked]
    if label=='names':
        # Remove whole components only.
        removals = [()]+[tuple(sorted(set(dates[groups==g]))) for g in sorted(set(groups))]
    full = None
    rebuilt, evalonly, refused = {}, {}, []
    print(label,clock,'rows',len(rows),'units',len(set(groups)),'panels',len(removals))
    if detail:
        print('deleted, n, min train, passing vs history (>0, >2%), vs flat (>2%), range of relative gain vs history')
    for omitted in removals:
        use = ~np.isin(dates,omitted)
        pred, support = predictions(x,z,y,dates,groups,use)
        key = '+'.join(omitted) or 'full'
        if not omitted:
            full = pred
        if not np.isfinite(pred[:,use]).all():
            refused.append(key)
            print('unsupported',key,support)
            continue
        rebuilt[key]=loss(pred,y,dates,use)
        evalonly[key]=loss(full,y,dates,use)
        b,c,h = rebuilt[key]
        assert np.min(b)>0 and np.min(h)>0
        if detail:
            rel = 1-c/b
            print(key,int(sum(use)),*support,sum(b-c>1e-10),sum(.98*b-c>1e-10),
                  sum(.98*h-c>1e-10),f"{min(rel):+.7f}",f"{max(rel):+.7f}")
    if refused:
        print('no supported guarantee',len(refused))
        return
    def passall(results, idx, r=.02):
        return np.all([(1-r)*s[idx]-s[1]>1e-10 for s in results.values()],axis=0)
    passed=passall(rebuilt,0)
    pos=passall(rebuilt,0,0.)
    vsflat=passall(rebuilt,2)
    frozen=passall(evalonly,0)
    print('all full refits, above 0 / above 2% / above 2% vs flat / score-only above 2%',
          sum(pos),sum(passed),sum(vsflat),sum(frozen),'of',len(worlds))
    if len(free)==5:
        print('above 2% with provisional zero',sum(passed & (worlds[:,1]==0)),'of',len(worlds)//2)
    worst = np.min([1-result[1]/result[0] for result in rebuilt.values()],axis=0)
    print('best worst gain',f"{max(worst):+.8f}")
    if detail:
        print('passing bit strings',' '.join(''.join(map(str,v)) for v in worlds[passed]) or 'none')
        print('no. with stable >2% over both',sum(passed & vsflat))
    if label in ('date','pair') and clock=='base' and len(free)==5:
        for r in (0,.02):
            ok = lambda key: (1-r)*rebuilt[key][0]-rebuilt[key][1]>1e-10
            assert np.array_equal(ok(FIRST),worlds[:,3]==0)
            assert np.array_equal(ok(SECOND),(worlds[:,1]==1)&(worlds[:,4]==0))
            assert np.array_equal(passall(rebuilt,0,r),ok(FIRST)&ok(SECOND))
        print('two March witness rules exact')
        if label=='date':
            print('all zeros absolute gains full, omit 26 March scoring only, also refit',
                  *(f"{(v[0]-v[1])[0]:+.8f}" for v in [rebuilt['full'],evalonly[SECOND],rebuilt[SECOND]]))


def main(source, mode):
    assert hashlib.sha256(source.read_bytes()).hexdigest()==PIN
    rows=extract(source)
    assert [r['anchor'] for r in rows if r['y'] is None]==[454,1211,3102,3147,3391]
    if mode=='challenge':
        links = components(source,rows)
        print('nonsingletons',links)
        report(rows,links,'base','names',True)
        return
    assert mode=='recount'
    for label,linked in [('date',[]),('pair',[PAIR])]:
        report(rows,linked,'base',label,True)
        report(rows,linked,'issue',label)
        report([r for r in rows if r['anchor']!=1211],linked,'base',label)


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
