"""S45. Fully crossed schedules, contrasts and phases. No groups."""
import numpy as np
from scipy import signal
RATE=16000
LENGTH=11*RATE
ADVANCE=7000
CUT=10*RATE
N=144
FIR=signal.firwin(257,[2000,7500],pass_zero=False,window='hamming',fs=RATE,scale=True)


def rng(i,k):
    assert 0<=i<=24
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122745,i,k])))


def factors(i):
    times=[]
    for k in (0,1):
        g=rng(i,k)
        start=int(g.integers(640,1920))
        gaps=g.integers(1280,2561,N-1)
        times.append(start+np.r_[0,gaps.cumsum()])
    contrast=np.stack([(2*rng(i,k+2).integers(0,2,N)-1)*rng(i,k+4).uniform(0,.9,N) for k in range(2)])
    phases=np.stack([rng(i,k+6).uniform(0,2*np.pi,(N,2)) for k in range(2)])
    gain=float(rng(i,8).uniform(.60,.85))
    sigma=float(rng(i,9).uniform(.003,.0044))
    noise=np.stack([signal.convolve(rng(i,k+10).normal(0,sigma*scale,LENGTH),FIR,mode='same')
                    for k,scale in enumerate((1.1,1.))])
    return np.stack(times),contrast,phases,gain,noise


def render(i):
    times,contrast,phase,gain,noise=factors(i)
    assert np.all(times[:,-1]>LENGTH+193) and np.all(np.diff(times)>=1280)
    assert all(not np.array_equal(x[0],x[1]) for x in (times,contrast,phase,noise))
    assert np.max(abs(contrast))<.9 and np.min(abs(contrast))>0.
    # Orthogonal two-carrier basis centered on a common pulse support.
    win=np.hanning(129)
    t=np.arange(129,dtype=np.float64)/RATE
    pulse=np.zeros((2,2,N,385))
    for p in range(2):
        for n in range(N):
            lo=signal.convolve(win*np.cos(2*np.pi*2700*t+phase[p,n,0]),FIR)
            hi=signal.convolve(win*np.cos(2*np.pi*6800*t+phase[p,n,1]),FIR)
            lo/=np.linalg.norm(lo)
            hi-=lo*np.dot(hi,lo)
            hi/=np.linalg.norm(hi)
            for c in range(2):
                z=contrast[c,n]
                pulse[c,p,n]=gain*(np.sqrt((1+z)/2)*lo+np.sqrt((1-z)/2)*hi)
    err=float(abs(np.sum(pulse**2,axis=-1)-gain**2).max())
    assert err<1e-12
    clean=np.zeros((9,LENGTH))
    for j in range(8):
        t,c,p=j>>2,(j>>1)&1,j&1
        for n,center in enumerate(times[t]):
            if center-192>=LENGTH:
                break
            left=center-192
            size=min(385,LENGTH-left)
            clean[j,left:left+size]=pulse[c,p,n,:size]
    waves=clean[:,None,:]+noise
    assert waves.shape==(9,2,LENGTH) and np.isfinite(waves).all() and abs(waves).max()<1.
    assert np.array_equal(waves[8],noise) and abs((waves[:,0]-waves[:,1])-(noise[0]-noise[1])).max()<1e-14
    return waves,err


def crop(x,b):
    start=RATE-b*ADVANCE
    part=x[start:start+CUT].copy()
    assert len(part)==CUT
    return part
