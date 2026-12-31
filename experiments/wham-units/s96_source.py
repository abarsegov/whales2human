"""S96 coupled hard and continuous delays. This module is kept out of blind feature extraction."""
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

def rng(d,s):
    return np.random.default_rng([26123196,d,s])


def settings(d,r):
    assert 0<=d<=24 and r in (0,1)
    g=rng(d,100*r+1)
    sign=g.integers(0,2,30)*2-1
    z=sign*g.uniform(4.,5.,30)
    mask=g.random(30)<.05
    rare=np.where(mask,g.uniform(-4.,4.,30),z)
    dense=g.uniform(-5.,5.,30)
    delays=np.stack((z,rare,dense))
    meta=dict(delays=delays.tolist(),bridge=mask.tolist())
    g=rng(d,100*r+3)
    t=int(g.integers(35000,36501))+np.r_[0,np.cumsum(g.integers(2850,3251,29))]
    norm=g.uniform(.60,.85)
    sigma=g.uniform(.0030,.0044)*(1+.1*r)
    phi=g.uniform(0,2*np.pi,(30,4))
    meta['samples']=t.tolist()
    return meta,t,norm,sigma,phi


def scene(d,r):
    meta,t,norm,sigma,phi=settings(d,r)
    sel=np.array(meta['bridge'])
    dt=16*np.array(meta['delays'])[:,:,None]*np.array([-1,1,1,-1])
    k=np.arange(-24,25)
    w=np.cos(np.pi*k/48)**2
    spec=np.zeros((3,30,513),complex)
    for j,f in enumerate((192,256,320,384)):
        arg=phi[None,:,j,None]-np.pi/512*dt[:,:,j,None]*k
        spec[:,:,f-24:f+25]=w*np.exp(1j*arg)
    pulse=np.roll(np.fft.irfft(spec,n=1024),512,axis=2)
    offset=np.arange(-512,512)
    pulse*=norm/np.linalg.norm(pulse,axis=2,keepdims=True)
    assert np.max(abs(np.linalg.norm(pulse,axis=2)-norm))<1e-12
    assert np.array_equal(pulse[0,~sel],pulse[1,~sel])
    assert np.all(np.linalg.norm((pulse[0]-pulse[1])[sel],axis=1)>1.e-8)
    diff=float(np.max(abs(np.diff(abs(np.fft.rfft(pulse)),axis=0))))
    assert diff<1.e-11 and t.min()>32000 and t.max()<132800-512
    noise=np.convolve(rng(d,100*r+5).normal(0,sigma,11*RATE),TAPS,'same')
    wave=np.zeros((5,1,len(noise)))
    wave[1:4,0,t[:,None]+offset]=pulse
    wave[1:4,0]+=noise
    wave[4,0]=noise*(np.linalg.norm(wave[1,0])/np.linalg.norm(noise))
    g=rng(d,100*r+6)
    packets=shape(np.stack([np.convolve(g.normal(0,3*sigma,2400),TAPS,'same') for _ in range(2)]),160)
    data=np.array([[place(wave,c,0,packets,k) for k in SHIFTS] for c in range(4)])
    return data,meta,diff


def order():
    return rng(24,91).permutation(384).reshape(24,4,2,2)


def panel(d):
    a,b=[scene(d,r) for r in range(2)]
    return np.stack([a[0],b[0]],axis=2),[a[1],b[1]],max(a[2],b[2])
