"""Independent time-domain verifier for a three-cycle Hilbert rotation."""

from __future__ import annotations

import numpy as np
from scipy.signal import hilbert


_THETA = 2.0 * np.pi / 3.0
_TOL = 1.0e-10


def _trace(name: str, value: object, n: int) -> np.ndarray:
    a = np.asarray(value)
    if a.ndim != 1 or a.shape != (n,):
        raise ValueError(f"{name} must be a one-dimensional array of length {n}")
    if a.dtype != np.dtype(np.float64) or not np.issubdtype(a.dtype, np.floating):
        raise ValueError(f"{name} must have dtype float64")
    if not np.isrealobj(a) or not np.all(np.isfinite(a)):
        raise ValueError(f"{name} must contain finite real values")
    return a


def verify_cycle(x: np.ndarray, plus: np.ndarray, minus: np.ndarray) -> float:
    """Check the full trace, preserving the DC and Nyquist frequency bins."""
    x0 = np.asarray(x)
    if x0.ndim != 1 or x0.dtype != np.dtype(np.float64):
        raise ValueError("x must be a one-dimensional float64 array")
    n = x0.size
    if n < 16 or n % 2:
        raise ValueError("trace length must be even and at least 16")
    x = _trace("x", x0, n)
    p = _trace("plus", plus, n)
    m = _trace("minus", minus, n)

    line=np.ones(n)
    line[1::2]=-1.
    base=np.mean(x)+np.mean(x*line)*line
    a,b,d=[hilbert(y-base) for y in (x,p,m)]
    step=complex(-.5,np.sqrt(3.)/2)
    residuals=[b-step*a,d-step*b,a-step*d,np.abs(a)-np.abs(b),np.abs(a)-np.abs(d)]
    for y in (p,m):
        residuals.extend([np.mean(y-x),np.mean((y-x)*line),np.mean(y*y)-np.mean(x*x)])
    error=max(float(np.max(np.abs(r))) for r in residuals)
    if not np.isfinite(error) or error>=_TOL:
        raise ValueError(f"cycle residual {error:.3e} exceeds tolerance")
    return error


if __name__=="__main__":
    rng=np.random.default_rng(160000)
    for n in (16,160000):
        x=rng.uniform(-.5,.5,n)
        x[::2]+=.2
        x[1::2]-=.1
        def rotate(phase):
            z=np.fft.rfft(x)
            z[1:-1]*=np.exp(1j*phase)
            return np.fft.irfft(z)
        p,m=rotate(_THETA),rotate(-_THETA)
        assert verify_cycle(x,p,m)<_TOL
        e=np.full(n,.5)
        e[1::2]=-.2
        assert verify_cycle(e,e,e)<_TOL
        changed=p.copy()
        changed[0]+=1.e-6
        for u,v in [(m,p),(changed,m),(np.roll(p,1),m),(p+1.e-4,m),(p,1.02*m)]:
            with np.testing.assert_raises(ValueError):
                verify_cycle(x,u,v)
    print('PASS S81 full-vector signed cycle, envelope, energy, DC and Nyquist')
