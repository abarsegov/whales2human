"""Independent technical checks before the S62 study, with no model inference."""
import sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s62_source import render,parameters,crop,rng,VIEWS
from s62_pair_check import verify
from s62_predict import restrict,evaluate,infer
from s61_recount import decision
from s58_verify import grid
from s61_features import features


def toy():
    d=24
    wave,info,_=render(d)
    _,z,_,_,_,p=parameters(d)
    err=verify(d,wave,info,p.tolist())
    assert len({crop(wave,c,v).tobytes() for c,v in np.ndindex(9,4)})==36
    for a in z:
        u,v=evaluate(a)
        assert 0<=u<=v
    g=rng(d,12)
    for i in range(70):
        for a in (g.integers(-4,5,size=i),g.normal(size=i)):
            u,v=evaluate(a)
            assert 0<=u<=v
    for v in (0,3):
        ticks=grid(VIEWS[v])
        x=crop(wave,0,v)
        H=g.normal(0,.05,(459,1280))
        D=g.normal(0,.05,(459,32))
        proj=np.zeros(1280)
        proj[0]=1.
        for label,when in zip(info[0]['labels'],info[0]['samples']):
            j=np.argmin(abs(ticks-when*88200))
            H[j,0]=6
            H[j+1,1:]=label
            D[j+1,1:]=label
        _,times,G,bt,b,_=features(x,H,D,proj,ticks,(16000,9000)[v//2])
        assert len(times)==30
        for name,gram in zip(('H','D'),G):
            item=restrict(infer(0,name,np.asarray(times),gram))
            assert (item['call'],item['labels'])==decision(item['axis'])
        assert len(bt)==len(b)
    print('PASS S62 fabricated features, draw 24 geometry, ranks and pulse pairs, DFT error',err)


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        toy()
