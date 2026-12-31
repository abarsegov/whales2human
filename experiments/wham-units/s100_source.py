"""S100 paired translations and matched interval moments, independent of mark order."""
import sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s80_source import TAPS,RATE,DEN,shape,sha
SHIFTS=(0,3)
OFF=(0,139,279,0,0,0)


def place(wave,c,packets,k):
    assert k in SHIFTS
    x=np.zeros(160000)
    x[320:2720]=packets[0]
    x[157120:159520]=packets[1]
    start=4800+160*k+OFF[c]
    x[start:start+103520]=shape(wave[28800:132320].copy(),320)
    assert np.max(abs(x))<1 and np.isfinite(x).all()
    return x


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
    return np.random.default_rng([261231100,d,s])


def matched(t,rnd):
    base=rnd.integers(3033,3098,15)
    direction=1-2*rnd.integers(0,2,size=14)
    order=rnd.permutation(29)
    out=[]
    for count,width in [(12,139),(3,278)]:
        e=direction*width
        e[count:]=0
        v=np.r_[np.column_stack((base[:-1]+e,base[:-1]-e)).ravel(),base[-1]][order]
        out.append(t[0]+np.r_[0,v.cumsum()])
    a,b=map(np.diff,out)
    assert a.sum()==b.sum() and a@a==b@b
    return out


def settings(d,r):
    assert d in range(25) and r in (0,1)
    delays=rng(d,100*r+7).uniform(-5.,5.,30)
    g=rng(d,100*r+3)
    t=int(g.integers(35000,36501))+np.r_[0,np.cumsum(g.integers(2850,3251,29))]
    times=np.stack((t,t+139,t+279,*matched(t,rng(d,100*r+8))))
    assert np.diff(times,axis=1).min()>2304 and times.min()>32000 and times.max()+1024<=132000
    meta=dict(samples=times.tolist(),delays=delays.tolist())
    return meta,times,g.uniform(.6,.85),g.uniform(.003,.0044)*(1+.1*r),g.uniform(0,2*np.pi,(30,4))


def move(x,old,new):
    def mask(t):
        m=np.zeros(x.shape,bool)
        m[t[:,None]+np.arange(-1152,1152)]=True
        assert m.sum()==2304*len(t)
        return m
    a,b=mask(old),mask(new)
    y=np.empty_like(x)
    y[b]=x[a]
    y[~b]=x[~a]
    return y


def scene(d,r):
    meta,times,norm,sigma,phi=settings(d,r)
    dt=16*np.array(meta['delays'])[:,None]*np.array([-1,1,1,-1])
    k=np.arange(-24,25)
    w=np.cos(np.pi*k/48)**2
    spec=np.zeros((30,513),complex)
    for j,f in enumerate((192,256,320,384)):
        arg=phi[:,j,None]-np.pi/512*dt[:,j,None]*k
        spec[:,f-24:f+25]=w*np.exp(1j*arg)
    pulse=np.roll(np.fft.irfft(spec,n=1024),512,axis=1)
    pulse*=norm/np.linalg.norm(pulse,axis=1,keepdims=True)
    diff=float(np.max(abs(np.diff(abs(np.fft.rfft(pulse)),axis=0))))
    assert diff<1.e-11
    white=rng(d,100*r+5).normal(0,sigma,11*RATE)
    noise=np.convolve(white,TAPS,'same')
    wave=[None]*6
    for c in (0,3,4):
        signal=noise.copy() if c==0 else np.convolve(move(white,times[0],times[c]),TAPS,'same')
        signal[times[c,:,None]+np.arange(-512,512)]+=pulse
        wave[c]=signal
    wave[1]=wave[2]=wave[0]
    wave[5]=noise*(np.linalg.norm(wave[0])/np.linalg.norm(noise))
    g=rng(d,100*r+6)
    packets=shape(np.stack([np.convolve(g.normal(0,3*sigma,2400),TAPS,'same') for _ in range(2)]),160)
    data=np.array([[place(wave[c],c,packets,k) for k in SHIFTS] for c in range(6)])
    for j,k in enumerate(SHIFTS):
        start=4800+160*k
        for c in (1,2):
            assert np.array_equal(data[0,j,start:start+103520],data[c,j,start+OFF[c]:start+OFF[c]+103520])
        region=times[:,:,None]-origin(k)+np.arange(-1024,1024)
        ref=data[0,j,region[0]]
        assert all(np.array_equal(data[c,j,region[c]],ref) for c in range(1,5))
    return data,meta,diff


def order():
    return rng(24,91).permutation(576).reshape(24,6,2,2)


def panel(d):
    a,b=[scene(d,r) for r in range(2)]
    return np.stack([a[0],b[0]],axis=2),[a[1],b[1]],max(a[2],b[2])
