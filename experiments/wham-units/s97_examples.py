"""S97 engineering fixtures only. No study data."""
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s97_common import apply,matched,TICK
from s97_fit import gap,axis
from s97_score import metrics,mass


def main():
    t=np.arange(30)*200*TICK
    assert matched(t,t+70*TICK) and not matched(t,t+71*TICK)
    assert not matched(t,t[:-1]) and not matched(t[:9],t[:9])
    v=np.repeat([-4.5,4.5],15)
    side=v>0
    latent=v[None,:,None]
    q=gap(latent)
    assert np.allclose(apply(q,latent),v/9) and abs(q[1]-.5)<1e-10
    both=[q,q]
    assert mass(both,0)==0 and np.isclose(mass(both,1),.05*1.8/8) and np.isclose(mass(both,2),.18)
    pulse=latent*np.array([-1,1,1,-1])
    x=np.concatenate([pulse,7+1.5*pulse])
    learned=gap(x)
    assert np.allclose(apply(learned,x),v/9)
    train=axis(x,side)
    assert np.allclose(apply(train,x),v/4.5)
    new=np.stack([pulse[0]+3*np.array([-1,1,1,-1]),x[1]])
    assert np.allclose(apply(learned,new)-apply(learned,x),1.5/9)
    assert metrics(v,side)==(1.,1.) and metrics(-v,side)==(0.,0.)
    assert metrics(v*0,side)==(.5,.5) and metrics(v,v>=-5) is None
    print('PASS S97 frozen offsets, union, signs, ties, clocks and shift')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
