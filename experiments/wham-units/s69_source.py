"""S69. Four equal lobes, identical delay counts and two delay patterns."""
from pathlib import Path
import numpy as np
from s59_source import TAPS,MAP,DEN,RATE,sha,code
ROOT=Path(__file__).resolve().parent
ALL=('Ref','X','Bits','Scatter','Rank','Sat','Flat','Noise')
INDEX=(0,1,4,6,7)
CASES=tuple(ALL[j] for j in INDEX)
ARMS=('H','J','D','K','B','U','T')
BASE=(0,1393,1347,1439)
SHIFTS=BASE+tuple(s+7105 for s in BASE)
MODES=('Axis','Line','Space')
POSITIVES=('X',)
NEGATIVES=('Rank','Flat','Noise')


def rng(d,stream):
    assert 0<=d<=24
    return np.random.default_rng([26122769,d,stream])


def parameters(d):
    g=rng(d,0)
    samples=int(g.integers(35000,36501))+np.r_[0,np.cumsum(g.integers(3000,4001,29))]
    x=rng(d,1).permutation(np.repeat([-1,1],15))
    rank=np.empty(30)
    for sign in (-1,1):
        ids=np.flatnonzero(x==sign)
        rank[ids]=sign*rng(d,4+sign).permutation(np.arange(1,30,2))/30
    arc=np.sin(2*np.pi*(2*np.arange(30)/30+rng(d,6).random()))
    sat=np.tanh(4*arc)
    bits=np.where(sat>=0,1,-1)
    scatter=bits*rng(d,12).uniform(.70,1.,30)
    vals=np.stack([x,x,bits,scatter,rank,sat,np.ones(30)])
    assert samples[0]>32000+512 and samples[-1]<160000-512
    assert np.all(np.diff(samples)>=3000) and np.all(np.diff(samples)<=4000)
    assert x.sum()==0 and np.allclose(np.sort(rank),np.arange(-29,30,2)/30)
    assert np.array_equal(np.sign(rank),x)
    pars=rng(d,7)
    norm=float(pars.uniform(.60,.85))
    sigma=float(pars.uniform(.0030,.0044))
    phase=pars.uniform(0,2*np.pi,(30,4))
    return samples,vals,norm,sigma,phase


def render(d):
    samples,z,norm,sigma,phase=parameters(d)
    k=np.arange(-24,25)
    taper=np.cos(np.pi*k/48)**2
    pattern=np.tile([-1,1,1,-1],(7,1))
    pattern[0]=[-1,-1,1,1]
    delay=80*z[:,:,None]*pattern[:,None,:]
    angles=np.pi*(1+np.array([1/8,-1/7,1/5,-1/6]))
    clean=np.zeros((7,2,11*RATE))
    err=0.
    for v in range(2):
        spec=np.zeros((7,30,513),np.complex128)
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
            clean[:,v,t-512:t+512]=pulses[:,j]
    assert np.max(abs((clean**2).sum(axis=2)-30*norm**2))<1e-10
    noise=np.stack([np.convolve(rng(d,8+i).normal(0,sigma*w,11*RATE),TAPS,'same')
                    for i,w in enumerate((1.,1.1))])
    wave=clean+noise
    equal=noise*(np.linalg.norm(wave[0],axis=1)/np.linalg.norm(noise,axis=1))[:,None]
    assert np.max(abs(np.sum(equal**2-wave[0]**2,axis=1)))<1e-10
    wave=np.concatenate((wave,equal[None]),axis=0)
    assert np.isfinite(wave).all() and np.max(abs(wave))<1
    info=[dict(samples=samples.tolist() if c!='Noise' else [],
               labels=np.sign(z[i]).astype(int).tolist() if i<4 else []) for i,c in enumerate(ALL)]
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
