"""S70. Four equal lobes, identical delay counts and two delay patterns."""
from pathlib import Path
import numpy as np
from s59_source import TAPS,MAP,DEN,RATE,sha,code
ROOT=Path(__file__).resolve().parent
CASES=('Ref','X','Rank','Flat','Noise')
INDEX=tuple(range(5))
ARMS=('H','J','D','K','B','U','T')
BASE=(0,1393,1347,1439)
SHIFTS=BASE+tuple(s+7105 for s in BASE)


def rng(d,stream):
    assert 0<=d<=24
    return np.random.default_rng([26122770,d,stream])


def parameters(d,v):
    assert v in (0,1)
    g=rng(d,100*v)
    samples=int(g.integers(35000,36501))+np.r_[0,np.cumsum(g.integers(3000,4001,29))]
    assert samples[0]>32000+512 and samples[-1]<160000-512
    assert 3000<=np.diff(samples).min()<=np.diff(samples).max()<=4000
    x=rng(d,1).permutation(np.repeat([-1,1],15))
    rank=np.empty(30)
    for sign in (-1,1):
        ids=np.flatnonzero(x==sign)
        rank[ids]=sign*rng(d,4+sign).permutation(np.arange(1,30,2))/30
    order=rng(d,20).permutation(30) if v else np.arange(30)
    assert np.array_equal(np.sort(order),np.arange(30)) and (not v or np.any(np.diff(order)!=1))
    z=np.stack([x,x,rank,np.ones(30)])[:,order]
    assert np.array_equal(np.sign(z[2]),z[1])
    pars=rng(d,100*v+7)
    norm=float(pars.uniform(.60,.85))
    sigma=float(pars.uniform(.0030,.0044))
    phase=pars.uniform(0,2*np.pi,(30,4))
    return samples,z,norm,sigma,phase,order


def render(d):
    k=np.arange(-24,25)
    taper=np.cos(np.pi*k/48)**2
    pattern=np.tile([-1,1,1,-1],(4,1))
    pattern[0]=[-1,-1,1,1]
    angles=np.pi*(1+np.array([1/8,-1/7,1/5,-1/6]))
    wave=np.zeros((5,2,11*RATE))
    err=0.
    info=[]
    for v in range(2):
        samples,z,norm,sigma,phase,order=parameters(d,v)
        delay=80*z[:,:,None]*pattern[:,None,:]
        spec=np.zeros((4,30,513),np.complex128)
        for j,f in enumerate((192,256,320,384)):
            arg=phase[None,:,j,None]+v*angles[j]-np.pi/512*delay[:,:,j,None]*k
            spec[:,:,f-24:f+25]=taper*np.exp(1j*arg)
        pulses=np.roll(np.fft.irfft(spec,n=1024),512,axis=2)
        pulses*=norm/np.linalg.norm(pulses,axis=2,keepdims=True)
        assert abs(np.linalg.norm(pulses,axis=2)-norm).max()<1e-12
        mag=np.abs(np.fft.rfft(pulses))
        err=max(err,float(abs(mag-mag[0:1]).max()))
        assert err<1e-11
        for j,t in enumerate(samples):
            wave[:4,v,t-512:t+512]=pulses[:,j]
        assert np.max(abs((wave[:4,v]**2).sum(axis=1)-30*norm**2))<1e-10
        noise=np.convolve(rng(d,100*v+8).normal(0,sigma*(1+.1*v),11*RATE),TAPS,'same')
        wave[:4,v]+=noise
        wave[4,v]=noise*(np.linalg.norm(wave[0,v])/np.linalg.norm(noise))
        assert abs(np.sum(wave[4,v]**2-wave[0,v]**2))<1e-10
        info.append([dict(samples=samples.tolist() if i<4 else [],identity=order.tolist() if i<4 else [],
                          labels=z[i].astype(int).tolist() if i<2 else []) for i in range(5)])
    assert np.isfinite(wave).all() and np.max(abs(wave))<1
    return wave,info,err


def crop(wave,c,receiver,shift):
    assert shift in SHIFTS and receiver in (0,1)
    start=RATE-shift
    return wave[INDEX[c],receiver,start:start+10*RATE].copy()


def grid(shift):
    assert shift in SHIFTS
    first=58+25*int(shift>=6966)+5*int(shift not in (0,7105))
    ix=np.arange(first,first+459,dtype=np.int64)
    return (RATE-shift)*DEN+(2*ix+1)*768*RATE
