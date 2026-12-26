"""Fit fixed directions from paired synthetic contrasts before S22 generation."""
import io
import sys
import time
import json
from pathlib import Path
from hashlib import sha256
import numpy as np
from scipy.linalg import eigh
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from s21_contrast import verify_archives, checked, MANIFESTS

CACHE = ROOT / 's22_cache'
AXES = ROOT / 's22-axes.npz'
FIT = ROOT / 's22-fit.json'


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def code(p):
    return sha256(p.read_text(encoding='utf8').encode()).hexdigest()


def solve(u,v):
    n,d = u.shape
    assert n == 2880 and v.shape == u.shape
    r = (u.T@u + v.T@v) / (2*n)
    cross = u.T@v
    lag = (cross+cross.T)/(2*n)
    ridge = .1*np.trace(r)/d
    r += np.eye(d)*ridge
    vals,vec = eigh(lag,r,subset_by_index=(d-2,d-1))
    axis = vec[:,-1].copy()
    axis /= np.linalg.norm(axis)
    if axis[np.argmax(abs(axis))] < 0:
        axis *= -1
    a,b = lag@axis, vals[-1]*(r@axis)
    norm = np.linalg.norm
    resid = norm(a-b)/(norm(a)+norm(b))
    assert np.isfinite(axis).all() and ridge>0 and vals[-1]-vals[-2]>1e-10 and resid<=1e-8
    return axis,dict(top=vals[-1],second=vals[-2],ridge=ridge,residual=resid)


def main():
    start = time.process_time()
    assert not any(p.exists() for p in (AXES,FIT,CACHE))
    data = {a:[[],[]] for a in ('H','D')}
    for name,index in verify_archives().items():
        for i in range(24):
            for view,suffix in enumerate(('','_B')):
                pair = {}
                for label in ('binary','phase'):
                    c = label+suffix
                    raw = checked(ROOT/(name+'_cache')/f'{i:02d}-{c}.npz',index[i,c]['sha'])
                    with np.load(io.BytesIO(raw), allow_pickle=False) as f:
                        for k,d in (('H',1280),('D',32)):
                            x = f[k].astype(np.float64)
                            assert x.shape==(40,d) and np.isfinite(x).all()
                            pair[label,k] = x-x.mean(0)
                for a in data:
                    data[a][view].append(pair['binary',a]-pair['phase',a])
    axes,stats = {},{}
    for a,(left,right) in data.items():
        u,v = np.vstack(left),np.stack(right)
        shuffled = np.roll(v.reshape(3,24,40,-1),-1,axis=1).reshape(u.shape)
        axes[a],stats[a] = solve(u,v.reshape(u.shape))
        axes[a+'R'],stats[a+'R'] = solve(u,shuffled)
    with AXES.open('xb') as f:
        np.savez(f,**axes)
    stamp = dict(code=code(Path(__file__)),axes=sha(AXES),stats=stats,
                 manifests=MANIFESTS,cpu=time.process_time()-start)
    assert stamp['cpu'] < 120
    with FIT.open('x') as f:
        json.dump(stamp,f,indent=2,allow_nan=False)
    print('Four directions sealed',stamp['axes'],'CPU',round(stamp['cpu'],3))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=2),np.errstate(invalid='raise',over='raise',divide='raise'):
        main()
