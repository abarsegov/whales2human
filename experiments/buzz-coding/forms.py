"""Sequential errors under recoding via an exact block elimination at each prefix."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import parent
import inverse

POINTS = [(0.,0.), (1.,0.), (0.,1.), (.5,0.), (.2,.3), (1/3,1/3)]


def forms(x, y, m, k):
    """For a=(1,u,v) the error after adding z=m-u-v*q is (a'Na)/(a'Da)."""
    z = np.c_[m, -x[:,0], -x[:,k]]
    gram = np.eye(3)*10.
    rhs = np.zeros(3)
    cross = np.zeros((3,3))
    zz = np.diag([10.,0.,0.])
    zy = np.zeros(3)
    r, n, d = [], [], []
    for xi, zi, yi in zip(x,z,y):
        coef = np.linalg.solve(gram,rhs)
        adjust = np.linalg.solve(gram,cross)
        err = yi-xi@coef
        # Schur complement of baseline. Penalty 10 on added coefficient.
        denom = zz-cross.T@adjust
        numer = err*denom-np.outer(zi-xi@adjust,zy-cross.T@coef)
        n.append((numer+numer.T)/2)
        d.append((denom+denom.T)/2)
        r.append(err)
        gram += np.outer(xi,xi)
        rhs += xi*yi
        cross += np.outer(xi,zi)
        zz += np.outer(zi,zi)
        zy += zi*yi
    return np.array(r), np.array(n), np.array(d)


def at(n,d,u,v):
    a = np.array([1.,u,v])
    denom = a@(d@a).T
    assert np.min(denom) >= 10.-1e-9
    return (a@(n@a).T)/denom


def u_loss(z, y):
    err = y-z@np.linalg.lstsq(z,y,rcond=None)[0]
    return float(err@err)


def difference(a,b):
    return float(np.max(np.abs(a-b)))


def verify(x,y,m,k,arr):
    r,n,d = arr
    raw = at(n,d,0,0)
    worst = np.zeros(4)
    ref = u_loss(np.c_[x,m],y)
    for u,v in POINTS:
        err = at(n,d,u,v)
        direct = y-inverse.forecasts(x,y,m,u,v,k)
        restored = y-inverse.forecasts(x,y,m,u,v,k,True)
        base = y-inverse.forecasts(x,y,None,u,v,k)
        same = u_loss(np.c_[x,m-u-v*x[:,k]],y)
        worst = np.maximum(worst,[difference(err,direct),difference(restored,raw),
                                  difference(r,base),abs(ref-same)])
    assert max(worst) < 1e-9, worst
    return worst


def example():
    inverse.self_test()
    rng = np.random.default_rng(4926)
    x = np.c_[np.ones(180), rng.uniform(.1,.9,(180,2))]
    m = (rng.random(len(x)) < x[:,1]).astype(float)
    y = .9*(m-x[:,1]) + rng.normal(0,.1,len(m))
    r,n,d = forms(x,y,m,1)
    verify(x,y,m,1,(r,n,d))
    assert (at(n,d,0,1)**2).sum() < .5*(r@r)
    changed = y.copy()
    changed[90:] += 9.
    _,nn,dd = forms(x,changed,m,1)
    for u,v in POINTS:
        f1, f2 = y-at(n,d,u,v), changed-at(nn,dd,u,v)
        assert difference(f1[:91],f2[:91]) < 1e-10
    print("Synthetic effect recovered and future perturbation passed")


def sample(check=False):
    raw, expected = parent.replay()
    blocks = []
    worst = np.zeros(4)
    for date in expected:
        by_mark = []
        for k in (1,2):
            sets = []
            for (g,tag), (x,y,recent,old) in raw.items():
                if g != date:
                    continue
                m = recent if k == 1 else old
                arr = forms(x,y,m,k)
                if check:
                    worst = np.maximum(worst,verify(x,y,m,k,arr))
                sets.append(arr)
            r,n,d = [np.concatenate(a) for a in zip(*sets)]
            np.testing.assert_allclose([(r*r).mean(), (at(n,d,0,0)**2).mean()],
                                       expected[date][[0,k],2], atol=1e-11,rtol=0)
            by_mark.append((n,d))
        blocks.append((date,r,by_mark))
    if check:
        print("Fixed points and 13 directions, max errors below 1e-9:",
              "block vs inverse, transported vs raw, baseline, fitted SSE")
    return blocks


def summary(blocks,u,v):
    mse = np.array([[np.mean(r**2),*(np.mean(at(n,d,u,v)**2) for n,d in pair)]
                    for _,r,pair in blocks])
    means = np.vstack((mse.mean(0),(mse.sum(0)-mse)/(len(mse)-1)))
    savings = 100*(1-means[:,1:]/means[:,:1])
    return np.column_stack([savings,savings[:,0]-savings[:,1]])


if __name__ == "__main__":
    example()
    blocks = sample(True)
    print("u v omitted recent_pct older_pct difference_pp")
    for u,v in POINTS[:4]:
        for key,row in zip(["none"]+[z[0] for z in blocks],summary(blocks,u,v)):
            print(u,v,key,*(f"{a:+.7f}" for a in row))
