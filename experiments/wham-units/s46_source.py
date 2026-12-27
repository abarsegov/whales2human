"""S46. Matched insertions after short trains with varying intervals."""
import numpy as np
from scipy import signal
RATE=16000
LENGTH=11*RATE
ADVANCE=7000
CUT=10*RATE
CONTEXTS=('Solo','Fast','Base','Slow','Irregular')
FIR=signal.firwin(257,[2000,7500],pass_zero=False,window='hamming',fs=RATE,scale=True)


def rng(i,k):
    assert 0<=i<=24
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122746,i,k])))


def positions(d):
    centers=49920+24000*np.arange(5)+rng(d,0).integers(-1920,1921,5)
    gaps=rng(d,1).integers(1280,2561,(5,5))
    locations=[centers[:,None]]
    for step in [1120,1920,2800,gaps]:
        accum=np.cumsum(np.broadcast_to(step,(5,5)),axis=1)
        positions=centers[:,None]-np.column_stack((accum[:,::-1],np.zeros(5,dtype=np.int64)))
        assert np.min(positions)>32000+192 and np.max(positions)<160000-192
        assert np.min(np.diff(positions.ravel()))>=1120
        assert np.min(positions[1:,0]-centers[:-1])>5600
        locations.append(positions)
    return centers,locations


def render(d):
    centers,locations=positions(d)
    z=(rng(d,2).integers(0,2,(5,6))*2-1)*rng(d,3).uniform(0,.9,(5,6))
    phase=rng(d,4).uniform(0,2*np.pi,(5,6,2))
    gain=float(rng(d,5).uniform(.60,.85))
    sigma=float(rng(d,6).uniform(.003,.0044))
    noise=np.stack([signal.convolve(rng(d,k+7).normal(0,sigma*scale,LENGTH),FIR,mode='same')
                    for k,scale in enumerate((1.1,1.))])
    win=np.hanning(129)
    t=np.arange(129,dtype=np.float64)/RATE
    pulse=np.empty((5,6,385))
    for i,q in np.ndindex(5,6):
        lo=signal.convolve(win*np.cos(2*np.pi*2700*t+phase[i,q,0]),FIR)
        hi=signal.convolve(win*np.cos(2*np.pi*6800*t+phase[i,q,1]),FIR)
        lo/=np.linalg.norm(lo)
        hi-=lo*np.dot(hi,lo)
        hi/=np.linalg.norm(hi)
        pulse[i,q]=gain*(np.sqrt((1+z[i,q])/2)*lo+np.sqrt((1-z[i,q])/2)*hi)
    energy=float(abs(np.sum(pulse**2,axis=-1)-gain**2).max())
    assert energy<1.e-12
    terminal=np.zeros(LENGTH)
    for i,center in enumerate(centers):
        terminal[center-192:center+193]=pulse[i,-1]
    waves=np.empty((5,2,2,LENGTH))
    for c,loc in enumerate(locations):
        prefix=np.zeros(LENGTH)
        for i,row in enumerate(loc):
            for q,center in enumerate(row[:-1]):
                prefix[center-192:center+193]=pulse[i,q]
        assert not np.any(prefix*terminal)
        assert abs(prefix@prefix-gain**2*(0 if c==0 else 25))<1.e-10
        waves[c,0]=noise+prefix
        waves[c,1]=waves[c,0]+terminal
    delta=waves[:,1]-waves[:,0]
    assert np.array_equal(delta,np.broadcast_to(delta[0],delta.shape))
    assert abs(delta-terminal).max()<1.e-14 and np.array_equal(waves[0,0],noise)
    assert np.isfinite(waves).all() and abs(waves).max()<1.
    return waves,centers,energy


def crop(x,b):
    start=RATE-b*ADVANCE
    part=x[start:start+CUT].copy()
    assert len(part)==CUT
    return part
