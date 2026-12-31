"""S102 stationary delays with discrete and smooth temporal dependence. This module is kept out of blind feature extraction."""
import sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from scipy.special import erf
from scipy.integrate import quad
from s80_source import TAPS,RATE,DEN,shape,sha,code,INDEX
SHIFTS=(0,64,128,192)
RHO=-2*np.sin(np.pi/10)
J=quad(lambda x:x*np.tanh(40*x),0,1,epsabs=1e-14,epsrel=1e-13)[0]
A,B=np.linalg.solve([[np.log(np.cosh(40.))/40,.5],[J,1/3]],[1.,.5])
assert -1.<B<0<A<1.1 and .8*max(A,-B)**2<1.


def f(x):
    return A*np.tanh(40*x)+B*x


def place(wave,c,v,packets,k):
    assert k in SHIFTS and c in range(5)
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
    return np.random.default_rng([261231102,d,s])


def settings(d,r):
    assert 0<=d<=24 and r in (0,1)
    ga,gc,gs,gi=(rng(d,100*r+k) for k in (1,2,4,7))
    flips=np.where(ga.random(30)<np.r_[.5,np.full(29,.9)],-1.,1.)
    binary=np.cumprod(flips)*ga.random(30)
    z=gc.normal(size=30)
    for i in range(1,30):
        z[i]=RHO*z[i-1]+np.sqrt(1-RHO**2)*z[i]
    continuous=erf(z/np.sqrt(2.))
    smooth=[gs.uniform(-1.,1.)]
    while len(smooth)<30:
        v=gs.uniform(-1.,1.)
        if 2*gs.random()<=1-.8*f(smooth[-1])*f(v):
            smooth.append(v)
    iid=gi.uniform(-1.,1.,30)
    delays=5.*np.array([binary,continuous,smooth,iid])
    meta=dict(delays=delays.tolist())
    g=rng(d,100*r+3)
    t=int(g.integers(35000,36501))+np.r_[0,np.cumsum(g.integers(2850,3251,29))]
    norm=g.uniform(.60,.85)
    sigma=g.uniform(.0030,.0044)*(1+.1*r)
    phi=g.uniform(0,2*np.pi,(30,4))
    meta['samples']=t.tolist()
    return meta,t,norm,sigma,phi


def scene(d,r):
    meta,t,norm,sigma,phi=settings(d,r)
    dt=16*np.array(meta['delays'])[:,:,None]*np.array([-1,1,1,-1])
    k=np.arange(-24,25)
    w=np.cos(np.pi*k/48)**2
    spec=np.zeros((4,30,513),complex)
    for j,f in enumerate((192,256,320,384)):
        arg=phi[None,:,j,None]-np.pi/512*dt[:,:,j,None]*k
        spec[:,:,f-24:f+25]=w*np.exp(1j*arg)
    pulse=np.roll(np.fft.irfft(spec,n=1024),512,axis=2)
    offset=np.arange(-512,512)
    pulse*=norm/np.linalg.norm(pulse,axis=2,keepdims=True)
    assert np.max(abs(np.linalg.norm(pulse,axis=2)-norm))<1e-12
    diff=float(np.max(abs(np.diff(abs(np.fft.rfft(pulse)),axis=0))))
    assert diff<1.e-11 and t.min()>32000 and t.max()<132800-512
    noise=np.convolve(rng(d,100*r+5).normal(0,sigma,11*RATE),TAPS,'same')
    wave=np.zeros((6,1,len(noise)))
    wave[1:5,0,t[:,None]+offset]=pulse
    wave[1:5,0]+=noise
    wave[5,0]=noise*(np.linalg.norm(wave[1,0])/np.linalg.norm(noise))
    g=rng(d,100*r+6)
    packets=shape(np.stack([np.convolve(g.normal(0,3*sigma,2400),TAPS,'same') for _ in range(2)]),160)
    data=np.array([[place(wave,c,0,packets,k) for k in SHIFTS] for c in range(5)])
    return data,meta,diff


def order():
    return rng(24,91).permutation(960).reshape(24,5,4,2)


def panel(d):
    a,b=[scene(d,r) for r in range(2)]
    return np.stack([a[0],b[0]],axis=2),[a[1],b[1]],max(a[2],b[2])
