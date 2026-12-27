"""S61. Synthetic order cues with constant isolated-pulse DFT magnitude."""
from pathlib import Path
import numpy as np
from s59_source import TAPS,MAP,VIEWS,DEN,RATE,sha,code,crop
ROOT=Path(__file__).resolve().parent
CASES=('X','Y','Rank','Arc','Sat','Flat','Noise')
ARMS=('H','D','B','T')


def rng(d,stream):
    assert 0<=d<=24
    return np.random.default_rng([26122761,d,stream])


def parameters(d):
    g=rng(d,0)
    samples=int(g.integers(35000,36501))+np.r_[0,np.cumsum(g.integers(3000,4001,29))]
    x=rng(d,1).permutation(np.repeat([-1,1],15))
    y=x.copy()
    f=rng(d,2)
    z=np.empty(30)
    for sign in (-1,1):
        ids=np.flatnonzero(x==sign)
        y[f.choice(ids,7,replace=False)]*=-1
        z[ids]=sign*rng(d,4+sign).permutation(np.arange(1,30,2))/30
    arc=np.sin(2*np.pi*(np.arange(30)/30+rng(d,6).random()))
    vals=np.stack([x,y,z,arc,np.tanh(4*arc),np.ones(30)])
    assert (samples[0]>32000+512 and samples[-1]<160000-512 and
            np.all(np.diff(samples)>=3000) and np.all(np.diff(samples)<=4000))
    assert (x!=y).sum()==14 and x.sum()==y.sum()==0
    assert np.allclose(np.sort(z),np.arange(-29,30,2)/30) and np.array_equal(np.sign(z),x)
    pars=rng(d,7)
    norm=float(pars.uniform(.60,.85))
    sigma=float(pars.uniform(.0030,.0044))
    phase=pars.uniform(0,2*np.pi,30)
    return samples,vals,norm,sigma,phase


def render(d):
    samples,z,norm,sigma,phase=parameters(d)
    k=np.arange(-128,129)
    common=np.cos(np.pi*k/256)**2
    rot=np.exp(1j*(phase[None,:,None]-np.pi*2.5*z[:,:,None]*k**2/1024))
    clean=np.zeros((6,2,11*RATE))
    err=0.
    for v in range(2):
        spec=np.zeros((6,30,513),np.complex128)
        spec[:,:,160:417]=rot*common*(1+.2*v*k/128)*(-1)**v
        pulses=np.roll(np.fft.irfft(spec,n=1024),512,axis=2)
        pulses*=norm/np.linalg.norm(pulses,axis=2,keepdims=True)
        assert abs(np.linalg.norm(pulses,axis=2)-norm).max()<1e-12
        mag=np.abs(np.fft.rfft(pulses))
        err=max(err,float(abs(mag-mag[0:1]).max()))
        assert err<1e-11
        for j,p in enumerate(samples):
            clean[:,v,p-512:p+512]=pulses[:,j]
    assert np.max(abs((clean**2).sum(axis=2)-30*norm**2))<1e-10
    noise=np.stack([np.convolve(rng(d,8+i).normal(0,sigma*w,11*RATE),TAPS,'same')
                    for i,w in enumerate((1.,1.1))])
    wave=clean+noise
    equal=noise*(np.linalg.norm(wave[0],axis=1)/np.linalg.norm(noise,axis=1))[:,None]
    assert np.max(abs(np.sum(equal**2-wave[0]**2,axis=1)))<1e-10
    wave=np.concatenate((wave,equal[None]),axis=0)
    assert np.isfinite(wave).all() and np.max(abs(wave))<1
    info=[dict(samples=samples.tolist() if c!='Noise' else [],
               labels=z[i].astype(int).tolist() if i<2 else []) for i,c in enumerate(CASES)]
    return wave,info,err
