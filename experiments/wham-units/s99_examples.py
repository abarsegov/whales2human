"""S99 deterministic fixtures and independent quadrature. No waveform inputs."""
from pathlib import Path
import sys, math
import numpy as np
from scipy.special import ndtr
from scipy.integrate import quad
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s99_lock import normalize,temporal
from s99_score import lag,paired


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
    z=normalize(np.stack((x,4*x+9)))
    v=temporal([z,z])
    assert np.allclose(v,[1.,0.]) and np.allclose(lag(z@v),(1.,1.,0.))
    assert np.allclose(lag(np.array([-1.,-1.,1.,1.])),(-1/3,-1/3,0.))
    assert temporal([np.zeros((6,2))]) is None
    assert normalize(np.ones((2,10,1))) is None
    assert paired(np.array([0,1,1,1]))==(3,0,.125)
    assert lag(s)==lag(-s)
    print('PASS S99 theory and fixtures',a,b,c,l)


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
