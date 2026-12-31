"""FL127. Leave a whole hunt out of the motion model, vary summary weights."""
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import direct


def design(b,t,origin):
    depth = b.depth(t)
    elapsed = np.log((t-b.hunt(t))/60)
    z = (depth-origin)/100
    return np.column_stack((np.ones(len(t)),depth-b.depth(t-60),depth-b.depth(t-20),
                            z,z*z,elapsed,elapsed*elapsed))


def fit(b,test):
    grid = np.concatenate([np.arange(i+60,j-60,5) for i,j in zip(b.start,b.end)])
    z = b.depth(grid)
    x,y = design(b,grid,500),b.depth(grid+60)-z
    usable = np.isfinite(x).all(axis=1)&np.isfinite(y)&(z>=200)
    grid,z,x,y = grid[usable],z[usable],x[usable,:],y[usable]
    ids,held = direct.hunts(b,grid),direct.hunts(b,test)
    assert min(ids)>0 and min(held)>0
    np.testing.assert_array_equal(ids,direct.hunts(b,grid+60))
    assert np.all(grid-60>=b.start[ids-1]-1e-8)
    np.testing.assert_array_equal(held,direct.hunts(b,test+60))
    assert np.all(test>=b.start[held-1]+60)
    w,_,rank,_ = np.linalg.lstsq(x,y,rcond=None)
    assert rank==7
    predict = design(b,test,500)
    err = np.max(np.abs(predict@w-b.past(test)@b.w))
    err = max(err,np.max(np.abs(x@w-b.past(grid)@b.w)))
    assert err<=1e-6
    pred = np.full(len(test),np.nan)
    for j in sorted(set(held)):
        eligible = ids!=j
        at = held==j
        a,c = b.start[j-1],b.end[j-1]
        assert np.all((grid[eligible]+60<a)|(grid[eligible]-60>c))
        w,_,rank,_ = np.linalg.lstsq(x[eligible],y[eligible],rcond=None)
        assert rank==7
        pred[at] = predict[at]@w
        origin = float(np.mean(z[eligible]))
        q,r = np.linalg.qr(design(b,grid[eligible],origin),mode='reduced')
        other = np.linalg.solve(r,q.T@y[eligible])
        err = max(err,np.max(np.abs(pred[at]-design(b,test[at],origin)@other)))
    assert np.isfinite(pred).all() and err<=1e-6
    return pred,err


def panels(src,pairs):
    versions = {k:{} for k in ('original','held','phase')}
    worst = 0.
    unique = set()
    for key,(a,b,p) in pairs.items():
        z,error = fit(b,p.g)
        worst = max(worst,error)
        h,v = direct.effects(a,b,p)
        direct.reference(src,a,b,p,h,v)
        versions['original'][key] = h,v
        for label,phase in (('held',False),('phase',True)):
            ids,values = direct.effects(a,b,p,z,phase)
            np.testing.assert_array_equal(ids,h)
            versions[label][key] = ids,values
        unique.update((key[:3],key[-1],int(j)) for j in h)
    assert sum(len(h) for h,_ in versions['held'].values())==440
    assert sum(len(set(h)) for h,_ in versions['held'].values())==52
    print('all 440 cases and 52 direction-hunt cells, distinct recipient hunts',len(unique),
          'maximum movement fit discrepancy m','%.3g'%worst)
    return versions


def train_omissions(grouped,key,case_weight):
    donors = [k for k in direct.SELECT if k[:3]!=key[:3]]
    for who,j in sorted({(k[-1],i) for k in donors for i in grouped[k]}):
        reduced = [{i:x for i,x in grouped[k].items() if (k[-1],i)!=(who,j)}
                   for k in donors]
        assert all(reduced)
        yield mean(direct.direction(h,case_weight) for h in reduced)


def score(grouped,key,case_weight):
    target = grouped[key]
    pred = direct.forecast(grouped,key,case_weight)
    def gains(v):
        return {j:abs(y)-abs(y-v) for j,(n,y) in target.items()}
    used = gains(pred)
    equal = mean(used.values())
    freq = sum(target[j][0]*x for j,x in used.items())/sum(n for n,y in target.values())
    test = [mean(x for i,x in used.items() if i!=j) for j in target]
    calibration = [mean(gains(v).values()) for v in train_omissions(grouped,key,case_weight)]
    apply = [abs(y-pred) for n,y in target.values()]
    baseline = mean(abs(y) for _,y in target.values())
    assert abs(baseline-mean(apply)-equal)<1e-8
    return pred,baseline,mean(apply),equal,freq,min(test),max(test),min(calibration),max(calibration)


def main(args):
    src,pairs = direct.load(Path(args[0]))
    versions = panels(src,pairs)
    for j,label in enumerate(('distance','signed')):
        print(label,'ordered pair, prediction baseline adjusted gain weighted, test limits, calibration limits (m)')
        for mode,version,case_weight in [('A','original',True),('B','held',True),
                                         ('C','original',False),('D','held',False),
                                         ('P','phase',False)]:
            grouped = direct.grouped(versions[version],j)
            stable = {}
            for key in grouped:
                values = score(grouped,key,case_weight)
                print(mode,key,*('%+.7f'%v for v in values))
                if key in direct.SELECT:
                    stable[key] = min(values[i] for i in (3,5,7))>0
            print(mode,'selected pass all',all(stable.values()),'passes',[k for k,v in stable.items() if v])
    print('all held movement fits, grids and transfer checks passed')


if __name__=='__main__':
    main(sys.argv[1:])
