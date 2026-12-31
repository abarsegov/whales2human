"""S91 synthetic delay probes. This module is kept out of blind feature extraction."""
import sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s80_source import TAPS,RATE,DEN,shape,sha,code,INDEX
SHIFTS=(0,3)


def place(wave,c,v,packets,k):
    assert k in SHIFTS and c in range(4)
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

CASES=('Free','Held','Burst','Noise')
A=np.sqrt(899/2700)


def rng(d,s):
    return np.random.default_rng([26123090 if d<20 or (d,s)==(24,91) else 26123191,d,s])


def settings(d):
    assert 0<=d<=24
    g=rng(d,1)
    flip=int(g.integers(2))
    pairs=[]
    for h in range(2):
        omit=(0,3) if h==flip else (1,2)
        missing=int(g.choice(omit))
        for code in range(4):
            pairs.extend([(2*h-1,code//2,code%2)]*(4-int(code==missing)))
    sign,a,b=g.permutation(np.array(pairs,dtype=int)).T
    assert np.count_nonzero(a==b)==15 and sign.sum()==0
    clock=rng(d,2)
    t=int(clock.integers(35000,36501))+np.r_[0,np.cumsum(clock.integers(2850,3251,29))]
    return dict(sign=sign.tolist(),roles=np.stack([a,1-a,b,1-b]).tolist(),samples=t.tolist())


def scene(d,r,meta):
    t=np.array(meta['samples'])
    inner=np.array(meta['roles'][r],bool)
    z=np.array(meta['sign'])*np.where(inner,np.tanh(np.pi/4),1.)
    dt=80*A*z[:,None]*np.array([-1,1,1,-1])
    g=rng(d,100*r+3)
    norm=g.uniform(.60,.85)
    sigma=g.uniform(.0030,.0044)
    free=g.uniform(0,2*np.pi,(30,4))
    held=rng(d,12).uniform(0,2*np.pi,(30,4))
    phi=np.stack([free,held])
    k=np.arange(-24,25)
    w=np.cos(np.pi*k/48)**2
    spec=np.zeros((3,30,513),complex)
    scramble=rng(d,100*r+4).uniform(0,2*np.pi,(30,4,49))
    for j,f in enumerate((192,256,320,384)):
        arg=phi[:,:,j,None]-np.pi/512*dt[None,:,j,None]*k
        spec[:2,:,f-24:f+25]=w*np.exp(1j*arg)
        spec[2,:,f-24:f+25]=w*np.exp(1j*scramble[:,j])
    pulse=np.roll(np.fft.irfft(spec,n=1024),512,axis=2)
    offset=np.arange(-512,512)
    pulse[2]*=np.where(abs(offset)<=128,np.cos(np.pi*offset/256)**2,0)
    pulse*=norm/np.linalg.norm(pulse,axis=2,keepdims=True)
    assert np.max(abs(np.linalg.norm(pulse,axis=2)-norm))<1e-12
    assert np.min(np.linalg.norm(pulse[0]-pulse[1],axis=1))>.01
    diff=float(np.max(abs(np.diff(abs(np.fft.rfft(pulse[:2])),axis=0))))
    assert diff<1.e-11 and t.min()>32000 and t.max()<132800-512
    noise=np.convolve(rng(d,100*r+5).normal(0,sigma,11*RATE),TAPS,'same')
    wave=np.zeros((5,1,len(noise)))
    wave[1:4,0,t[:,None]+offset]=pulse
    wave[1:4,0]+=noise
    wave[4,0]=noise*(np.linalg.norm(wave[1,0])/np.linalg.norm(noise))
    g=rng(d,100*r+6)
    packets=shape(np.stack([np.convolve(g.normal(0,3*sigma,2400),TAPS,'same') for _ in range(2)]),160)
    data=np.array([[place(wave,c,0,packets,k) for k in SHIFTS] for c in range(4)])
    return data,diff


def order():
    return rng(24,91).permutation(768).reshape(24,4,2,4)


def panel(d):
    m=settings(d)
    rows=[scene(d,r,m) for r in range(4)]
    return np.stack([w for w,_ in rows],axis=2),m,max(e for _,e in rows)

