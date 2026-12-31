"""Known-answer checks on artificial scores and tiny matrices only."""
import sys
from pathlib import Path
import numpy as np
from fractions import Fraction as Q
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s136_fit import unit,projector,scramble,shuffle_columns
from s136_score import statistics,restore,rates,RANK,TOP


def test():
    rng=np.random.default_rng(136)
    x=rng.normal(size=(21,9))
    assert np.max(abs(projector(x)-x@np.linalg.inv(np.eye(9)+x.T@x)))<1.e-12
    assert np.array_equal(unit(np.zeros((1,5))),np.zeros((1,5)))
    assert np.all(np.sort(shuffle_columns().reshape(48,30),axis=1).ravel()==np.arange(1440))
    same=np.eye(30,dtype=np.int32)[None,None,None,None,:,:]
    draws=np.eye(12,dtype=np.int32)[None,None,:,:,None,None]
    aa=np.ones((2,2,12,12,30,30),dtype=np.int32)
    for array,roc,hit,diff,across in [
        (aa,Q(1,2),Q(1,30),0,Q(1,12)),(aa*same,1,1,0,Q(1,12)),
        (aa*draws,Q(1,2),Q(1,30),0,1),(aa*same*draws,1,1,Q(1,2),1),
        (-aa*same*draws,0,0,Q(-1,2),0)]:
        w,t,v,f=statistics(array)
        m,b,d=rates(w,RANK)
        assert m==roc and d==diff and rates(t,TOP)[0]==hit
        assert all(a['draw_top']==across for a in v)
        if diff>0:
            assert np.roll(w,1,axis=1).trace()<w.trace()
    ordered=rng.integers(-23,10,(2,2,12,12,30,30),dtype=np.int32)
    score=np.empty((2,2,360,360),dtype=np.int32)
    for i,j in np.ndindex(2,2):
        mat=ordered[i,j].transpose(0,2,1,3).reshape(360,360)
        score[i,j]=mat[scramble(0,1,i,j)][:,scramble(1,1,i,1-j)]
    assert np.array_equal(restore(score,1),ordered)
    assert not np.array_equal(restore(score,0),ordered)
    w,t,v,f=statistics(ordered)
    w2,t2,v2,f2=statistics(ordered.transpose(0,1,3,2,5,4))
    assert np.array_equal(w.T,w2) and np.array_equal(t.T,t2)
    assert np.array_equal(f,f2) and v[0]['paired']==v2[2]['paired']


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        test()
    print('PASS S136 synthetic ties, position, record, correspondence, scrambling and ridge controls')
