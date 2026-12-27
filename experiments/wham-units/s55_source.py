"""S55 synthetic timing panel. Only the collector and post-prediction replay import this."""
from pathlib import Path
import hashlib
import numpy as np
from scipy import signal
ROOT=Path(__file__).resolve().parent
RATE=16000
DEN=88200
CASES=('Binary','PhaseBits','Uniform','Oscillator','Permuted','OffGrid','Shuffle','Noise')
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
    return np.random.default_rng(np.random.SeedSequence([26122755,d,k]))


def schedule(d):
    t=rng(d,0)
    total=int(t.integers(436,480))*16
    left,right=map(int,t.integers(0,2,2))
    extra=t.integers(140,321,2)*16
    start=int(t.integers(34400,38401))
    def scale(u):
        return u*(.14/np.sqrt(np.mean(u*u)))
    def rounded(u):
        assert np.max(abs(u))<.30
        return np.rint(total*(.5+u)).astype(np.int64)
    a=rng(d,1)
    signs=a.permutation(np.repeat([-1,1],7))
    two=scale(.14*signs+a.uniform(-.01,.01,14))
    b=rng(d,2)
    uniform=scale(b.permutation((np.arange(14)+b.random(14))/7-1))
    g=rng(d,3)
    h=int(g.integers(2,6))
    phase=float(g.random())
    off=h+float(g.choice([-.37,.37]))
    def smooth(freq):
        x=np.sin(2*np.pi*(freq*np.arange(14)/14+phase))
        return scale(np.tanh(4*x))
    osc=rounded(smooth(h))
    bits=2*(osc>=total//2).astype(np.int64)-1
    discrete=scale(.14*bits+rng(d,8).uniform(-.01,.01,14))
    shuffled=osc.copy()
    fallback=[]
    rnd=rng(d,9)
    for sign in (-1,1):
        ix=np.flatnonzero(bits==sign)
        assert len(ix)>=4
        shuffled[ix]=rnd.permutation(osc[ix])
    if np.array_equal(osc,shuffled):
        for sign in (-1,1):
            ix=np.flatnonzero(bits==sign)
            if np.ptp(osc[ix]):
                shuffled[ix]=np.roll(osc[ix],1)
                fallback.append('Permuted')
                break
    positions=np.stack([rounded(two),rounded(discrete),rounded(uniform),osc,shuffled,rounded(smooth(off))])
    gaps=np.stack([positions,total-positions],-1).reshape(6,28)
    seq=rng(d,4).permutation(gaps[0])
    if np.array_equal(seq,gaps[0]):
        seq=np.roll(seq,1)
        fallback.append('Shuffle')
    gaps=np.vstack((gaps,seq))
    assert np.array_equal(np.sort(seq),np.sort(gaps[0])) and not np.array_equal(seq,gaps[0])
    assert np.array_equal(np.sort(osc),np.sort(shuffled)) and not np.array_equal(osc,shuffled)
    assert np.all((positions[[1,3,4]]>=total//2)==(bits>0))
    assert np.array_equal(positions[0]>=total//2,signs>0)
    if left:
        gaps=np.column_stack((np.full(7,extra[0]),gaps))
    if right:
        gaps=np.column_stack((gaps,np.full(7,extra[1])))
    ticks=start+np.column_stack([np.zeros(7,np.int64),np.cumsum(gaps,axis=1)])
    assert np.all(ticks[:6,left:left+29:2]==ticks[0,left:left+29:2])
    assert len(set(ticks[:,-1]))==1 and ticks.min()>32000+192 and ticks.max()<160000-192
    assert np.min(np.diff(ticks,axis=1))>1120
    return ticks,left,((positions[:2]>=total//2).astype(int)).tolist(),fallback


def render(d):
    times,left,labels,fallback=schedule(d)
    n=times.shape[1]
    pars=rng(d,5)
    norm=pars.uniform(.60,.85)
    sigma=pars.uniform(.003,.0044)
    z=pars.uniform(-.8,.8,n)
    phases=pars.uniform(0,2*np.pi,(n,2))
    t=np.arange(129)/RATE
    win=np.hanning(129)
    clean=np.zeros((7,2,RATE*11))
    for j in range(n):
        a,b=[np.convolve(win*np.cos(2*np.pi*f*t+p),TAPS)
             for p,f in zip(phases[j],(2700,6800))]
        a/=np.linalg.norm(a)
        b-=a*(a@b)
        b/=np.linalg.norm(b)
        for v,(lo,hi) in enumerate(((1.,1.),(.8,1.2))):
            u=lo*np.sqrt(1+z[j])*a+hi*np.sqrt(1-z[j])*b
            u*=norm/np.linalg.norm(u)
            for c,k in enumerate(times[:,j]):
                clean[c,v,k-192:k+193]=u
    assert abs(np.sum(clean**2,axis=2)-n*norm**2).max()<1e-10
    noise=np.stack([np.convolve(rng(d,6+i).normal(0,sigma*w,11*RATE),TAPS,'same')
                    for i,w in enumerate((1.,1.1))])
    wave=clean+noise
    equal=noise*(np.linalg.norm(wave[0],axis=1)/np.linalg.norm(noise,axis=1))[:,None]
    assert abs(np.sum(equal**2-wave[0]**2,axis=1)).max()<1e-10
    wave=np.concatenate((wave,equal[None]),axis=0)
    assert np.isfinite(wave).all() and np.max(abs(wave))<1.
    truth=[]
    for i,case in enumerate(CASES):
        truth.append(dict(samples=times[i].tolist() if i<7 else [],
                          offset=left if i<6 else -1,labels=labels[i] if i<2 else []))
    return wave,truth,fallback


def crop(wave,c,v):
    origin=16000-7000*(v//2)
    return wave[c,v%2,origin:origin+160000].copy()


if __name__=='__main__':
    # Engineering only. Study draws are reserved for the collector.
    a,info,fallback=render(24)
    assert len({crop(a,c,v).tobytes() for c,v in np.ndindex(8,4)})==32
    print('PASS engineering schedule and waveform energy')
