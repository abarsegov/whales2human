"""Can independent log-gap errors and a correlated affine term reproduce S?"""
from collections import defaultdict
from pathlib import Path
import random
import runpy
import sys

import numpy as np
from scipy.optimize import nnls

if not __debug__:
    raise RuntimeError('Enable assertions')
stage = sys.argv[1]
assert stage in ('check','panels','all')
sys.argv[1] = 'library'
gd = runpy.run_path(str(Path(__file__).with_name('gap_drift.py')))
D = np.array([[1.,-2,1,0],[0,1,-2,1]])
T = np.column_stack([np.ones(4),np.arange(4)])
J = np.stack([D[0]**2,D[1]**2,D[0]*D[1]])
eps = 1e-10


def facets(matrix):
    a,b,c = matrix[...,0,0],matrix[...,1,1],matrix[...,0,1]
    r = -c/2
    return np.stack([r,a-r,b-r,a+b-5*r],axis=-1)


def old_and_weak(s):
    old = (s[0,1]-s[0,2]-s[1,3]+s[2,3])/2
    weak = (gd['weights'](4,'weak')*s).sum()/2
    return np.array([old,weak])


def witness(s):
    assert np.linalg.eigvalsh(s).min()>-1e-9
    g = D@s@D.T
    a,b,c = g[0,0],g[1,1],g[0,1]
    ok = facets(g).min()>=-eps
    _,residual = nnls(J,[a,b,c])
    assert bool(ok)==bool(residual<=1e-9)
    if not ok:
        return None
    r = -c/2
    x = (max(0,(4*r-b)/3)+min(r,(a-r)/3))/2
    v = np.array([a-r-3*x,x,r-x,b-4*r+3*x])
    assert v.min()>-1e-9
    v = np.maximum(v,0)
    V = np.diag(v)
    np.testing.assert_allclose(D@V@D.T,g,atol=1e-8,rtol=0)
    # E has independent coordinates with variances v. Map E to the
    # projected part of the output, then add independent affine noise.
    B = s@D.T@np.linalg.pinv(g,hermitian=True)
    M = B@D
    H = s-B@g@B.T
    np.testing.assert_allclose(H,H.T,atol=1e-8,rtol=0)
    assert np.linalg.eigvalsh(H).min()>-1e-8
    np.testing.assert_allclose(D@H,0.,atol=1e-8,rtol=0)
    Vhalf = np.diag(np.sqrt(v))
    # The affine increment (M-I)E is in ker(D) even for singular G.
    extra = (M-np.eye(4))@Vhalf
    coeff = np.linalg.lstsq(T,extra,rcond=None)[0]
    np.testing.assert_allclose(extra,T@coeff,atol=1e-8,rtol=0)
    # Reconstruct using six independent unit-variance coordinates.
    R = np.linalg.pinv(T)
    L = R@H@R.T
    val,vec = np.linalg.eigh(L)
    assert val.min()>-1e-8
    root = np.column_stack([Vhalf+T@coeff,T@vec@np.diag(np.sqrt(np.maximum(val,0)))])
    rec = root@root.T
    np.testing.assert_allclose(s,rec,atol=1e-8,rtol=0)
    np.testing.assert_allclose(old_and_weak(s),old_and_weak(rec),atol=1e-8,rtol=0)
    return v,np.max(abs(s-rec))


def tests():
    for s in (np.eye(4),T@T.T,np.diag([0.,1,0,0]),np.zeros((4,4))):
        assert witness(s) is not None
    z = np.array([1.,0.,0.,1.])
    assert witness(np.outer(z,z)) is None
    m = np.eye(4)+np.outer(T[:,1],np.array([1.,0.,0.,0.]))
    assert witness(m@m.T) is not None
    assert abs(old_and_weak(m@m.T)[1]-.4)<1e-10


def group(table,k):
    dates = defaultdict(list)
    for key,(z,_) in table.items():
        dates[key[0]].append(np.cov(z,rowvar=False))
    units = defaultdict(list)
    for d,values in dates.items():
        u = '2015-03-31' if k=='S01' and d=='2015-04-01' else d
        units[u].append(np.mean(values,axis=0))
    return np.array([np.mean(units[u],axis=0) for u in sorted(units)])


def panel(k,label,summary):
    table = gd['restrict'](gd['cells'](gd['data'][k],label,gd['idn']),'four')
    units = group(table,k)
    n = len(units)
    s = units.mean(axis=0)
    ans = witness(s)
    g = D@units@D.T
    margins = facets(g.mean(axis=0))
    omit = facets((g.sum(axis=0)-g)/(n-1))
    feasible = sum(witness(np.cov(z,rowvar=False)) is not None for z,_ in table.values())
    rng = random.Random(29553511)
    idx = np.array([rng.randrange(n) for _ in range(10000*n)]).reshape(10000,n)
    boot = np.all(facets(g[idx].mean(axis=1))>=-eps,axis=1)
    fmt = gd['fmt']
    print(k,label,'units',n,'cells feasible/total',feasible,len(table),'bootstrap',int(boot.sum()),
          'omissions',int(np.all(omit>=-eps,axis=1).sum()),'feasible',ans is not None)
    print(' margins and deletion minima',fmt(margins),fmt(omit.min(axis=0)))
    if ans is not None:
        print(' V',fmt(ans[0]),'parent and weak',fmt(old_and_weak(s)),'error <1e-8')
    if summary:
        print(' upper triangle S',fmt(s[np.triu_indices(4)]))


tests()
if stage in ('check','all'):
    print('GD-06 feasible, infeasible, singular and drift checks passed')
    print('GD-07 variances and margins x1000, 10000 resamples')
    for archive in ('S02','S01'):
        panel(archive,'base',True)
if stage in ('panels','all'):
    for archive in ('S02','S01'):
        for label in ('floor','pooled','unpaired','id'):
            if archive=='S02' and label in ('unpaired','id'):
                continue
            panel(archive,label,False)
