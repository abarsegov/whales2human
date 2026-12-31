"""S131 physical delay streams with fresh S135 acoustic nuisance and noise."""
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s99_source import sha,TAPS,RATE,DEN,shape,place,frames,grid,origin,SHIFTS

def rng(d,k):
    return np.random.default_rng([261231131 if k%100 in (1,7) else 261231135,d,k])


def settings(d,r):
    assert 0<=d<=24 and r in (0,1)
    gen=rng(d,100*r+1)
    code=gen.permutation(np.repeat(np.arange(10),3))
    j=code%5
    edge=np.array([0.,.125,.25,1.,3.,5.])
    mag=edge[j]+gen.random(30)*(edge[j+1]-edge[j])
    assert np.all((mag>edge[j])&(mag<edge[j+1]))
    delays=np.stack([np.where(code<5,-mag,mag),5*rng(d,100*r+7).uniform(-1.,1.,30)])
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
    spec=np.zeros((2,30,513),complex)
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
    wave=np.zeros((4,1,len(noise)))
    wave[1:3,0,t[:,None]+offset]=pulse
    wave[1:3,0]+=noise
    wave[3,0]=noise*(np.linalg.norm(wave[1,0])/np.linalg.norm(noise))
    g=rng(d,100*r+6)
    packets=shape(np.stack([np.convolve(g.normal(0,3*sigma,2400),TAPS,'same') for _ in range(2)]),160)
    data=np.array([[place(wave,c,0,packets,k) for k in SHIFTS] for c in range(3)])
    return data,meta,diff


def order():
    return rng(24,91).permutation(288).reshape(24,3,2,2)


def panel(d):
    a,b=[scene(d,r) for r in range(2)]
    return np.stack([a[0],b[0]],axis=2),[a[1],b[1]],max(a[2],b[2])
