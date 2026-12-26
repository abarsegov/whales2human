"""S36. Paired contrast schedules with exact matched first and second moments."""
import hashlib
import numpy as np
from scipy import signal,special

RATE=16000
LENGTH=11*RATE
FIR=signal.firwin(257,[2000,7500],pass_zero=False,window='hamming',fs=RATE,scale=True)
CASES=('Binary','M0','M1','M2','R0','R1','R2','Drift','Wave','Noise')
VIEWS=('A','B','E','F')


def rng(i,s):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122736,i,s])))


def latent(i):
    assert 0<=i<=24
    r=rng(i,0)
    first=int(r.integers(640,1920))
    centers=first+np.r_[0,r.integers(1280,2561,200).cumsum()]
    centers=centers[centers<LENGTH-640]
    n=len(centers)
    assert 40<n<=137 and np.all((np.diff(centers)>=1280)&(np.diff(centers)<=2560))
    fair=rng(i,4).integers(0,2,n)*2-1
    params=rng(i,5)
    offset=int(params.integers(3))
    q=int(2*params.integers(2)-1)
    starts=np.arange(offset,n-2,3)
    signs=fair.copy()
    signs[starts+2]=signs[starts]*signs[starts+1]*q
    assert np.all(np.prod(signs[starts[:,None]+np.arange(3)],1)==q)
    c=.9/np.sqrt(3)
    levels=dict(Binary=c*signs)
    inside=np.flatnonzero((centers>=32000)&(centers<160000))
    count=len(inside)//10
    blocks=rng(i,9).permutation(inside)[:count*10].reshape(count,10)
    weak=rng(i,10).uniform(.10,.14,count)
    assert count>=4
    for j in range(3):
        mu=(4.8-j*weak)/(10-j)
        var=(2.7-j*weak**2)/(10-j)-mu**2
        assert np.all(var>0)
        middle=mu-np.sqrt(3*var/(7-j))
        high=mu+np.sqrt((7-j)*var/3)
        m=np.full(n,c)
        m[blocks[:,:j]]=weak[:,None]
        m[blocks[:,j:7]]=middle[:,None]
        m[blocks[:,7:]]=high[:,None]
        assert np.all((middle>=.30)&(middle<high)&(high<=.90))
        assert np.max(abs(m[blocks].mean(1)-.48))<1e-12
        assert np.max(abs((m[blocks]**2).mean(1)-.27))<1e-12
        assert abs(np.mean(m[inside]**2)-.27)<1e-12 and np.sum(m<.30)==j*count
        assert abs(np.mean(m[inside])-np.mean(abs(levels.get('M0',m)[inside])))<1e-12
        levels['M'+str(j)]=m*signs
        levels['R'+str(j)]=m*fair
    eps=rng(i,7).standard_normal(n)
    z=eps.copy()
    for k in range(1,n):
        z[k]=.85*z[k-1]+np.sqrt(1-.85**2)*eps[k]
    r=rng(i,11)
    initial=r.uniform(0,2*np.pi)
    phase=initial+np.r_[0.,np.cumsum(2*np.pi/3+.14*r.standard_normal(n-1))]
    levels.update(Drift=.9*(2*special.ndtr(z)-1),Wave=.9*np.sin(phase))
    assert set(levels)==set(CASES)-{'Noise'} and all(np.min(abs(x))>0 for x in levels.values())
    return centers,starts,q,levels


def render(i):
    centers,starts,q,levels=latent(i)
    n=len(centers)
    sigma=rng(i,8).uniform(.003,.0044)
    fingerprint=hashlib.sha256()
    for a in (centers,*levels.values()):
        fingerprint.update(a.tobytes())
    t=np.arange(129,dtype=np.float64)/RATE
    win=np.hanning(129)
    waves={c:[] for c in CASES}
    maximum=0.
    # E and F are second crops of A and B.
    for stream,err,scale in [(1,2,1.),(1,3,1.1)]:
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
        for c,x in y.items():
            waves[c].append(x)
        waves['Noise'].append(noise)
    assert maximum<1e-10
    for wave in waves.values():
        assert np.isfinite(wave).all() and np.max(np.abs(wave))<1
    return waves,fingerprint.hexdigest(),maximum
