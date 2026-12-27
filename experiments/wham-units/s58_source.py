"""S58 paired sub-frame movement panel. Only the collector and post-prediction replay import this."""
from pathlib import Path
import hashlib
import numpy as np
from scipy import signal
ROOT=Path(__file__).resolve().parent
RATE=16000
DEN=88200
CASES=('ShortX','ShortY','LongX','LongY','Noise')
VIEWS=('A','B','E','F')
ARMS=('H','A')
TAPS=signal.firwin(257,[2000,7500],pass_zero=False,window='hamming',fs=RATE,scale=True)
MAP='4f413341b43879df1fc0b3ac7aa290ec13469824272d14e2fc4acd5871e4c421'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def code(p):
    return hashlib.sha256(p.read_text('utf8').encode()).hexdigest()


def rng(d,k):
    assert 0<=d<=24
    return np.random.default_rng(np.random.SeedSequence([26122758,d,k]))


def schedule(d):
    r=rng(d,0)
    start=int(r.integers(35000,36501))
    ticks=start+np.r_[0,np.cumsum(r.integers(3000,4001,29))]
    signs=rng(d,1).permutation(np.repeat([-1,1],15))
    x=ticks-32*signs
    y=ticks+32*signs
    assert np.min(x)>32000+256 and np.max(y)<160000-256
    return np.stack([x,y,x,y])


def render(d):
    times=schedule(d)
    pars=rng(d,5)
    norm=pars.uniform(.60,.85)
    sigma=pars.uniform(.003,.0044)
    z=pars.uniform(-.8,.8,30)
    phases=pars.uniform(0,2*np.pi,(2,30,2))
    clean=np.zeros((4,2,RATE*11))
    for f,(length,carriers) in enumerate(((129,(2700,6800)),(257,(3200,6100)))):
        half=(length+len(TAPS)-2)//2
        t=np.arange(length)/RATE
        win=np.hanning(length)
        for j in range(30):
            a,b=[np.convolve(win*np.cos(2*np.pi*hz*t+p),TAPS)
                 for p,hz in zip(phases[f,j],carriers)]
            a/=np.linalg.norm(a)
            b-=a*(a@b)
            b/=np.linalg.norm(b)
            for v,(lo,hi) in enumerate(((1.,1.),(.8,1.2))):
                u=lo*np.sqrt(1+z[j])*a+hi*np.sqrt(1-z[j])*b
                u*=norm/np.linalg.norm(u)
                for c in (2*f,2*f+1):
                    k=times[c,j]
                    clean[c,v,k-half:k+half+1]=u
    assert abs(np.sum(clean**2,axis=2)-30*norm**2).max()<1e-10
    noise=np.stack([np.convolve(rng(d,6+i).normal(0,sigma*w,11*RATE),TAPS,'same')
                    for i,w in enumerate((1.,1.1))])
    wave=clean+noise
    equal=noise*(np.linalg.norm(wave[0],axis=1)/np.linalg.norm(noise,axis=1))[:,None]
    assert abs(np.sum(equal**2-wave[0]**2,axis=1)).max()<1e-10
    wave=np.concatenate((wave,equal[None]),axis=0)
    assert np.isfinite(wave).all() and np.max(abs(wave))<1.
    truth=[dict(samples=v.tolist()) for v in times]+[dict(samples=[])]
    return wave,truth


def crop(wave,c,v):
    origin=16000-7000*(v//2)
    return wave[c,v%2,origin:origin+160000].copy()


if __name__=='__main__':
    # Engineering only. Study draws are reserved for the collector.
    a,info=render(24)
    assert len({crop(a,c,v).tobytes() for c,v in np.ndindex(5,4)})==20
    print('PASS engineering schedule and waveform energy')
