"""S30. A matched one-pulse sign inversion in each constant-polarity control."""
import hashlib
import numpy as np
from scipy import signal

RATE=16000
LENGTH=11*RATE
FIR=signal.firwin(257,[2000,7500],pass_zero=False,window='hamming',fs=RATE,scale=True)
CASES=('Binary','Spread','Plus','Minus','FlipPlus','FlipMinus','Noise')
LEVEL=np.sqrt((.15**2+.15*.85+.85**2)/3)


def rng(i,s):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122730,i,s])))


def latent(i):
    assert 0<=i<=24
    r=rng(i,0)
    first=int(r.integers(640,1920))
    centers=first+np.r_[0,r.integers(1280,2561,200).cumsum()]
    centers=centers[centers<LENGTH-640]
    n=len(centers)
    assert n>40 and np.all((np.diff(centers)>=1280)&(np.diff(centers)<=2560))
    marks=rng(i,4)
    signs=2*marks.integers(0,2,n)-1
    spread=signs*marks.uniform(.15,.85,n)
    assert np.array_equal(np.sign(spread),signs)
    interior=np.flatnonzero((centers>=6*RATE)&(centers<10*RATE))
    index=int(interior[rng(i,5).integers(1,len(interior)-1)])
    plus=np.full(n,LEVEL)
    flip=plus.copy()
    flip[index]=-LEVEL
    return centers,dict(Binary=signs*LEVEL,Spread=spread,Plus=plus,Minus=-plus,FlipPlus=flip,FlipMinus=-flip)


def render(i):
    centers,levels=latent(i)
    g=rng(i,1)
    phases=g.uniform(0,2*np.pi,(len(centers),2))
    gain=g.uniform(.60,.85)
    sigma=.003+.0002*(i%8)
    bg=[signal.convolve(rng(i,s).normal(0,sigma*k,LENGTH),FIR,mode='same')
        for s,k in [(2,1.),(3,1.1)]]
    fingerprint=hashlib.sha256()
    for a in (centers,phases,np.array([gain]),*bg,*levels.values()):
        fingerprint.update(a.tobytes())
    t=np.arange(129,dtype=np.float64)/RATE
    win=np.hanning(129)
    waves={c:np.stack(bg) for c in [*levels,'Noise']}
    maximum=0.
    for j,u in enumerate(centers):
        sl=slice(u-192,u+193)
        assert u-192>=0 and u+193<=LENGTH
        lo=signal.convolve(win*np.cos(2*np.pi*2700*t+phases[j,0]),FIR)
        hi=signal.convolve(win*np.cos(2*np.pi*6800*t+phases[j,1]),FIR)
        lo/=np.linalg.norm(lo)
        hi-=lo*np.dot(hi,lo)
        hi/=np.linalg.norm(hi)
        segment=waves['Noise'][:,sl]
        segment-=(segment@lo)[:,None]*lo+(segment@hi)[:,None]*hi
        expected=np.sum(segment**2,axis=1)+gain**2
        for case,z in levels.items():
            pulse=gain*(np.sqrt((1+z[j])/2)*lo+np.sqrt((1-z[j])/2)*hi)
            waves[case][:,sl]=segment+pulse
            energy=np.sum(waves[case][:,sl]**2,axis=1)
            maximum=max(maximum,float(np.max(abs(energy-expected)/expected)))
    assert maximum<1e-10
    for wave in waves.values():
        assert np.isfinite(wave).all() and np.max(abs(wave))<1
    changed=np.flatnonzero(levels['Plus']!=levels['FlipPlus'])
    assert changed.size==1
    u=centers[changed[0]]
    for key in ('Plus','Minus'):
        x,y=waves[key],waves['Flip'+key]
        assert np.array_equal(x[:,:u-192],y[:,:u-192])
        assert np.array_equal(x[:,u+193:],y[:,u+193:])
        assert np.all(np.max(abs(x[:,u-192:u+193]-y[:,u-192:u+193]),axis=1)>0)
    return waves,fingerprint.hexdigest(),maximum
