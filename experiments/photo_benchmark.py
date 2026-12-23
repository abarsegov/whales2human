"""PF-07. Same arguments as photo_coverage.py."""
from photo_coverage import inputs,shallow,read,WEAR
from scipy.io import loadmat
from pathlib import Path
import sys
import numpy as np

def bench(events,tags,dirs):
    out = []
    for d,wearers in WEAR.items():
        names = sorted(k for k,v in tags.items() if v[0]==d)
        assert len(names)==len(wearers)
        for k,ident in zip(names,wearers):
            name = 'sw'+d[2:4]+'_'+k+'prh10.mat'
            file = next(p/name for p in dirs if (p/name).exists())
            z = loadmat(file,variable_names=['p'])['p'].ravel()
            low = np.flatnonzero(np.isfinite(z)&(z<10))
            high = np.flatnonzero(z>100)
            j = np.unique(low.searchsorted(high)-1)
            starts = low[j[j>=0]]/10
            if k=='091a': starts += (starts>6432)*11.23
            if k=='078c': starts += (starts>16346)*13
            for t,i,seen in events[d]:
                if i!=ident: continue
                own = shallow(k,tags[k],t,13)
                if own<0: continue
                delta = min(abs(starts+tags[k][1]-t),default=float('inf'))
                others = [shallow(q,tags[q],t,13) for q in names if q!=k]
                other = max(others,default=-1)
                out.append((d,delta,own>=2700,other>=2700,seen,other>=0,len(names)))
    return out

def counts(group):
    return [len(group),len({v[0] for v in group})]+[
        sum((v[2],v[3])==pair for v in group) for pair in [(True,True),(True,False),(False,True),(False,False)]
    ]+[sum(v[4] for v in group)]

if __name__=='__main__':
    book,table,bounds,*dirs = map(Path,sys.argv[1:])
    rows = bench(read(book),inputs(table,bounds,dirs),dirs)
    print('own attached total, 5 10 30 s hits, prior photo',len(rows),
          *[sum(x[1]<=s for x in rows) for s in (5,10,30)],sum(x[4] for x in rows))
    print('other attached n dates both ownOnly otherOnly neither priorPhoto')
    paired = [v for v in rows if v[5]]
    for tol in [5,10,30,float('inf')]:
        print(tol,*counts([v for v in paired if v[1]<=tol]))
    primary = [v for v in paired if v[1]<=10]
    print('two tags on date',*counts([v for v in primary if v[6]==2]))
    for d in sorted({v[0] for v in primary}):
        print('drop',d,*counts([v for v in primary if v[0]!=d]))
