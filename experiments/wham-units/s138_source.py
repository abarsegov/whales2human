"""S138 nested six-point sweeps on a single event in each fresh context."""
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s99_source import sha,TAPS,RATE,DEN,shape,place,frames,grid,origin,SHIFTS

from s138_common import index as order


def rng(d,k):
    return np.random.default_rng([261231138,d,k])


def settings(d,r):
    assert 0<=d<=8 and r in (0,1)
    x=np.array([-9,-3,-1,1,3,9])/16
    target=int(rng(d,100*r+1).integers(3,27))
    delays=np.tile(rng(d,100*r+7).uniform(-5.,5.,30),(18,1))
    delays[:,target]=np.r_[x,x+.75*x/np.sqrt(x*x+(3/16)**2),x+.75*np.sign(x)]
    assert len(set(delays[:,target]))==18
    g=rng(d,100*r+3)
    t=int(g.integers(35000,36501))+np.r_[0,np.cumsum(g.integers(2850,3251,29))]
    norm=g.uniform(.60,.85)
    sigma=g.uniform(.0030,.0044)
    phi=g.uniform(0,2*np.pi,(30,4))
    meta=dict(delays=delays.tolist(),samples=t.tolist(),site=target)
    return meta,t,norm,sigma,phi


def scene(d,r):
    meta,t,norm,sigma,phi=settings(d,r)
    dt=16*np.array(meta['delays'])[:,:,None]*np.array([-1,1,1,-1])
    k=np.arange(-24,25)
    w=np.cos(np.pi*k/48)**2
    spec=np.zeros((18,30,513),complex)
    for j,f in enumerate((192,256,320,384)):
        arg=phi[None,:,j,None]-np.pi/512*dt[:,:,j,None]*k
        spec[:,:,f-24:f+25]=w*np.exp(1j*arg)
    pulse=np.roll(np.fft.irfft(spec,n=1024),512,axis=2)
    offset=np.arange(-512,512)
    pulse*=norm/np.linalg.norm(pulse,axis=2,keepdims=True)
    assert np.max(abs(np.linalg.norm(pulse,axis=2)-norm))<1e-12
    diff=float(np.max(abs(np.diff(abs(np.fft.rfft(pulse)),axis=0))))
    expected=abs(spec)*norm/np.sqrt(2*(abs(spec)**2).sum(axis=-1,keepdims=True)/1024)
    diff=max(diff,float(np.max(abs(abs(np.fft.rfft(pulse))-expected))))
    assert diff<1.e-11 and t.min()>32000 and t.max()<132800-512
    noise=np.convolve(rng(d,100*r+5).normal(0,sigma,11*RATE),TAPS,'same')
    wave=np.tile(noise,(19,1))
    wave[:18,t[:,None]+offset]+=pulse
    wave[-1]*=np.linalg.norm(wave[0])/np.linalg.norm(noise)
    g=rng(d,100*r+6)
    packets=shape(np.stack([np.convolve(g.normal(0,3*sigma,2400),TAPS,'same') for _ in range(2)]),160)
    data=np.zeros((19,2,160000))
    data[:,:,320:2720]=packets[0]
    data[:,:,157120:159520]=packets[1]
    for j,k in enumerate(SHIFTS):
        data[:,j,4800+160*k:108800+160*k]=shape(wave[:,28800:132800].copy(),320)
    assert np.isfinite(data).all() and np.max(abs(data))<1.
    return data,meta,diff


def panel(d):
    a,b=[scene(d,r) for r in range(2)]
    return np.stack([a[0],b[0]],axis=2),[a[1],b[1]],max(a[2],b[2])
