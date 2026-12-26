"""Compare a separate cutoff reconstruction and solver to JP for all anchors."""
from pathlib import Path
import runpy
import sys

import numpy as np


def main():
    p, data = map(Path,sys.argv[1:])
    path = Path(__file__).resolve().parent
    train = runpy.run_path(str(path/'join_or_pace.py'))
    check = runpy.run_path(str(path/'jp_verify.py'))
    s = train['setup'](train['load'](p),data)
    x,j,b,y = train['assemble'](s)
    independent = check['reconstruct'](s)
    assert len(independent)==len(y)
    assert all((k.line,y[i],j[i])==r[:3] for i,(k,r) in enumerate(zip(s.all,independent)))
    z = np.array([r[3] for r in independent])
    error = np.max(abs(x-z))
    assert error<1e-12
    print('verified joins, outcomes and histories', len(y), x.shape[1], 'max feature error %.3g' % error)
    _, loss = train['evaluate'](train['folds'](x,j,b),y)
    estimates = np.zeros_like(loss)
    for g in sorted(set(b)):
        mask = b==g
        for m,a in enumerate((z,np.c_[z,j])):
            pred,_ = check['fit_predict'](a[~mask],a[mask],y[~mask])
            estimates[mask,m] = (pred-y[mask])**2
    print('max loss difference %.3g' % np.max(abs(estimates-loss)))
    np.testing.assert_allclose(loss,estimates,atol=1e-6,rtol=0)


if __name__ == '__main__':
    main()
