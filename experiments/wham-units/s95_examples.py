"""S95 independent engineering fixtures, no panel input."""
import sys
from pathlib import Path
import math
from fractions import Fraction
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s95_measure import compare,IX,adapter
from s95_sum import total,exactmean,stages,stable_probe


def main():
    tiny=np.nextafter(0.,1.)
    g=np.random.default_rng(95)
    for a in [np.array([1.,tiny,-1.,0.,-0.,-tiny*2]),
              np.array([1.e90,-1.e90,1.e-298,1.e-306,tiny]),
              np.array([.3,.7,-.4,-.6]),g.standard_normal(321),
              np.ldexp(g.standard_normal(500),g.integers(-1050,990,500))]:
        ref=sum(map(Fraction.from_float,a))
        assert Fraction(total(a),1<<1074)==ref
        assert exactmean(a)==float(ref)/len(a)==math.fsum(a)/len(a)
        assert total(a)==total(a[::-1])==total(g.permutation(a))
    bad=np.array([np.nan,np.inf,-np.inf])
    try:
        total(bad)
    except ValueError:
        pass
    else:
        raise AssertionError('finite guard')
    a=np.zeros(441000,np.float32)
    b=a.copy()
    t=np.nextafter(np.float32(0.),np.float32(1.))
    a[:5]=[-t,-t,-0.,1.,.5]
    b[:5]=[0.,t,0.,np.nextafter(np.float32(1),np.float32(2)),.5]
    z,_=compare(a,b,True)
    assert z['max_steps']==2 and z['over_abs']==z['over_step']==1
    assert z['bits']==4 and z['changed']==3
    x=np.ones(441000)
    x[0]=1.e17
    x[-1]=-1.e17
    assert total(x)==(440998<<1074)
    for kind in ('PMEB'):
        coeff,values=stages(x,kind)
        assert all(np.isfinite(v).all() for v in values)
    assert stable_probe(x)[::-1].tobytes()==stable_probe(x[::-1]).tobytes()
    for u in (441,160):
        assert all(len(v)==u*1000 for v in IX[u])
    print('PASS S95 arithmetic fixtures, permutations, cancellation, adjacent signs, zeros and gates')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
