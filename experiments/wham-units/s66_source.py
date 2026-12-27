"""S66. Move the chirp parameter only. Keep the carrier phase at each slot."""
from pathlib import Path
import numpy as np
from s59_source import TAPS,MAP,DEN,RATE,sha,code
ROOT=Path(__file__).resolve().parent
ALL=('X','Bits','Rank','Swap','Sat','Move','Flat','Scatter','Noise')
INDEX=(0,1,7,2,3,4,5,6,8)
CASES=tuple(ALL[i] for i in INDEX)
ARMS=('H','J','D','K','B','T')
SHIFTS=(0,34,7105,7139)
MODES=('One','Half')
POSITIVES=('X','Bits','Scatter')
NEGATIVES=('Rank','Swap','Sat','Flat','Noise')


def rng(d,stream):
    assert 0<=d<=24
    return np.random.default_rng([26122766,d,stream])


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
    p=np.tile(np.arange(30),(2,1))
    for j,signs in enumerate((x,bits)):
        f=rng(d,11-j)
        for sign in (-1,1):
            slots=np.flatnonzero(signs==sign)
            for _ in range(100):
                trial=f.permutation(slots)
                if (trial!=slots).all():
                    p[j,slots]=trial
                    break
            else:
                raise AssertionError('derangement')
        assert (np.sort(p[j])==np.arange(30)).all() and (p[j]!=np.arange(30)).all()
        assert np.array_equal(signs[p[j]],signs)
    scatter=bits*rng(d,12).uniform(.70,1.,30)
    vals=np.stack([x,bits,rank,rank[p[0]],sat,sat[p[1]],np.ones(30),scatter])
    assert samples[0]>32000+512 and samples[-1]<160000-512
    assert np.all(np.diff(samples)>=3000) and np.all(np.diff(samples)<=4000)
    assert x.sum()==0 and np.allclose(np.sort(rank),np.arange(-29,30,2)/30)
    assert np.array_equal(np.sign(rank),x)
    pars=rng(d,7)
    norm=float(pars.uniform(.60,.85))
    sigma=float(pars.uniform(.0030,.0044))
    phase=pars.uniform(0,2*np.pi,30)
    return samples,vals,norm,sigma,phase,p


def render(d):
    samples,z,norm,sigma,phase,p=parameters(d)
    k=np.arange(-128,129)
    common=np.cos(np.pi*k/256)**2
    carriers=np.tile(phase,(8,1))
    rot=np.exp(1j*(carriers[:,:,None]-np.pi*2.5*z[:,:,None]*k**2/1024))
    clean=np.zeros((8,2,11*RATE))
    err=0.
    for v in range(2):
        spec=np.zeros((8,30,513),np.complex128)
        spec[:,:,160:417]=rot*common*(1+.2*v*k/128)*(-1)**v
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
               labels=np.sign(z[i]).astype(int).tolist() if i in (0,1,7) else []) for i,c in enumerate(ALL)]
    return wave,info,err


def crop(wave,c,receiver,shift):
    assert shift in SHIFTS and receiver in (0,1)
    start=RATE-shift
    return wave[INDEX[c],receiver,start:start+10*RATE].copy()


def grid(shift):
    assert shift in SHIFTS
    first=58+25*int(shift>=6966)
    ix=np.arange(first,first+459,dtype=np.int64)
    return (RATE-shift)*DEN+(2*ix+1)*768*RATE
