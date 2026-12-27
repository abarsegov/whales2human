"""S49. Move the fifth pulse with or without preceding and following pulses."""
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
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122749,i,k])))


STATES=('Train','Prefix','Pair','Solo')


def positions(d):
    terminal=49920+24000*np.arange(5)+rng(d,0).integers(-640,641,5)
    shifts=rng(d,1).integers(320,641,(5,2))*(rng(d,9).integers(0,2,(5,2))*2-1)
    schedule=np.broadcast_to(terminal[:,None]-np.arange(5,-1,-1)*1920,(8,5,6)).copy()
    for j in range(8):
        schedule[j,:,1]+=shifts[:,0]
        schedule[j,:,4]+=shifts[:,1]*(1-2*(j&1))
        if j//2 in (1,3):
            schedule[j,:,-1]=-1
        if j>=4:
            schedule[j,:,:4]=-1
        real=schedule[j][schedule[j]>=0]
        assert real.min()>32000+192 and real.max()<160000-192
        assert len(real)==(30,25,10,5)[j//2] and np.min(np.diff(np.sort(real)))>=1280
    assert np.array_equal(np.sort(np.diff(schedule[0])),np.sort(np.diff(schedule[1])))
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
    clean=np.zeros((8,LENGTH))
    for j in range(8):
        for i,q in np.ndindex(5,6):
            c=locations[j,i,q]
            if c>=0:
                clean[j,c-192:c+193]=pulse[i,q]
    assert abs(np.sum(clean**2,axis=1)-np.repeat([30,25,10,5],2)*gain**2).max()<1e-10
    move=clean[7]-clean[6]
    assert all(np.array_equal(clean[j+1]-clean[j],move) for j in (0,2,4))
    # Matched removes three noise cross-terms shared by all eight versions.
    edits=np.stack([move,clean[2]-clean[6],clean[4]-clean[6]])
    assert np.max(np.count_nonzero(edits,axis=0))==1
    common=noise.copy()
    for x in edits:
        norm=x@x
        assert norm>1.
        common-=(common@x/norm)[:,None]*x
    assert abs(common@edits.T).max()<1e-12
    waves=clean[None,:,None,:]+np.stack((common,noise))[:,None,:,:]
    assert waves.shape==(2,8,2,LENGTH) and np.isfinite(waves).all()
    assert np.max(abs(waves))<1.
    assert abs((waves[:,1::2]-waves[:,0::2])-move).max()<1e-14
    assert abs((waves[:,:,0]-waves[:,:,1])-(waves[:,:1,0]-waves[:,:1,1])).max()<1e-14
    spans=[]
    for v in range(2):
        for p in range(2):
            measured=np.array([np.sum(crop(w,v)**2) for w in waves[p,:,v]])
            adjusted=measured.copy()
            adjusted+=np.repeat([0,5,20,25],2)*gain**2
            spans.append(float(np.ptp(adjusted)/adjusted.mean()))
    assert max(spans[::2])<1e-10
    return waves,centers,dict(pulse=energy,matched=max(spans[::2]),raw=max(spans[1::2]),omitted_energy=(np.array([0,5,20,25])*gain**2).tolist())


def crop(x,b):
    start=RATE-b*ADVANCE
    part=x[start:start+CUT].copy()
    assert len(part)==CUT
    return part
