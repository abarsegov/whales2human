"""BP-02. Reuse BP-01 on transformed panels to express all limits at one dose."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import pause_limit as bp


def center(r):
    v = r[:,2:].copy()
    for key in np.unique(r[:,1]):
        ix = r[:,1]==key
        v[ix] -= v[ix].mean(axis=0)
    return v


def leverage(r):
    v = center(r)
    x = v[:,0]
    z = v[:,1:3]
    y = v[:,3]
    holder = np.column_stack([z,x])
    cue = x-z@np.linalg.lstsq(z,x,rcond=None)[0]
    error = y-holder@np.linalg.lstsq(holder,y,rcond=None)[0]
    print('date share, % rows / residualized cue sum of squares / error sum of squares')
    for d in range(4):
        mask = r[:,0]==d
        print('%d %.3f %.3f %.3f'%(d,100*mask.mean(),
              100*(cue[mask]@cue[mask])/(cue@cue),100*(error[mask]@error[mask])/(error@error)))


def fixed(r,unit,equal_dates):
    dates,idx,counts = np.unique(r[:,0],return_inverse=True,return_counts=True)
    assert min(np.unique(r[:,1],return_counts=True)[1])>=2
    w = 1/counts[idx] if equal_dates else np.ones(len(r))
    v = center(r)
    weighted = v*np.sqrt(w[:,None])
    # BP-01 expresses shifts per SD. If the transformed cue has SD s,
    # scale transformed y by unit/s. Adding a*(x'/s) now gives exactly
    # (unit/s)*sqrt(w)*(y + a*x/unit) on each centred observation.
    panel = np.column_stack([r[:,:2],weighted])
    factor = unit/weighted[:,0].std()
    panel[:,5] *= factor
    x,parts,beta = bp.summarize(panel)
    # Check against direct weighted regression in original units with
    # unscaled outcomes and separate intercepts, without pre-centring.
    dummies = (r[:,1,None]==np.unique(r[:,1])).astype(float)
    design = np.column_stack([dummies,r[:,3:5],r[:,2]/unit])
    y = r[:,5]
    coefs = np.linalg.lstsq(design*np.sqrt(w[:,None]),y*np.sqrt(w),rcond=None)[0]
    assert abs(coefs[-1]-beta)<1e-9
    print('hunts',len(r),'SD %.5f fixed-unit pause %+.4f%%'%(v[:,0].std(),100*np.expm1(beta)))
    vals = [bp.evaluate(panel,x,parts,k) for k in ('listener','date')]
    print('both reject log .075 / 10pct',*(bool(x) for x in np.all(np.array(vals)[:,1:]<=.05,axis=0)))


def main(root,folder):
    if not __debug__:
        raise RuntimeError('requires assertions')
    d = bp.source(root)
    r = bp.primary(d,folder)
    unit = center(r)[:,0].std()
    leverage(r)
    for skip in range(4):
        print('common dose, omit',skip)
        fixed(r[r[:,0]!=skip],unit,False)
    for skip in (False,True):
        use = r[r[:,0]!=2] if skip else r
        print('equal dates omit Norway',skip)
        fixed(use,unit,True)
        print('drop capped, row weights omit Norway',skip)
        subset = use[use[:,5]<np.log(60)]
        assert len(subset)==len(use)-2
        fixed(subset,unit,False)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
