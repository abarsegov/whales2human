"""Conditional sign predictions from the registered stationary transition laws."""
from pathlib import Path
import sys,math
import numpy as np
from scipy.special import ndtri
from scipy.integrate import quad
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s99_common import tab,put,encode
from s99_examples import theory


def main(check):
    A,B,bc,lc=theory()
    rho=-2*math.sin(math.pi/10)
    def curve(u):
        g=0. if u==0 else -math.copysign(.8,u)
        s=-.8*(A*math.tanh(40*u)+B*u)
        c=-u if abs(u)==1 else math.erf(rho*ndtri((1+u)/2)/math.sqrt(2*(1-rho*rho)))
        return g,c,s,0.
    rows=[]
    for j in range(-1000,1001):
        x=j/1000
        y=curve(x)
        assert max(abs(a+b) for a,b in zip(y,curve(-x)))<1.e-12
        assert max(map(abs,y))<=1.
        rows.append(dict(ms=5*x,G=y[0],C=y[1],S=y[2],I=0.))
    signed=[-quad(lambda t:curve(t)[i],0,1,epsabs=1e-12,epsrel=1e-12)[0] for i in range(4)]
    assert np.allclose(signed,[.8,bc,.8,0],rtol=0,atol=1.e-11)
    for u in [0.,.001,.01,.05,.1,.5,.9]:
        fu=A*math.tanh(40*u)+B*u
        def k(v):
            return .5*(1-.8*fu*(A*math.tanh(40*v)+B*v))
        assert abs(quad(k,-1,1)[0]-1)<1e-12
        assert abs(2*quad(k,0,1)[0]-1-curve(u)[2])<1.e-11
    proof=dict(A=A,B=B,AR=rho,density_lower=(1-.8*max(A,-B)**2)/2,
               B_lag=signed,L_lag=[.6,lc,.6,0.],panels='GCSI',step_jump=1.6,smooth_jump=0.)
    put('s99-curves.csv',tab(rows),check)
    put('s99-theory.json',encode(proof),check)
    print('PASS S99 transition laws and moments',proof['density_lower'])


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    main('--check' in sys.argv)
