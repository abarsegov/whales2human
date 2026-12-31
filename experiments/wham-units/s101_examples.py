"""S101 fixtures. No study inputs."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s101_probe import design,fit,diagnose,lag,sign


def main():
    t=35500+np.arange(30)*2999
    p,s=[design(t,k) for k in (0,3)]
    b=np.array([.7,-.2])
    x,y=p@b,s@b
    assert np.allclose(fit([p,p],[x,x]),b)
    out=diagnose(x,y,x,y)
    assert out['passed'] and out['difference']>.999 and out['residual'] is None
    assert not diagnose(x,x,x,y)['passed']
    assert not diagnose(x,y,y,x)['passed']
    assert lag((-1.)**np.arange(30))==1.
    assert sign([dict(x=v) for v in [1,2,3,0,None]],'x')['x_p']==.125
    print('PASS S101 phase fixtures, invariance, undefined and ties')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
