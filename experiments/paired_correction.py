"""SP-02. python -I paired_correction.py INPUT_ROOT next to the SP-01 scripts."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import paired_peak as sp

if not __debug__:
    raise RuntimeError("Run with assertions")
NAMES = ['B-z','B-change','B-pitch','B-pitch-change','A-z','A-change','type','clicks',
         'A-count','B-count','A-log-depth','B-log-depth','peak']
REFERENCE = [[.2358009,.2374683],[19.7661111,19.0518232],
             [1.5690544,1.6210285],[1.3331624,1.3482825]]


def mse(y,x):
    return ((y-x)**2).mean()


def difference(X,y,train):
    mean,sd = X[train].mean(0),X[train].std(0)
    used = sd>1e-10
    Z = np.zeros_like(X)
    Z[:,used] = (X[:,used]-mean[used])/sd[used]
    Z = np.column_stack((np.ones(len(X)),Z))
    penalty = np.eye(Z.shape[1])
    penalty[0,0] = 0
    theta = np.linalg.solve(Z[train].T@Z[train]+penalty,Z[train].T@y[train])
    def predict(data):
        S = np.zeros_like(data)
        S[:,used] = (data[:,used]-mean[used])/sd[used]
        return np.column_stack([np.ones(len(S)),S])*theta
    return predict


def audit(X,y,days):
    for j,d in enumerate(sp.DAYS):
        test = days==d
        tr = ~test
        full = difference(X,y,tr)
        base = difference(X[:,:-1],y,tr)
        Z = X[test]
        actual = y[test]
        b,r = base(Z[:,:-1]),full(Z)
        p0,p1 = b.sum(1),r.sum(1)
        weight = 2*actual-p0-p1
        direct = weight*r[:,-1]
        prior = weight*(r[:,:-1]-b).sum(1)
        np.testing.assert_allclose(direct+prior,(actual-p0)**2-(actual-p1)**2,atol=1e-7,rtol=0)
        print(d,'peak / refitted prior contributions %.8f %.8f' % (direct.mean(),prior.mean()))
        lo,hi = X[tr].min(0),X[tr].max(0)
        outside = (Z<lo-1e-10)|(Z>hi+1e-10)
        print(' outside any baseline / counts by feature',outside[:,:-1].any(1).sum(),outside.sum(0).tolist())
        sd = X[tr].std(0)
        z = np.divide(abs(Z-X[tr].mean(0)),sd,out=np.zeros_like(Z),where=sd>1e-10)
        largest = z.max(0).argmax()
        print(' largest absolute standardized value',NAMES[largest],round(z[:,largest].max(),6))
        for label,indices in [('original',slice(0,0)),('clip history',slice(0,-1)),('clip peak',slice(-1,None))]:
            x = Z.copy()
            x[:,indices] = np.clip(x[:,indices],lo[indices],hi[indices])
            a = mse(actual,base(x[:,:-1]).sum(1))
            u = mse(actual,full(x).sum(1))
            if label=='original':
                np.testing.assert_allclose([a,u],REFERENCE[j],atol=1e-6,rtol=0)
            print(' '+label+' errors / gain %.8f %.8f %.8f' % (a,u,a-u))


def correction(X,y,days,adjust,omit=None):
    keep = days!=omit if omit is not None else np.ones(len(y),bool)
    scores = []
    p = X[:,1]
    for day in sorted(set(days[keep])):
        test = keep & (days==day)
        train = keep & (days!=day)
        x = X[:,-1].copy()
        if adjust:
            H = np.column_stack([np.ones(len(y)),X[:,[10,7,6]]])
            x -= H@np.linalg.lstsq(H[train],x[train],rcond=None)[0]
        mu,sd = x[train].mean(),x[train].std()
        z = (x-mu)/sd if sd>1e-10 else np.zeros_like(x)
        target = (y-p)[train]
        b = z[train]@target/(1+z[train]@z[train])
        check = np.linalg.lstsq(np.r_[z[train],1.][:,None],np.r_[target,0.],rcond=None)[0][0]
        assert abs(b-check)<1e-9
        a = mse(y[test],p[test])
        c = mse(y[test],(p+z*b)[test])
        scores.append([a,c])
        if omit is None:
            print(day,'coefficient / plain / corrected / gain %.8f %.8f %.8f %.8f' % (b,a,c,a-c))
    scores = np.array(scores)
    a,c = scores.mean(0)
    count = (scores[:,0]>scores[:,1]).sum()
    print('omit',omit,'errors / relative saving %.8f %.8f %.8f' % (a,c,(a-c)/a),'wins',count)
    return (a-c)/a,count


def main(root):
    rows = sp.get_cases(root)
    days = np.array([r['date'] for r in rows])
    assert len(rows)==109 and [(days==d).sum() for d in sp.DAYS]==[10,18,48,33]
    y = np.array([r['y'] for r in rows])
    orig = np.array([r['x'] for r in rows])
    X = np.column_stack([orig,np.log1p(np.maximum(0,orig[:,[4,0]])/10),[r['peak'] for r in rows]])
    print('order',*NAMES)
    audit(X,y,days)
    for adjust in [True,False]:
        print('adjusted peak',adjust)
        rel,wins = correction(X,y,days,adjust)
        other = [correction(X,y,days,adjust,d)[0] for d in sp.DAYS]
        print('meets correction criteria',bool(rel>=.01 and wins>=3 and min(other)>0))
    print('reference, decomposition, and least squares checks passed')


if __name__=='__main__':
    main(Path(sys.argv[1]))
