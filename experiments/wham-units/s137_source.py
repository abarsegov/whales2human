"""Single-delay intervention in held S135 signals."""
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s99_source import sha,TAPS,RATE,DEN,shape,place,frames,grid,origin,SHIFTS

from s135_source import rng,settings as original
from s137_common import index as order


def position(i):
    assert 0<=i<=36
    d,s=12+i//3,i%3
    return 3+8*s+int(np.random.default_rng([261231137,d,s]).integers(0,8))


def settings(i,r):
    d=12+i//3
    t=position(i)
    out=original(d,r)
    other=original(d,1-r)[0]
    for c in range(2):
        out[0]['delays'][c][t]=other['delays'][c][t]
    return out


def scene(d,r):
    meta,t,norm,sigma,phi=settings(d,r)
    dt=16*np.array(meta['delays'])[:,:,None]*np.array([-1,1,1,-1])
    k=np.arange(-24,25)
    w=np.cos(np.pi*k/48)**2
    spec=np.zeros((2,30,513),complex)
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
    noise=np.convolve(rng(12+d//3,100*r+5).normal(0,sigma,11*RATE),TAPS,'same')
    wave=np.zeros((4,1,len(noise)))
    wave[1:3,0,t[:,None]+offset]=pulse
    wave[1:3,0]+=noise
    g=rng(12+d//3,100*r+6)
    packets=shape(np.stack([np.convolve(g.normal(0,3*sigma,2400),TAPS,'same') for _ in range(2)]),160)
    data=np.array([[place(wave,c,0,packets,k) for k in SHIFTS] for c in range(2)])
    return data,meta,diff


def panel(d):
    a,b=[scene(d,r) for r in range(2)]
    return np.stack([a[0],b[0]],axis=2),[a[1],b[1]],max(a[2],b[2])
