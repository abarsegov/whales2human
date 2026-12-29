"""Only fixture draw 24 and artificial examples. Does not load weights."""
from pathlib import Path
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s86_source import panel,grid,origin,DEN
from s86_score import triples,outcome,report,absolute,lower,record,summarize,N
from s86_blind import ARMS,geometry,capture
from s86_verify import reconstruct,comparisons,verify_ears,distances


def examples():
    start=time.process_time()
    waves,settings,_=panel(24)
    assert settings==[reconstruct(24,r) for r in (0,1)]
    index=np.arange(16).reshape(4,2,2)
    bank={}
    for c,j,r in np.ndindex(4,2,2):
        m=settings[r]
        ids=np.array(m['ids'])
        u=np.array(m['u'])
        tr=triples(u)
        levels=np.sign(u[ids])
        y=np.tanh(256*np.pi*u[ids])
        times=np.array(m['samples'])*DEN
        for v,target in [(levels,0),(y,N),(2*levels-y,0)]:
            d=geometry(v[:,None])
            assert outcome(times,d,m,tr).sum()==target
            assert len(comparisons(d,times,m))==target
            assert outcome(times[1:],d,m,tr) is None
            assert outcome(times+561*DEN,d,m,tr) is None
            assert outcome(times+560*DEN,d,m,tr) is not None
        x=y if c==0 else levels
        z=times[:0] if c==3 else times
        bank[index[c,j,r]]=dict(wh=z,ac=z,**{'d'+a:geometry(x[:,None]) for a in ARMS})
    rows=[record(d,a,index,settings,bank) for d in range(24) for a in ARMS]
    assert all(v['success'] and v['ProbeSame']==N and v['minimum']==N for v in rows)
    assert not summarize(rows)['calibration']
    for v in rows:
        if v['arm'] in 'BT':
            v['success']=0
    assert summarize(rows)['shared']
    bank[0]['wh']=np.array([])
    assert not record(0,'H',index,settings,bank)['success']
    assert absolute([1092]*4,420) and not absolute([1091]*4,420) and not absolute([1092]*4,419)
    assert report([None]*4)==([-1]*4,False,-1) and lower(20)>.5 and lower(0)==0
    assert geometry(np.ones((30,2))).size==0
    assert not geometry(np.empty((0,3))).size
    assert np.array_equal(geometry(np.eye(4)).diagonal(),np.zeros(4))
    g=np.random.default_rng(961)
    h=g.normal(size=(459,1280))
    latent=g.normal(size=(459,32))
    axis=g.normal(size=1280)
    for c,k in [(0,0),(1,192),(2,0),(3,192)]:
        x=waves[c,k//192,1]
        sample,e=capture(x,h,latent,axis,grid(k),origin(k))
        verify_ears(sample,'',x,k)
        for a in ARMS:
            distances(sample,'',a)
    print('PASS fixtures, ordering, threshold and control logic CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        examples()
