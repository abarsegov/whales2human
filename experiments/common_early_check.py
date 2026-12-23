from pathlib import Path
import sys
import numpy as np
from scipy.optimize import minimize, root
from scipy.special import expit
sys.path.insert(0, str(Path(__file__).resolve().parent))
import common_grid

detail = []
x, late, dates, full = common_grid.grid(Path(sys.argv[1]), detail)
x, dates = x[full], dates[full]
early = np.asarray(detail)[full, 1].astype(float)
assert len(x) == 17059 and early.sum() == 857 and late[full].sum() == 867
assert not np.any(early.astype(bool) & late[full].astype(bool))

def solve(X, y):
    def fun(b):
        z = X @ b
        return (np.logaddexp(0, z) - y*z).sum() + b[1:] @ b[1:] / 2
    def jac(b):
        p = expit(X @ b)
        g = X.T @ (p-y)
        g[1:] += b[1:]
        return g
    result = minimize(fun, np.zeros(X.shape[1]), jac=jac, method='BFGS', options={'gtol': 1e-7, 'maxiter': 2000})
    def hess(b):
        p = expit(X @ b)
        penalty = np.eye(X.shape[1]); penalty[0,0] = 0
        return X.T @ (X * (p*(1-p))[:,None]) + penalty
    result = minimize(fun, result.x, jac=jac, hess=hess, method='trust-exact', options={'gtol': 1e-7, 'maxiter': 500})
    result = root(jac, result.x, jac=hess, method='hybr', options={'xtol': 1e-10})
    grad = np.max(np.abs(jac(result.x)))
    assert grad < 1e-5, (result.message, grad)
    return result.x, grad

for omit in (None, '2015-03-02'):
    keep = dates != omit
    xx, yy, dd = x[keep], early[keep], dates[keep]
    q = xx[:,10] > 0
    print('omit', omit, 'bins', len(yy), 'early', int(yy.sum()), 'Q bins', int(q.sum()), 'Q early', int((q & (yy==1)).sum()))
    print('Q early by date', {d:int(np.sum((dd==d)&q&(yy==1))) for d in sorted(set(dd)) if np.any((dd==d)&q&(yy==1))})
    scores = np.zeros((2,len(yy)))
    maxgrad = 0
    for d in sorted(set(dd)):
        test = dd == d
        for i, cols in enumerate((list(range(10)), list(range(11)))):
            X = xx[:, [13,14,15] + cols]
            beta, grad = solve(X[~test], yy[~test])
            maxgrad = max(maxgrad, grad)
            z = X[test] @ beta
            scores[i,test] = yy[test]*z - np.logaddexp(0,z)
    print('gain per early', format((scores[1]-scores[0]).sum()/yy.sum(), '.6f'), 'maximum gradient', maxgrad, flush=True)
