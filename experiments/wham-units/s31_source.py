"""S31. Equal contrast changes embedded in continuously marked pulse trains."""
import hashlib
import numpy as np
from scipy import signal

RATE=16000
LENGTH=11*RATE
FIR=signal.firwin(257,[2000,7500],pass_zero=False,window='hamming',fs=RATE,scale=True)
CASES=('Minus','Plus','Noise','Low','High')


def cases(i):
    return CASES if i>=20 else CASES[:3]


def rng(i,s):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122731,i,s])))


def latent(i):
    assert 0<=i<=44
    r=rng(i,0)
    first=int(r.integers(640,1920))
    centers=first+np.r_[0,r.integers(1280,2561,200).cumsum()]
    centers=centers[centers<LENGTH-640]
    n=len(centers)
    assert n>40 and np.all((np.diff(centers)>=1280)&(np.diff(centers)<=2560))
    marks=rng(i,4)
    base=marks.uniform(-.9,.9,n)
    u=marks.uniform(.20,.28)
    interior=np.flatnonzero((centers>=6*RATE)&(centers<10*RATE))
    index=int(interior[rng(i,5).integers(1,len(interior)-1)])
    levels={}
    for c,k in [('Minus',-1),('Plus',1),('Low',-3),('High',3)]:
        if c in cases(i):
            levels[c]=base.copy()
            levels[c][index]=k*u
    return centers,index,u,levels


def render(i):
    centers,index,u,levels=latent(i)
    n=len(centers)
    sigma=rng(i,8).uniform(.003,.0044)
    fingerprint=hashlib.sha256()
    for a in (centers,*levels.values()):
        fingerprint.update(a.tobytes())
    t=np.arange(129,dtype=np.float64)/RATE
    win=np.hanning(129)
    waves={c:[] for c in cases(i)}
    maximum=0.
    # Order is A, B, R. E is a second crop from A.
    for stream,err,scale in [(1,2,1.),(1,3,1.1),(6,7,1.)]:
        g=rng(i,stream)
        phases=g.uniform(0,2*np.pi,(n,2))
        gain=g.uniform(.60,.85)
        noise=signal.convolve(rng(i,err).normal(0,sigma*scale,LENGTH),FIR,mode='same')
        for a in (phases,np.array([gain]),noise):
            fingerprint.update(a.tobytes())
        y={c:noise.copy() for c in levels}
        for j,p in enumerate(centers):
            sl=slice(p-192,p+193)
            assert p-192>=0 and p+193<=LENGTH
            lo=signal.convolve(win*np.cos(2*np.pi*2700*t+phases[j,0]),FIR)
            hi=signal.convolve(win*np.cos(2*np.pi*6800*t+phases[j,1]),FIR)
            lo/=np.linalg.norm(lo)
            hi-=lo*np.dot(hi,lo)
            hi/=np.linalg.norm(hi)
            segment=noise[sl]
            segment-=np.dot(segment,lo)*lo+np.dot(segment,hi)*hi
            expected=np.dot(segment,segment)+gain**2
            for case,z in levels.items():
                pulse=gain*(np.sqrt((1+z[j])/2)*lo+np.sqrt((1-z[j])/2)*hi)
                y[case][sl]=segment+pulse
                a=y[case][sl]
                maximum=max(maximum,float(abs(np.dot(a,a)-expected)/expected))
        off=centers[index]
        for c,x in y.items():
            if c!='Minus':
                assert np.array_equal(x[:off-192],y['Minus'][:off-192])
                assert np.array_equal(x[off+193:],y['Minus'][off+193:])
                assert np.max(abs(x[off-192:off+193]-y['Minus'][off-192:off+193]))>0
            waves[c].append(x)
        waves['Noise'].append(noise)
    assert maximum<1e-10
    for wave in waves.values():
        assert np.isfinite(wave).all() and np.max(np.abs(wave))<1
    return waves,fingerprint.hexdigest(),maximum
