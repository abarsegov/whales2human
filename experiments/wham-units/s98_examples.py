"""Engineering fixtures, no event banks."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s98_oracle import basis,bounds,decision


def main():
    y=np.tile([-1.,1.],45)
    for fresh,want in ((.5,1.),(.075,.3),(-.5,0.)):
        vals=y*np.repeat([.5,fresh,fresh],30)
        x=np.stack([vals,3*vals+40])[:,:,None]
        E=basis(x,False)
        assert E.shape==(90,2)
        lo,hi,r,z=bounds(E,y)
        assert abs(lo-want)<1e-8 and abs(hi-want)<1e-8 and z.shape==(151,)
        lo2,hi2,_,_=bounds(E,-y)
        assert abs(lo-lo2)<1e-8 and abs(hi-hi2)<1e-8
    g=np.random.default_rng(773)
    x=g.normal(size=(2,90,48))
    E=basis(x,False)
    assert E.shape==(90,30) and basis(x,True).shape==(90,5)
    assert np.allclose(E[:30]@E[:30].T,np.eye(30))
    assert decision(.399999999,.400000001)==(-1,1)
    assert decision(.4,.41)==(1,1) and decision(0.,1e-10)==(0,0)
    print('PASS S98 exact, narrow, contradictory, sign flip, interpolation, thresholds')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
