"""S78. Equal second moments along smooth and binary delay trajectories."""
from pathlib import Path
import numpy as np
from s59_source import TAPS,MAP,DEN,RATE,sha,code
ROOT=Path(__file__).resolve().parent
CASES=('X','Rank','Flat','Match','Burst','Ring','Smooth','Sharp','Noise')
INDEX=(1,2,3,4,5,6,7,8,9)
ARMS=('H','J','D','K','B','U','T')
SHIFTS=(0,64,128,192)


def rng(d,stream):
    assert 0<=d<=24
    return np.random.default_rng([26122778,d,stream])


def parameters(d,v):
    assert v in (0,1)
    g=rng(d,100*v)
    samples=int(g.integers(35000,36501))+np.r_[0,np.cumsum(g.integers(2850,3251,29))]
    assert samples[0]>32000+512 and samples[-1]<160000-512
    assert 2850<=np.diff(samples).min()<=np.diff(samples).max()<=3250
    x=rng(d,1).permutation(np.repeat([-1,1],15))
    rank=np.empty(30)
    for sign in (-1,1):
        ids=np.flatnonzero(x==sign)
        rank[ids]=sign*rng(d,4+sign).permutation(np.arange(1,30,2))/30
    order=rng(d,20).permutation(30) if v else np.arange(30)
    assert np.array_equal(np.sort(order),np.arange(30)) and (not v or np.any(np.diff(order)!=1))
    z=np.stack([x,x,rank,np.ones(30),x*np.sqrt(899/2700)])[:,order]
    assert np.array_equal(np.sign(z[2]),z[1])
    assert abs(z[4]@z[4]-z[2]@z[2])<1.e-12 and np.array_equal(np.sign(z[4]),z[1])
    pars=rng(d,100*v+7)
    norm=float(pars.uniform(.60,.85))
    sigma=float(pars.uniform(.0030,.0044))
    phase=pars.uniform(0,2*np.pi,(30,4))
    return samples,z,norm,sigma,phase,order


def ring(d,order):
    theta=2*np.pi*(rng(d,30).permutation(30)[order]+.25)/30
    p=np.array([-1,1,1,-1])
    q=np.array([-1,1,-1,1])
    y=80*np.sqrt(899/2700)*(np.cos(theta[:,None])*p+np.sin(theta[:,None])*q)
    assert np.max(abs(y.mean(axis=0)))<1.e-12
    assert np.max(abs((y*y).mean(axis=1)-80**2*899/2700))<1.e-10
    assert np.max(abs(y[:,:2].sum(axis=1)))==np.max(abs(y[:,2:].sum(axis=1)))==0
    return y


def curves(rank):
    rows=[]
    for slope in (1,8):
        y=np.tanh(slope*np.pi*rank)
        y=y*np.sqrt((899/2700)/np.mean(y*y))
        assert np.max(abs(np.mean(y)))<1.e-12 and abs(np.mean(y*y)-899/2700)<1.e-12
        assert np.array_equal(np.sign(y),np.sign(rank))
        delta=np.diff(y[np.argsort(rank)])
        assert min(delta)>=0 and len(np.unique(y))>2 and (slope>1 or min(delta)>0)
        rows.append(y)
    return np.stack(rows)


