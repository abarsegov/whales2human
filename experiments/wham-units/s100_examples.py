"""S100 engineering fixtures, no study inputs."""
import sys,math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s100_lock import normalize,anonymous
from s100_score import OMEGA,metrics,flags,sign,lag


def main():
    n=np.arange(30)
    t=35500+3023*n
    times=np.stack([t,t+139,t+279,35500+2926*n,35500+3080*n])
    x=np.cos(OMEGA*times+.8)
    v=metrics(x,times)
    assert flags(v)['joint']==1 and v['w']>.999 and v['m']<-.999
    assert all(abs(v['fit'+k]-1.)<1e-10 for k in 'MWAR')
    copy=np.tile(x[0],(5,1))
    assert flags(metrics(copy,times))['stable'] and not flags(metrics(copy,times))['joint']
    assert metrics(np.zeros_like(copy),times) is None and sum(flags(None).values())==0
    assert abs(lag((-1.)**n)-1.)<1e-12
    assert sign([dict(a=v) for v in [1,0,1,1]],'a')['a_p']==.125
    pooled=normalize(np.stack([x[0],3*x[0]+12])[:,:,None])
    assert abs(np.linalg.norm(pooled)-1)<1e-12 and abs(pooled.mean())<1e-12
    assert len(anonymous())==288
    response=-np.cos(OMEGA*np.arange(2850,3251)).mean()
    exact=-math.sin(401*OMEGA/2)*math.cos(3050*OMEGA)/(401*math.sin(OMEGA/2))
    assert abs(response-exact)<1e-12 and abs(exact-.20479533)<1.e-8
    print('PASS S100 clock and constant controls',response)


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
