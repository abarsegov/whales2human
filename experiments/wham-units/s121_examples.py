"""Data-free tests of S121 calibration, polarity and agreement."""
from pathlib import Path
import sys
from itertools import product
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s121_lock import adjust,ranks,calibrate
from s121_score import assess,combine,weight,count,timing


def test():
    tr=np.array([[0,0,1],[1,3,4]])
    test=np.array([[-1,0,1,2,3,4,5]])
    vals,out=ranks(tr,test)
    assert out==2 and vals.tolist()==[[-6,-4,0,2,3,5,6]]
    assert np.array_equal(ranks(-tr,-test)[0],-vals)
    x=np.array([[1.,2.,3.],[5.,7.,9.]])
    a,b,c,d=adjust(x,2.)
    assert np.array_equal(a,x)
    assert np.allclose(c.mean(1),x.mean(1)) and np.allclose(c.std(1),2.)
    assert np.allclose(b.mean(1),0.) and np.allclose(d.std(1),1.)
    assert np.allclose(d[0],d[1])
    assert np.array_equal(calibrate(x,x)[0][0],ranks(x,x)[0])
    y=np.broadcast_to(np.linspace(-.95,.95,30),(24,2,4,2,30)).copy()
    m=2*abs(y)-1
    for t in (y,m):
        for sign in [1,-1]:
            v,_=assess(sign*t,t)
            assert v['polarity']==sign and v['passed']==1 and v['skill0']==v['skill30']==1.
    assert not assess(y,m)[0]['passed'] and not assess(m,y)[0]['passed']
    z=y.copy()
    z[:12]*=-1
    a,_=assess(z,y)
    assert not a['passed'] and a['plus']==a['minus']==12
    z=y.copy()
    z[:,:,:,1]*=-1
    a,_=assess(z,y)
    assert not a['passed'] and a['plus']==a['minus']==0
    q=np.ones((24,2,2))
    q[0,1,1]=-1
    q[1,1,0]=0
    q[2,0,0]=.5
    assert combine(q).tolist()==[0.,0.,.5]+[1.]*21
    assert np.array_equal(combine(q),-combine(-q))
    v=weight(np.array([-.4,.7,-.1,0.,.08]))
    assert count(v)==sum(int(np.dot(v,j)<=0) for j in product((0,1),repeat=len(v)))
    assert all(r['zero']==24 and r['p']==1 for r in timing(y))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    test()
    print('PASS S121 ranks, polarity, coordinate fixtures, normalization, consensus and exact tails')
