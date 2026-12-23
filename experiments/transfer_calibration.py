"""CT-05. python -IB transfer_calibration.py CU_DATA MAY_DATA."""
from pathlib import Path
import sys
import numpy as np
from scipy.special import expit
from scipy.optimize import minimize_scalar

sys.path.insert(0,str(Path(__file__).resolve().parent))
from transfer_sound import cu, training, transfer, sound, DATES


def ll(offset,y):
    return -np.logaddexp(0,(1-2*y)*offset)


def intercept(offset,y):
    wanted = y.sum()
    if not 0<wanted<len(y):
        raise ValueError('unsupported calibration stratum')
    # Strict concavity gives a unique optimum.
    lo,hi = -max(offset)-50.,-min(offset)+50.
    for _ in range(90):
        t = (lo+hi)/2
        if expit(offset+t).sum()<wanted:
            lo = t
        else:
            hi = t
    t = (lo+hi)/2
    assert abs(expit(offset+t).sum()-wanted)<1e-8
    direct = minimize_scalar(lambda b:-ll(offset+b,y).sum(),method='brent',
                             options={'xtol':1e-11})
    assert direct.success and abs(direct.fun+ll(offset+t,y).sum())<1e-8
    return t


def assess(offset,z,dates,files,bit,original,name,arm):
    cross = np.zeros(len(z))
    best = np.zeros(len(z))
    for d in sorted(set(dates)):
        train = dates==d
        single = intercept(offset[train],z[train])
        pair = np.array([intercept(offset[train&(bit==j)],z[train&(bit==j)]) for j in (0,1)])
        simple = ll(offset+single,z)
        split = ll(offset+pair[bit],z)
        change = split-simple
        cross[~train] = change[~train]
        best[train] = change[train]
        assert change[train].sum()>=-1e-8
        print('fit',name,arm,d,'single, off, on, difference',single,*pair,pair[1]-pair[0])
        print('day',name,arm,d,'fitted gain, max over original history',
              f'{change[train].sum()/z[train].sum():.9f}',
              f'{(split[train]-original[train]).sum()/z[train].sum():.9f}')
    held = [cross[dates==d].sum()/z[dates==d].sum() for d in sorted(set(dates))]
    delete = [(cross[files!=f].sum()/z[files!=f].sum(),f) for f in sorted(set(files))]
    gain = cross.sum()/z.sum()
    print('gain',name,arm,'cross pooled, May 20, May 23, min delete, fitted pooled',
          f'{gain:.9f}',*[f'{u:.9f}' for u in held],*min(delete),f'{best.sum()/z.sum():.9f}')
    return gain,min(held),min(delete)[0]


def main(root,may):
    x,z,files,_ = transfer(may)
    z = z[:,0]
    dates = np.array([DATES[f[:6]] for f in files])
    _,audio,older = sound(may,x,z,files)
    assert (audio.sum(),audio@z,z.sum())==(2600,129,166)
    a,y,_ = training(root)
    original = x[:,:10]@cu.fit(a[:,:10],y[:,0])
    no_q = x[:,:10]@cu.fit(a[:,:11],y[:,0])[:10]
    for name,offset in [('Q-model',no_q),('history',original)]:
        results = {}
        for arm,bit in [('audio',audio),('older',older),('Q',(x[:,10]>0).astype(int))]:
            results[arm] = assess(offset,z,dates,files,bit,ll(original,z),name,arm)
        gain,day,drop = results['audio']
        print('decision',name,gain>=.038762508/2 and day>0 and drop>0 and gain>results['older'][0])
    print('check all optimum gradients and scalar likelihood comparisons passed')


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
