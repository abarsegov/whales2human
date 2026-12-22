"""WJ-06. Coverage with simultaneous date and wearer deviations."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import math
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import joining_components as jc
import numpy as np
import joining_coverage as cc
from scipy.stats import t

METHODS = cc.METHODS


def study(context,world,i):
    m,models,targets,tq = context
    B = targets[world]
    M,W,C = models
    rng = np.random.default_rng([20261222,world,i])
    day = rng.standard_normal(M.G)
    wearer = rng.standard_normal(W.G)
    slope = B[0]+.3*(day[M.rowg]+wearer[W.rowg])/math.sqrt(2.)
    eta = M.X[:,1:]@B[1:]+M.X[:,0]*slope+M.logm
    z = eta-np.log(rng.exponential(size=len(eta)))
    pos = np.flatnonzero(z==np.maximum.reduceat(z,M.start)[M.ev])
    assert len(pos)==M.n
    obs = M.X[pos]
    sums = M.by_group(obs)
    b = M.fit(sums,beta=B)
    sm,ss = M.errors(sums,b)
    ends,pfallback = cc.profile(M,sums,b,obs,sm,i==0)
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
    null = M.fit(M.by_group(M.obs),fixed=0.)
    assert null[0]==0
    targets = {4:B,5:null}
    print('constrained coefficients',*(f'{v:.8f}' for v in null))
    context = (m,models,targets,tq)
    digest = hashlib.sha256(Path(__file__).read_bytes()+Path(cc.__file__).read_bytes()
                            +B.tobytes()+null.tobytes()+np.__version__.encode()).hexdigest()[:16]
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
    order = [4,5]
    jobs = [(w,i) for i in range(0,1000,10) for w in order]
    blocks = {w:[] for w in order}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for (w,_),data in zip(jobs,pool.map(batch,jobs)):
            blocks[w].append(data)
    for w,parts in blocks.items():
        samples = np.vstack(parts)
        cc.results(m,w,samples,targets[w][0])
        if w==5:
            for i,method in enumerate(METHODS):
                k = int(sum(samples[:,5+2*i]>0))
                lo,hi = m.wilson(k,len(samples))
                print('positive',method,k,'of',len(samples),'Wilson %.6f %.6f' % (lo,hi),
                      'includes .025',lo<=.025<=hi)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:4]),int(sys.argv[4]))
