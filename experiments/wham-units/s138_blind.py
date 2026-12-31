"""Detect the changed ordinal and judge its response without the simulator truth."""
from pathlib import Path
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s138_common import ROOT,output,encode,read,digest,pins,US
from s136_fit import array

METHODS='HMDUT'
PAIRS=((2,3),(1,4),(0,5),(1,2),(3,4),(0,1),(4,5))
SCALE=10000000


def distances(x,timing=False):
    assert x.ndim==3 and x.shape[:2]==(6,30) and np.isfinite(x).all()
    z=np.stack([np.linalg.norm(x[a]-x[b],axis=-1) for a,b in PAIRS],axis=-1)
    if timing:
        z/=US
    assert np.isfinite(z).all() and np.max(z)<1.e7
    return np.rint(z*SCALE).astype('<i8')


def decide(v):
    assert v.shape==(30,7) and np.all(v>=0)
    top=np.flatnonzero(v[:,2]==v[:,2].max())
    # ordinal, above local floor, class (0 abstain, 1 graded, 2 switch)
    if len(top)!=1:
        return -1,0,0
    t=int(top[0])
    other=np.delete(v,t,0)
    if any(v[t,k]<=2*np.median(other[:,k]) for k in (0,2)):
        return t,0,0
    a,b,c,u,w,l,r=map(int,v[t])
    if 3*a>2*b and a>u+w and 4*b>3*(l+r):
        return t,1,2
    if 2*a<b and a<u+w:
        return t,1,1
    return t,1,0


def run():
    base=read('s138-lock.json')
    assert base['code']==pins() and base['events']==digest('s138-events.npz')
    assert base['groups']==digest('s138-groups.npy')
    ids=np.load(ROOT/'s138-groups.npy',allow_pickle=False)
    assert ids.shape==(16,3,6,2) and len(np.unique(ids))==ids.size
    data=np.empty((5,16,3,2,30,7),dtype='<i8')
    calls=np.empty((5,16,3,2,3),dtype='<i4')
    with np.load(ROOT/'s138-events.npz',allow_pickle=False) as z:
        for a,i,g,j in np.ndindex(5,16,3,2):
            k=METHODS[a]
            feature='wh' if k=='T' else k
            x=np.stack([z[f'{n}_{feature}'].reshape(30,-1) for n in ids[i,g,:,j]])
            v=distances(x,k=='T')
            data[a,i,g,j]=v
            calls[a,i,g,j]=decide(v)
    return data,calls


def main(check):
    tic=time.process_time()
    v,c=run()
    output('s138-distances.npy',array(v),check)
    output('s138-decisions.npy',array(c),check)
    lock=dict(lock=digest('s138-lock.json'),methods=METHODS,pairs=PAIRS,scale=SCALE,
              distances=digest('s138-distances.npy'),decisions=digest('s138-decisions.npy'))
    output('s138-blind.json',encode(lock),check)
    print('PASS S138 blind',digest('s138-blind.json'),'CPU',round(time.process_time()-tic,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