def render(d):
    k=np.arange(-24,25)
    taper=np.cos(np.pi*k/48)**2
    pattern=np.tile([-1,1,1,-1],(5,1))
    pattern[0]=[-1,-1,1,1]
    angles=np.pi*(1+np.array([1/8,-1/7,1/5,-1/6]))
    wave=np.zeros((10,2,11*RATE))
    err=0.
    info=[]
    for v in range(2):
        samples,z,norm,sigma,phase,order=parameters(d,v)
        delay=80*z[:,:,None]*pattern[:,None,:]
        smooth=80*curves(z[2])[:,:,None]*pattern[1][None,None,:]
        delay=np.concatenate((delay,ring(d,order)[None],smooth),axis=0)
        spec=np.zeros((8,30,513),np.complex128)
        for j,f in enumerate((192,256,320,384)):
            arg=phase[None,:,j,None]+v*angles[j]-np.pi/512*delay[:,:,j,None]*k
            spec[:,:,f-24:f+25]=taper*np.exp(1j*arg)
        pulses=np.roll(np.fft.irfft(spec,n=1024),512,axis=2)
        pulses*=norm/np.linalg.norm(pulses,axis=2,keepdims=True)
        assert abs(np.linalg.norm(pulses,axis=2)-norm).max()<1e-12
        mag=np.abs(np.fft.rfft(pulses))
        err=max(err,float(abs(mag-mag[0:1]).max()))
        assert err<1e-11
        random_phase=rng(d,100*v+9).uniform(0,2*np.pi,(30,4,49))
        spectrum=np.zeros((30,513),np.complex128)
        for j,f in enumerate((192,256,320,384)):
            spectrum[:,f-24:f+25]=taper*np.exp(1j*random_phase[:,j])
        burst=np.roll(np.fft.irfft(spectrum,n=1024),512,axis=1)
        n=np.arange(-512,512)
        burst*=np.where(abs(n)<=128,np.cos(np.pi*n/256)**2,0)
        burst*=norm/np.linalg.norm(burst,axis=1,keepdims=True)
        assert np.isfinite(burst).all() and np.max(abs(burst[:,abs(n)>128]))==0
        pulses=np.concatenate((pulses[:5],burst[None],pulses[5:]),axis=0)
        for j,t in enumerate(samples):
            wave[:9,v,t-512:t+512]=pulses[:,j]
        assert np.max(abs((wave[:9,v]**2).sum(axis=1)-30*norm**2))<1e-10
        noise=np.convolve(rng(d,100*v+8).normal(0,sigma*(1+.1*v),11*RATE),TAPS,'same')
        wave[:9,v]+=noise
        wave[9,v]=noise*(np.linalg.norm(wave[0,v])/np.linalg.norm(noise))
        assert abs(np.sum(wave[9,v]**2-wave[0,v]**2))<1e-10
        info.append([dict(samples=samples.tolist() if i<9 else [],identity=order.tolist() if i<9 else [],
                          labels=z[1].astype(int).tolist() if i in (0,1,4) else []) for i in range(10)])
    assert np.isfinite(wave).all() and np.max(abs(wave))<1
    return wave,info,err


def taper(n):
    return .5-.5*np.cos(np.pi*np.arange(n)/n)


def shape(x,m):
    w=taper(m)
    x[..., :m]*=w
    x[..., -m:]*=w[::-1]
    return x


def edges(d,v):
    sigma=parameters(d,v)[3]
    gen=rng(d,40+v)
    p=np.stack([np.convolve(gen.normal(0,3*sigma*(1+.1*v),2400),TAPS,'same') for _ in range(2)])
    return shape(p,160)


def place(wave,c,v,packets,k):
    assert k in SHIFTS and c in range(9)
    y=np.zeros(160000)
    y[320:2720]=packets[0]
    y[157120:159520]=packets[1]
    y[4800+160*k:108800+160*k]=shape(wave[INDEX[c],v,28800:132800].copy(),320)
    assert np.isfinite(y).all() and np.max(abs(y))<1.
    return y


def origin(k):
    assert k in SHIFTS
    return 24000-160*k


def steps(k):
    return (441*k+384)//768


def frames(k):
    start=min(96,14+steps(k))
    return np.arange(start,start+459,dtype=np.int64)


def grid(k):
    return origin(k)*DEN+(2*frames(k)+1)*768*RATE


def cycle(x):
    """No time annotation, event detector or carrier information."""
    assert x.ndim==1 and x.size==160000 and x.dtype==np.float64
    a=np.fft.rfft(x)
    out=[x]
    for angle in (2*np.pi/3,-2*np.pi/3):
        b=a.copy()
        b[1:-1]*=np.exp(1j*angle)
        y=np.fft.irfft(b,n=x.size)
        assert np.max(np.abs(np.abs(np.fft.rfft(y))-np.abs(a)))<1.e-10
        assert np.isfinite(y).all() and np.max(abs(y))<1.
        out.append(y)
    return np.stack(out)
