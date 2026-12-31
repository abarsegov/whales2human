"""FL90b. Unpruned observed gap histograms for every local product."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from scan import read, weights, table_set, peak


def hist(grid, values, side):
    # right insertion bins count values strictly less than each grid point.
    indices = np.searchsorted(grid,values.ravel(),side=side)
    return np.bincount(indices,minlength=len(grid)+1).cumsum()[:-1].astype(np.int32)


def scores(grid, rows):
    left,right = [hist(grid,rows[0],side) for side in ('right','left')]
    return np.stack([hist(grid,rows,'right')-len(rows)*left,
                     len(rows)*right-hist(grid,rows,'left'),right-left])


def run(path):
    meta,active,shared,variants = read(path)
    w = weights(meta).ravel()
    for panel in range(2):
        fixed,groups = table_set(shared,variants,panel)
        allblocks = [fixed]+[b for g in groups for b in g]
        grid = np.unique(np.concatenate([b.rows[0] for b in allblocks]))
        sums = scores(grid,fixed.rows)[None,:,:]
        deficit = np.array([fixed.cut])
        for group in groups:
            step = np.stack([scores(grid,b.rows) for b in group])
            sums = (sums[:,None]+step[None]).reshape(-1,3,len(grid))
            deficit = (deficit[:,None]+np.array([b.cut for b in group])).ravel()
        assert np.min(sums[:,2])>=0 and len(sums)==len(w)
        low,high = (np.where(sums[:,2]>0,sums[:,i],-10**8) for i in (0,1))
        pos,neg = low.max(1),high.max(1)
        target = np.maximum(pos,neg)
        assert np.array_equal(peak(0,fixed,groups).ravel(),target)
        assert np.all(target>=deficit)
        print('panel',panel+1,'absolute departure numerator',target.min(),target.max())
        print('surplus reaches peak',w[neg>=pos].sum(),'sign ties',w[neg==pos].sum(),
              '2.5 deficit reaches peak',w[deficit==target].sum())
        print('smallest peak minus 2.5 numerator',(target-deficit).min())
        for name,values in [('below',low),('through',high)]:
            which = values==target[:,None]
            places = np.flatnonzero(np.any(which,axis=0))
            print(name, 'locations',len(places), 'worlds with multiple locations',
                  w[which.sum(1)>1].sum())
            if len(places):
                print('range %.9f to %.9f'%(grid[places[0]],grid[places[-1]]))
                if len(places)<=10:
                    for i in places:
                        print('at %.9f'%grid[i], w[which[:,i]].sum())
    print('all unpruned observed histograms match scan maxima')


if __name__=='__main__':
    run(sys.argv[1])
