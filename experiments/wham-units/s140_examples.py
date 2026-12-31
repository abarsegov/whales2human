"""Controlled cells without loading study data or test outcomes."""
from pathlib import Path
import sys
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s140_common import CODE,P
from s140_extract import clock,weights,native
from s140_raw import clock as reference,vectors
from s140_score import components,direction,decide,gapflags,measure
from s140_verify import flags,contrasts,vote
from s140_fit import features
from s139_fit import regression


def main():
    for n in CODE:
        if n.endswith('.py'):
            compile((P/n).read_bytes(),n,'exec')
    for vals,expected in [([[0,0,0],[1,1,1]],(1,0,0,1)),
                          ([[0,1,0],[0,1,0]],(0,1,0,1)),
                          ([[0,1,0],[-1,0,0]],(-1,1,0,0)),
                          ([[1,0,0],[0,1,0]],(0,0,2,0)),
                          ([[3,3,3],[3,3,3]],(0,0,0,0))]:
        z=np.array(vals,float)
        got=components(z[...,None])
        assert tuple(float(x[0]) for x in got[:4])==expected
        v=np.broadcast_to(z,(12,2,30,2,3))
        row,draws=measure(v[...,None],{})
        assert [row[k] for k in ('grid','peak','interaction','observed')]==list(map(abs,expected))
        assert contrasts(v[0])[:4]==list(map(abs,expected))
        assert len(draws)==12
    for x,y,label in [(0,0,'zero'),(1.e-7,0,'zero'),(2,1,'grid'),(1,2,'peak'),(1.999,1,'mixed')]:
        assert direction(x,y)==vote(x,y)==label
    assert decide(2,1,['grid']*10+['peak']*2)=='grid'
    assert decide(2,1,['grid']*9+['peak']*3)=='unresolved'
    for vals,expected in [([[0,0,0],[.5,.5,.5]],'persistent'),
                          ([[0,1,0],[0,1,0]],'lost'),
                          ([[0,1,0],[1,0,0]],'new_both')]:
        z=np.array(vals)
        f=gapflags(z)
        assert f[expected] and tuple(f.values())==flags(z)
    x=np.sin(np.arange(160000)*.37)
    x[108800:]=0
    y=np.zeros_like(x)
    y[5280:109280]=x[4800:108800]
    t=np.arange(36000,126000,3000,dtype=np.int64)*88200
    assert np.array_equal(native(x,0,t),native(y,1,t))
    frame=np.cos(np.arange(459*5)*.31).reshape(459,5)
    for i in range(2):
        ticks=clock(i)
        assert np.array_equal(ticks,reference(i*3))
        a,b,use=weights(i,t)
        assert np.array_equal(use,abs(ticks[None,:]-t[:,None])<=63504000)
        actual=np.hstack((a@frame,b@frame))
        assert np.max(abs(actual-np.hstack(vectors(frame,ticks,t))))<1.e-10
        repeated=np.repeat(actual[:1],4,axis=0)
        training=features(np.vstack((actual,repeated)),[(np.zeros(5),1.)]*2)
        out=regression(training,np.arange(30,dtype=float))
        assert np.ptp(out)<1.e-7
    print('PASS S140 pure grid and peak, cancellation, interaction, copied inputs, support, gaps and dominance')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
