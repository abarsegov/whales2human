"""Data-free S118 checks."""
from pathlib import Path
import sys
from itertools import permutations
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s117_examples import exercise,law
from s118_score import panel,contrast,PANELS
from s118_lock import lag


def tests():
    exercise()
    law()
    for n in range(2,7):
        for v in [range(n),[j%2 for j in range(n)]]:
            q=np.array(list(permutations(v)))
            z=lag(q)
            assert abs(z.mean())<1e-13
            assert np.array_equal(z,lag(-q)) and np.array_equal(z,lag(q[:,::-1]))
    for q in [np.zeros(30),np.full(30,np.nan)]:
        try:
            lag(q)
        except AssertionError:
            continue
        raise AssertionError('invalid input accepted')
    z=np.ones((24,2))
    assert contrast(z)['flag']==1 and contrast(-z)['flag']==-1
    assert contrast(z)['p']==2**-23 and not contrast(z*0.099)['flag']
    z[:4,1]*=-1
    assert contrast(z)['positive']==20 and contrast(z)['flag']==1
    z[4:7,0]=0
    assert contrast(z)['other']==7 and contrast(z)['flag']==0
    y=np.arange(1,5761).reshape(24,2,4,30).astype(float)
    y[...,1::2]*=-1
    data=np.stack([y,y+1e4],axis=3)
    for label,c,d in PANELS:
        vals,b,s=panel(dict.fromkeys('HBDT',data),y,c,d)
        seq=y[d:d+12,:,c].ravel()
        assert np.array_equal(vals[0,:,0],seq) and np.array_equal(vals[0,:,1],seq+1e4)
        assert np.array_equal(vals[4,:,0],abs(seq))
        assert np.array_equal(b,2*(np.arange(720)//30)+(seq>0))
        assert np.array_equal(s,np.arange(720)%30)
    # G signs are a bijective function of the initial sign and 29 flip bits.
    for i in range(32):
        f=np.array([1-2*((i>>j)&1) for j in range(5)])
        v=np.cumprod(f)
        assert np.array_equal(f[1:],v[1:]*v[:-1]) and v[0]==f[0]


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    tests()
    print('PASS S118 exhaustive lag centering, ties, polarity, directional tests, path indexing and S117 fixtures')
