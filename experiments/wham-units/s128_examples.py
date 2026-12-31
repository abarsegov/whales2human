"""S128 constructed test cases only. No archive or planned simulation inputs."""
from pathlib import Path
from itertools import product
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import s128_core as s


def main():
    p,g=s.basis()
    u,w=s.uniform_basis()
    assert s.code(np.array([-.2,.2,.21,-.81,1.]),s.WIDTH).tolist()==[0,5,6,4,9]
    assert s.code(np.array([-.025,.05,.2,.60,.61]),s.LIMIT).tolist()==[0,6,7,8,9]
    assert np.max(abs(p@g-u@w))<1e-12
    assert np.max(abs(s.posterior(np.eye(10),p,g)-g))<1e-13
    assert np.max(abs(s.identity_estimate(np.zeros(10),p,g)-p@g))<1e-13
    t=np.ones((10,12))/12
    j,a,b=s.substitutions(t,p,g)
    assert abs(j-p@g).max()<1e-12 and np.allclose(a[:,0],[-1]*4+[1]*4)
    assert np.allclose(a[:,0],a[:,2]) and np.allclose(b[:,::2],0)
    assert np.allclose(b[:,3],g[:5,3].repeat(3))
    r=np.arange(1,121,dtype=float).reshape(10,12)
    r/=r.sum(1)[:,None]
    j,a,b=s.substitutions(r,p,g)
    for sign,h in product(range(2),range(4)):
        weights=[p[i]*(i//5==sign)*sum(r[i,3*h:3*h+3]) for i in range(10)]
        assert np.allclose(a[sign*4+h],np.average(g,axis=0,weights=weights))
    for k,v in product(range(5),range(3)):
        weights=[p[i]*(i%5==k)*sum(r[i,v::3]) for i in range(10)]
        assert np.allclose(b[3*k+v],np.average(g,axis=0,weights=weights))
    assert not np.any(s.partial_score(.5*(g[:5]+g[5:])))
    vals=np.array([[.05,-.05],[.05,.05]])
    assert np.allclose(np.exp(s.forward(s.exact(vals))[:,0]),[1.8,.2])
    for row in [[1,1,0,-1],[-3,-1,0,7,3],[-2,0,2,0]]:
        assert s.swaps(np.array(row))==sum(np.dot(row,v)>=sum(row) for v in product([-1,1],repeat=len(row)))
    scores=np.array([[0.]*24,[1.]*24,[1.]*12+[0.]*12])
    c,hit,one,two,ok=s.evaluate(scores)
    assert c.tolist()==[2**24,1,2**12] and ok.tolist()==[False,True,False]
    assert hit.tolist()==[False,True,True] and np.array_equal(ok,one&two)
    print('PASS S128 substitutions, hidden signs, boundaries, calibration, direction and tails')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
