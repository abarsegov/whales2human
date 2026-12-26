"""S34. Positive pairs and uniform transition-matched rearrangements."""
import hashlib
import numpy as np
from scipy import signal,special

RATE=16000
LENGTH=11*RATE
FIR=signal.firwin(257,[2000,7500],pass_zero=False,window='hamming',fs=RATE,scale=True)
CASES=('Binary','Exact','Pair','Broad','Coin','IID','Drift','Noise','Reorder')
VIEWS=('A','B','E','F')


def rng(i,s):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122734,i,s])))


def rearrange(signs,g):
    changes=int(np.count_nonzero(np.diff(signs)))
    nr=changes+1
    run_signs=signs[0]*(-1)**np.arange(nr)
    sizes=np.zeros(nr,dtype=np.int64)
    for s in (1,-1):
        count=int((signs==s).sum())
        use=run_signs==s
        m=int(use.sum())
        if not m:
            assert count==0
            continue
        cuts=np.sort(g.choice(np.arange(1,count),size=m-1,replace=False))
        sizes[use]=np.diff(np.r_[0,cuts,count])
    z=np.repeat(run_signs,sizes)
    assert len(z)==len(signs) and z[0]==signs[0] and z[-1]==signs[-1]
    assert np.sum(z)==np.sum(signs)
    for a in (-1,1):
        for b in (-1,1):
            def count(t):
                return np.sum((t[:-1]==a)&(t[1:]==b))
            assert count(z)==count(signs)
    return z


def latent(i):
    assert 0<=i<=24
    r=rng(i,0)
    first=int(r.integers(640,1920))
    centers=first+np.r_[0,r.integers(1280,2561,200).cumsum()]
    centers=centers[centers<LENGTH-640]
    n=len(centers)
    assert 40<n<=137 and np.all((np.diff(centers)>=1280)&(np.diff(centers)<=2560))
    marks=rng(i,4)
    fair=marks.integers(0,2,n)*2-1
    mag=marks.uniform(0,.9,n)
    assert np.min(mag)>0
    params=rng(i,5)
    offset=int(params.integers(3))
    q=int(2*params.integers(2)-1)
    starts=np.arange(offset,n-2,3)
    assert len(starts)<=45
    signs=fair.copy()
    signs[starts+2]=signs[starts]*signs[starts+1]*q
    c=.9/np.sqrt(3)
    levels=dict(Binary=c*signs,Exact=mag*signs)
    u=rng(i,6).uniform(size=len(starts))
    for case,tau in [('Broad',.30)]:
        prob=(1-np.tanh(mag[starts[:,None]+np.arange(3)]/tau).prod(1))/2
        variant=signs.copy()
        variant[starts[u<prob]+2]*=-1
        levels[case]=variant*mag
    pair_starts=np.arange(int(rng(i,9).integers(2)),n-1,2)
    pairs=fair.copy()
    pairs[pair_starts+1]=pairs[pair_starts]
    inside=(centers>=32000)&(centers<160000)
    shuffled=pairs.copy()
    shuffled[inside]=rearrange(pairs[inside],rng(i,10))
    levels.update(Pair=c*pairs,Reorder=c*shuffled)
    eps=rng(i,7).standard_normal(n)
    z=eps.copy()
    for j in range(1,n):
        z[j]=.85*z[j-1]+np.sqrt(1-.85**2)*eps[j]
    levels.update(Coin=c*fair,IID=fair*mag,Drift=.9*(2*special.ndtr(z)-1))
    assert np.all(np.prod(signs[starts[:,None]+np.arange(3)],1)==q)
    return centers,starts,pair_starts,q,levels


def render(i):
    centers,starts,pair_starts,q,levels=latent(i)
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
