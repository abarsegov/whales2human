"""S122 synthetic fixtures without training archives."""
from pathlib import Path
import sys
from itertools import product
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s122_lock import pencil,alignment,fit
from s122_score import sign_test,stable,verdict


def test():
    b=np.diag([2.,3.,1.,2.])
    a=np.diag([.4,2.1,.3,-.2])
    v,e,g=pencil(a,b)
    assert np.allclose(e,[.7,.3,.2]) and np.allclose(v,np.eye(4)[[1,2]])
    assert abs(g-.1/.7)<1e-12 and alignment(v[1],-v[1])==-1
    try:
        pencil(np.eye(4),np.eye(4))
    except AssertionError:
        pass
    else:
        raise AssertionError('undetected degeneracy')
    rng=np.random.default_rng(512)
    data=rng.normal(size=(2,4,1,30,6))+rng.normal(size=(2,4,4,30,6))*.1
    h,r=fit(data.copy(),True)
    t,s=fit(data[:,[1,3,0,2]][:,:,[2,1,0,3]].copy(),True)
    assert abs(h-t).max()<1.e-9 and np.allclose(r['values'],s['values'])
    y=np.ones((1,1,8))
    for k in range(9):
        x=np.ones((3,1,1,2,8))
        x[...,:k]*=-1
        z=sign_test(x,y)
        p=sum(abs(sum(v))>=abs(8-2*k) for v in product([-1,1],repeat=8))/256
        assert abs(float(z['p'])-p)<1.e-12 and z['reverse']==k
    x[2,0,0,1,0]=1.
    x[1,0,0,0,1]=0.
    assert sign_test(x,y)['eligible']==6
    assert sign_test(x*0,y)['passed']==0
    u=np.arange(240.).reshape(1,1,4,2,30)
    st=stable([r]*3,dict(halves=.8),u,u)
    assert st['stable'] and not stable([r]*3,dict(halves=.49),u,u)['stable']
    sg={a:dict(passed=int(a in ('all','U','Y')),orientation=1) for a in ['all','U','Y','T','M']}
    coord=dict(H1=[False,True],H2=[True,False],Y=[True,False],M=[False,True],U=[True,False],T=[False,False])
    assert verdict(st,sg,coord,dict(H2=1))['shared']
    assert not verdict(st,sg,coord,dict(H2=-1))['shared']
    sg['M']['passed']=1
    assert not verdict(st,sg,coord,dict(H2=1))['sign']


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    test()
    print('PASS S122 eigensystem, permutation, splits, ties, fair signs and control gates')
