"""S47. Two crossed interval reversals at constant duration and energy."""
import numpy as np
from scipy import signal
RATE=16000
LENGTH=11*RATE
ADVANCE=7000
CUT=10*RATE
POLICIES=('Matched','Raw')
FIR=signal.firwin(257,[2000,7500],pass_zero=False,window='hamming',fs=RATE,scale=True)


def rng(i,k):
    assert 0<=i<=24
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122747,i,k])))


def positions(d):
    terminal=49920+24000*np.arange(5)+rng(d,0).integers(-1920,1921,5)
    shifts=rng(d,1).integers(320,641,(5,2))*(rng(d,9).integers(0,2,(5,2))*2-1)
    loc=terminal[:,None]-np.arange(5,-1,-1)*1920
    schedule=np.broadcast_to(loc,(4,5,6)).copy()
    for j in range(4):
        schedule[j,:,1]+=shifts[:,0]*(1-2*(j>>1))
        schedule[j,:,4]+=shifts[:,1]*(1-2*(j&1))
    gaps=np.diff(schedule,axis=2)
    assert np.all(gaps>=1280) and np.all(gaps<=2560)
    assert np.all(np.sort(gaps,axis=2)==np.sort(gaps[0],axis=1))
    assert np.all(gaps.sum(2)==9600)
    assert np.all(schedule[:,:,-1]==terminal) and schedule.min()>32192 and schedule.max()<159808
    return terminal,schedule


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
    clean=np.zeros((4,LENGTH))
    for j in range(4):
        for i,q in np.ndindex(5,6):
            c=locations[j,i,q]
            clean[j,c-192:c+193]=pulse[i,q]
    assert np.max(abs(np.sum(clean**2,axis=1)-30*gain**2))<1e-10
    far=clean[2]-clean[0]
    near=clean[1]-clean[0]
    assert np.array_equal(far,clean[3]-clean[1]) and np.array_equal(near,clean[3]-clean[2])
    assert not np.any(far*near)
    # Remove only the cross terms with each edit, globally, per receiver.
    common=noise.copy()
    for move in (far,near):
        norm=move@move
        assert norm>1.
        common-=(common@move/norm)[:,None]*move
    assert max(abs(common@far).max(),abs(common@near).max())<1.e-12
    waves=clean[None,:,None,:]+np.stack((common,noise))[:,None,:,:]
    assert waves.shape==(2,4,2,LENGTH)
    assert abs((waves[:,:,0]-waves[:,:,1])-(waves[:,:1,0]-waves[:,:1,1])).max()<1e-14
    assert abs((waves[:,2]-waves[:,0])-far).max()<1e-14
    assert abs((waves[:,1]-waves[:,0])-near).max()<1e-14
    assert np.isfinite(waves).all() and abs(waves).max()<1.
    spans=[]
    for v in range(2):
        for p in range(2):
            measured=np.array([np.sum(crop(w,v)**2) for w in waves[p,:,v]])
            spans.append(float(np.ptp(measured)/measured.mean()))
    assert max(spans[::2])<1e-10
    return waves,centers,dict(pulse=energy,matched=max(spans[::2]),raw=max(spans[1::2]))


def crop(x,b):
    start=RATE-b*ADVANCE
    part=x[start:start+CUT].copy()
    assert len(part)==CUT
    return part
