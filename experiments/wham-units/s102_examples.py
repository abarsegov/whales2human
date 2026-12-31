"""S102 deterministic fixtures and independent quadrature. No waveform inputs."""
from pathlib import Path
import sys, math
import numpy as np
from scipy.special import ndtr
from scipy.integrate import quad
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s102_lock import normalize,temporal
from s102_score import lag,paired,views,concord,describe
from s102_checks import geometry,verify_clock,verify_layout
from s102_source import grid,SHIFTS
from s102_guard import report


def theory():
    # Gauss-Legendre nodes on [0,1], solved by elimination.
    t,m=np.polynomial.legendre.leggauss(160)
    u=(1+t)/2
    m=m/2
    w=np.tanh(40*u)
    r0=m@w
    r1=(m*u)@w
    a=1/(4*r0-6*r1)
    b=1.5-3*r1*a
    f=a*w+b*u
    # On positive u, b <= f <= a. Extend by oddness.
    assert 1<a<1.1 and -1<b<0 and 1-.8*max(a,-b)**2>0
    assert abs(m@f-1)<1.e-12 and abs(m@(u*f)-.5)<1.e-12
    k=1-.8*np.outer(f,f)
    assert abs(m@(k@m)-.2)<1.e-12
    assert abs((m*u)@(k@(m*u))-.05)<1.e-12
    rho=-2*math.sin(math.pi/10)
    # Integrate the conditional mean and sign mean of the Gaussian copula.
    def integral(g):
        return -2*quad(lambda z: math.exp(-z*z/2)*g(z)/math.sqrt(2*math.pi),0,11,epsabs=1.e-13)[0]
    b_c=integral(lambda z:2*ndtr(z*rho/math.sqrt(1-rho**2))-1)
    l_c=3*integral(lambda z:(2*ndtr(z)-1)*(2*ndtr(z*rho/math.sqrt(2-rho**2))-1))
    assert abs(l_c-.6)<1.e-12 and abs(b_c+2*math.asin(rho)/math.pi)<1.e-12
    return float(a),float(b),b_c,l_c


def main():
    a,b,c,l=theory()
    s=(-1.)**np.arange(30)
    x=np.stack((s,np.zeros_like(s)),axis=1)
    assert geometry() and all(verify_clock(k,grid(k)) for k in SHIFTS)
    assert SHIFTS==(0,64,128,192)
    w=np.linspace(-2.,2.,30)
    y=np.array([x+np.outer(w,v) for v in ((0,1),(0,0),(0,-1),(0,0))])
    z=normalize(y).mean(0)
    assert np.allclose(z,x/np.sqrt(30.))
    t=np.stack((s+w,s,s-w,s))
    m=views(t,s)
    assert m['first']>0 and abs(m['second'])<1e-14 and m['opposite']>.999 and m['single']<.80
    assert abs(m['rho']-1.)<1e-12
    assert concord(s,-s)==-1. and concord(0*s,0*s) is None
    assert describe([dict(m,agreement_signed=1.)]*24)['opposite_wins']==24
    assert views(np.stack((s+w,s-w,s+w,s-w)),s)['second']>0.
    buf=np.zeros((4,441000),'f4')
    for j,k in enumerate(SHIFTS):
        buf[j,(k+55)*441]=.25
    assert verify_layout(buf,SHIFTS,True)['different']==0
    buf[3,(192+55)*441]+=np.float32(2**-24)
    try:
        verify_layout(buf,SHIFTS,True)
    except AssertionError:
        assert report(buf,SHIFTS)['comparisons'][2]['failed_sites'][0]['step_distance']==2
    else:
        raise RuntimeError('missed veto')
    v=temporal([z,z])
    assert np.allclose(v,[1.,0.]) and np.allclose(lag(z@v),(1.,1.,0.))
    assert np.allclose(lag(np.array([-1.,-1.,1.,1.])),(-1/3,-1/3,0.))
    assert temporal([np.zeros((6,2))]) is None
    assert normalize(np.ones((4,10,1))) is None
    assert paired(np.array([0,1,1,1]))==(3,0,.125)
    assert lag(s)==lag(-s)
    print('PASS S102 theory and fixtures',a,b,c,l)


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
