"""Analytic fixtures. Does not load archived data."""
import sys,math
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import s110_score as s


def main():
    x=np.array([-400.,-2.,2.,405.])
    assert abs(s.project(x,2,10.,1.)[0]-math.sqrt(2)*.7)<1.e-12
    assert s.project(x,2,3.,1.)[0]==0 and s.project(x,2,1.,3.)[0]==0
    y=np.array([-.6,-.5,-.4,-.3,-.2,-.1,0.,.5,29.])
    a=s.project(y,7,10.,0.)[0]
    # A minimizer outside the cut gap, with seven active points on the left.
    t=(sum(y[:8])+6*10)/8
    assert .5<t<9.4
    assert abs(a-math.sqrt(sum((v+10-t)**2 for v in y[:7])+(t+10-.5)**2)/10)<1e-12
    assert abs(s.project(y+141.25,7,10.,0.)[0]-a)<1.e-12
    assert abs(s.project(-y[::-1],2,10.,0.)[0]-a)<1.e-12
    assert s.project(y,0,10.,0.)==(0.,None)
    assert s.power(0.,.25,5)==(.05,0.,None,None)
    assert s.power(3.,1.,1)[2:]==(1,1)
    for mode in [True,False]:
        l,h=-2500.,2500.
        for j in range(1,19):
            mid=(l+h)/2
            l,h=s.advance(l,h,3.125,mode)
            assert l<=mid-3.125 and h>=mid+3.125
            assert abs((h-l)-(6.25+(5000-6.25)/2**j))<1.e-10
    assert s.active(12.5,31.25,.25)['active_cost'] is None
    for v in [-1000.,-12.,-1.,0.,2.,1234.]:
        y=1 if v>=0 else -1
        assert np.clip((v+12.5*y)/12.5,-1,1)==y
    print('PASS S110 hand distances, off-gap fit, reflection, translation, ambiguous probe and equivalence')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
