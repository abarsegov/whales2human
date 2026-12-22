"""WJ-03. Coverage on the same conditional design used in T-1688."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import math
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import joining_components as jc
import numpy as np
from scipy.optimize import bisect
from scipy.stats import t

METHODS = ['profile','sandwich','date_t','wearer_t','connected_t',
           'date_normal','widest_log','widest_ratio']


def likelihood(M,x,total):
    # Only the total Hessian is needed for a profile step.
    eta = M.X@x+M.logm
    top = np.maximum.reduceat(eta,M.start)
    w = np.exp(eta-top[M.ev])
    sums = np.add.reduceat(w,M.start)
    w /= sums[M.ev]
    mean = np.add.reduceat(w[:,None]*M.X,M.start)
    h = M.X.T@(w[:,None]*M.X)-mean.T@mean+np.eye(M.p)
    g = total-mean.sum(axis=0)-x
    ll = total@x-(top+np.log(sums)).sum()-.5*(x@x)
    return ll,g,h


def profile(M,sums,b,obs,se,check):
    total = sums.sum(axis=0)
    top = likelihood(M,b,total)[0]
    def drop(x):
        v = M.fit(sums,beta=b,fixed=x)
        return top-M.loglik(v,obs)-1.92
    def slow(side):
        far = b[0]+side
        while drop(far)<0:
            far = b[0]+2*(far-b[0])
        return bisect(drop,*sorted([b[0],far]),xtol=1e-10)
    endpoints = []
    falls = 0
    for side in (-1,1):
        x = b.copy()
        x[0] += side*math.sqrt(3.84)*se
        try:
            for _ in range(15):
                ll,g,h = likelihood(M,x,total)
                err = np.r_[top-ll-1.92,-g[1:]]
                if np.max(np.abs(err))<1e-7 and (x[0]-b[0])*side>0:
                    break
                h[0,:] = -g
                x -= np.linalg.solve(h,err)
            else:
                raise RuntimeError('profile')
            end = x[0]
        except (RuntimeError,FloatingPointError,np.linalg.LinAlgError):
            end = slow(side)
            falls += 1
        if check:
            assert abs(end-slow(side))<1e-5
        endpoints.append(end)
    return endpoints,falls


def study(context,world,i):
    m,models,B,tq = context
    M,W,C = models
    r = (M,M,W,C)[world]
    rng = np.random.default_rng([20261222,world,i])
    slopes = B[0]+(0 if world==0 else .3)*rng.standard_normal(r.G)
    eta = M.X[:,1:]@B[1:]+M.X[:,0]*slopes[r.rowg]+M.logm
    z = eta-np.log(rng.exponential(size=len(eta)))
    pos = np.flatnonzero(z==np.maximum.reduceat(z,M.start)[M.ev])
    assert len(pos)==M.n
    obs = M.X[pos]
    sums = M.by_group(obs)
    b = M.fit(sums,beta=B)
    sm,ss = M.errors(sums,b)
    ends,pfallback = profile(M,sums,b,obs,sm,i==0)
    jse = []
    jf = 0
    for R in models:
        u = R.by_group(obs)
        try:
            left = R.left_out(u,b)
            assert np.all(np.isfinite(left))
        except (RuntimeError,FloatingPointError,np.linalg.LinAlgError):
            left = R.left_out_plain(u,b)
            jf += 1
        if i==0:
            assert np.abs(left-R.left_out_plain(u,b)).max()<1e-5
        jse.append(m.jack_se(left))
    width = np.array([ss*tq[0],*(np.array(jse)*tq),1.96*jse[0]])
    intervals = np.vstack([ends,b[0]+width[:,None]*np.array([-1.,1.])])
    logpick = int(np.argmax(np.diff(intervals[:4],axis=1)))
    hrpick = int(np.argmax(np.diff(np.exp(intervals[:4]),axis=1)))
    allpairs = np.vstack([intervals,intervals[logpick],intervals[hrpick]])
    assert np.all(np.isfinite(allpairs)) and np.all(allpairs[:,0]<allpairs[:,1])
    return np.r_[b[0],logpick,hrpick,pfallback,jf,allpairs.ravel()]


def results(m,world,x,target):
    assert x.shape==(1000,5+2*len(METHODS)) and np.all(np.isfinite(x))
    print('world',world,'n',len(x),'bias %.6f SD %.6f' %
          (x[:,0].mean()-target,x[:,0].std(ddof=1)),
          'fallbacks profile and grouped',int(x[:,3].sum()),int(x[:,4].sum()))
    print('choices profile sandwich date wearer',
          'log',np.bincount(x[:,1].astype(int),minlength=4).tolist(),
          'ratio',np.bincount(x[:,2].astype(int),minlength=4).tolist())
    a,b = x[:,5::2],x[:,6::2]
    hits = ((a<=target)&(b>=target)).astype(int)
    for j,method in enumerate(METHODS):
        k = hits[:,j].sum()
        lo,hi = m.wilson(k,len(x))
        status = 'below' if hi<.93 else 'above' if lo>.93 else 'unresolved'
        print(method,k,'Wilson %.5f %.5f' % (lo,hi),'floor',status,'includes .95',
              bool(lo<=.95<=hi),'width %.6f' % (b[:,j]-a[:,j]).mean(),
              'target below/above',int(sum(target<a[:,j])),int(sum(target>b[:,j])))
    diff = hits[:,6]-hits[:,3]
    print('paired primary minus wearer %.5f MCSE %.5f' %
          (diff.mean(),diff.std(ddof=1)/np.sqrt(len(x))))


def main(root,folder,cache,workers):
    if not __debug__:
        raise ValueError('assertions required')
    m = jc.source(root)
    _,D,tags,whales = m.build(folder)
    jc.analyse(m,D,whales,'original',True)
    dates = [x[0] for x in D]
    component = np.empty(len(D),int)
    for k,indices in enumerate(jc.connected(dates,whales)):
        component[list(indices)] = k
    models = [m.Cox(D,g) for g in (dates,whales,component)]
    assert [R.G for R in models]==[14,15,9]
    M = models[0]
    B = M.fit(M.by_group(M.obs))
    tq = np.array([t.ppf(.975,R.G-1) for R in models])
    context = (m,models,B,tq)
    digest = hashlib.sha256(Path(__file__).read_bytes()+B.tobytes()).hexdigest()[:16]
    dest = cache/digest
    dest.mkdir(exist_ok=True,parents=True)
    def batch(pair):
        world,start = pair
        path = dest/f'w{world}-{start:04d}.npy'
        if not path.exists():
            with np.errstate(over='raise',invalid='raise',divide='raise'):
                values = [study(context,world,i) for i in range(start,start+10)]
            temp = path.with_suffix('.tmp')
            with temp.open('wb') as out:
                np.save(out,np.stack(values),allow_pickle=False)
            temp.replace(path)
        return np.load(path,allow_pickle=False)
    # Interleave worlds so that first-study numerical checks all run early.
    order = [2,0,1,3]
    jobs = [(w,i) for i in range(0,1000,10) for w in order]
    blocks = [[] for _ in order]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for (w,_),data in zip(jobs,pool.map(batch,jobs)):
            blocks[w].append(data)
    for w,parts in enumerate(blocks):
        results(m,w,np.vstack(parts),B[0])


if __name__=='__main__':
    main(*map(Path,sys.argv[1:4]),int(sys.argv[4]))
