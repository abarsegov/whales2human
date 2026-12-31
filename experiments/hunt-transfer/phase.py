"""FL128. Retain every tested phase origin and all control coverage counts."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import direct
from holdout import fit

MODES = ('all','same','apart')
POOL = ('self','apart','self-clean','apart-clean','clean')


def geometry(src,a,b,p):
    left,right = direct.recount(a,b,p)
    g = p.g
    pred,_ = fit(b,g)
    depth = a.depth(g-5)
    outcome = np.abs(b.depth(g)+pred-depth)-np.abs(b.depth(g+60)-depth)
    side = np.sign(depth-b.depth(g))
    cells = defaultdict(list)
    for j,label in enumerate(zip(left,right,side)):
        cells[label].append(j)
    groups = src['base']['strata'](a,b,g)[2]
    epochs = g-b.start[right-1]
    phase = np.floor_divide(epochs[None,:]+np.arange(0,300,5)[:,None],300).astype(int)
    distance = np.min(np.abs(g[:,None]-g[p.at][None,:]),axis=1)
    available = distance>60
    output = {m:np.full((60,len(p.at)),np.nan) for m in MODES}
    pooled = {m:np.full(len(p.at),np.nan) for m in POOL}
    check = direct.effects(a,b,p,pred)[1][:,0]
    check0 = direct.effects(a,b,p,pred,True)[1][:,0]
    for col,i in enumerate(p.at):
        members = np.array(cells[left[i],right[i],side[i]])
        assert np.array_equal(members,[k for k,x in enumerate(groups) if x==groups[i]])
        y = outcome[members]
        assert abs(outcome[i]-y.mean()-check[col])<1e-6
        common = phase[:,members]==phase[:,i,None]
        diff = g[members]-g[i]
        lag = np.rint(np.abs(diff)/5).astype(int)
        assert np.max(abs(5*lag-np.abs(diff)))<1e-6
        triangular = np.maximum(0,60-lag)
        np.testing.assert_array_equal(common.sum(axis=0),triangular)
        apart = np.abs(diff)>60
        # Independent calculation by scalar shifted bin limits and explicit sums.
        for label,allowed in [('all',np.ones(len(members),bool)),('apart',apart)]:
            selection = common&allowed
            count = selection.sum(axis=1)
            sums = selection@y
            keep = count>0
            output[label][keep,col] = outcome[i]-sums[keep]/count[keep]
            pool = [int(j) for j in members if label=='all' or abs(g[j]-g[i])>60]
            for j in range(60):
                origin = b.start[right[i]-1]
                low = ((g[i]-origin+5*j)//300)*300-5*j
                use = [outcome[k] for k in pool if low<=g[k]-origin<low+300]
                assert count[j]==len(use)
                if use:
                    assert abs(output[label][j,col]-(outcome[i]-sum(use)/len(use)))<1e-6
        assert abs(output['all'][0,col]-check0[col])<1e-6
        supported = np.isfinite(output['apart'][:,col])
        output['same'][supported,col] = output['all'][supported,col]
        if (triangular*apart).sum():
            def contrast(mask):
                w = triangular*mask
                return outcome[i]-np.average(y,weights=w)
            pooled['self'][col] = contrast(1)
            pooled['apart'][col] = contrast(apart)
            if (triangular*available[members]).sum():
                pooled['clean'][col] = contrast(available[members])
                pooled['self-clean'][col] = contrast(1)
                pooled['apart-clean'][col] = contrast(apart)
    return right[p.at],output,pooled,check


def grouped(values):
    result = {}
    for name,(ids,v) in values.items():
        ok = np.isfinite(v)
        result[name] = {int(i):(int(np.sum(ok&(ids==i))),float(np.mean(v[ok&(ids==i)])))
                        for i in np.unique(ids[ok])}
    return result


def summarise(dataset):
    table = grouped(dataset)
    result = {}
    for name,values in table.items():
        count = sum(n for n,_ in values.values())
        if not values or any(not table[a] for a in direct.SELECT if a[:3]!=name[:3]):
            result[name] = count,len(values),None
            continue
        pred = direct.forecast(table,name,False)
        gain = sum(abs(v)-abs(v-pred) for n,v in values.values())/len(values)
        result[name] = count,len(values),gain
    return result


def show(mode,grid):
    print(mode,'origins with all three positive',
          sum(all(row[k][2] is not None and row[k][2]>0 for k in direct.SELECT) for row in grid),
          'of',len(grid))
    for name in grid[0]:
        counts,hunts,values = zip(*(d[name] for d in grid))
        scored = [v for v in values if v is not None]
        print(name,'cases',min(counts),max(counts),'hunts',min(hunts),max(hunts),
              'scored / positive',len(scored),sum(v>0 for v in scored),
              'min max m',*('%.7f'%v for v in ([min(scored),max(scored)] if scored else [])))


def main(path):
    src,pairs = direct.load(Path(path))
    rooms = {n:geometry(src,*run) for n,run in pairs.items()}
    original = summarise({n:(ids,check) for n,(ids,o,p,check) in rooms.items()})
    assert sum(v[0] for v in original.values())==440
    wanted = [(-2.7164191,-2.3273311),(-8.3822229,-5.2989872),(4.0614928,-1.2808413),
              (-3.2253142,-2.5533309),(-2.0110414,-3.2035912),(-5.6459747,-3.6069451),
              (-2.1545879,-.6943417),(2.4168019,2.0038497)]
    for mode in MODES:
        grid = [summarise({n:(ids,o[mode][i]) for n,(ids,o,p,c) in rooms.items()})
                for i in range(60)]
        if mode=='all':
            for n,(before,zero) in zip(original,wanted):
                assert abs(original[n][2]-before)<1e-6 and abs(grid[0][n][2]-zero)<1e-6
            print('all origins yield only the selected Dominica gain',
                  all(row['140b>a'][2]>0 and row['253b>a'][2]<=0 and row['253c>a'][2]<=0
                      for row in grid))
        show(mode,grid)
    for mode in POOL:
        show('pooled '+mode,[summarise({n:(ids,p[mode]) for n,(ids,o,p,c) in rooms.items()})])
    print('every control count, phase mean, kernel and original direction verified')


if __name__=='__main__':
    main(sys.argv[1])
