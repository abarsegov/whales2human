"""S89 supplementary CPU audit. S80 interpolation and direct carrier synthesis."""
from pathlib import Path
import sys,json,time,hashlib
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s89_source import panel,sha
from s89_verify import gen,reconstruct
from scipy.signal import firwin

# Centered rational interpolation, 64 native samples of support on each side.
# Cache all 441 phase responses. Accumulate taps in native sample order.
def phases():
    r=64*441
    t=np.arange(-r,r+1,dtype=np.float64)
    taps=np.kaiser(t.size,8.6)*np.sinc(t/441)
    taps*=441./taps.sum()
    h=np.zeros((441,129))
    base,phase=np.divmod(np.arange(441)*160,441)
    ids=phase[:,None]+441*np.arange(128,-1,-1)
    ok=ids<taps.size
    h[ok]=taps[ids[ok]]
    return base,h


BASE,WEIGHTS=phases()


def converted(x):
    y=np.empty((1000,441),float)
    z=np.zeros(160128,float)
    z[64:-64]=x
    windows=np.lib.stride_tricks.sliding_window_view(z,129)
    for i,start in enumerate(BASE):
        y[:,i]=np.einsum('ab,b->a',windows[start::160],WEIGHTS[i],optimize=False)
    u=y.ravel()
    u-=np.mean(u)
    u*=.05/np.sqrt(np.mean(np.square(u)))
    if np.max(np.abs(u))>.99:
        u*=.99/np.max(np.abs(u))
    return u.astype('f4')


def audit_permutation(data):
    # Put the guarded block first. Both edge packets are fixed in the remainder.
    ref=None
    count=0
    worst=0.
    for k,y in data:
        x=y.reshape(1000,441)
        start,stop=29+k,681+k
        assert (x[18:start]==x[0,0]).all() and (x[stop:981]==x[0,0]).all()
        canonical=np.vstack([x[start:stop],x[:start],x[stop:]])
        if ref is None:
            ref=canonical
        assert canonical.shape==ref.shape==(1000,441)
        diff=np.abs(canonical.astype(float)-ref)
        delta=diff>0
        if delta.any():
            assert np.all(np.nextafter(ref[delta],canonical[delta])==canonical[delta])
        count+=int(delta.sum())
        worst=max(worst,float(diff.max()))
    assert worst<=1.e-7
    return dict(different=count,worst=worst)


def reference(d,r):
    # Direct real sinusoids with a shifted cosine sum, without the source inverse FFT.
    m=reconstruct(d,r)
    u=np.array(m['u'])[m['ids']]
    g=gen(d,3+100*r)
    g.integers(35000,36501)
    g.integers(2850,3251,size=29)
    level=g.uniform(.6,.85)
    sigma=g.uniform(.003,.0044)*(1+r/10)
    angles=g.uniform(0,2*np.pi,(30,4))
    time=np.arange(-512,512)
    phase=(np.pi/512)*time
    sign=np.sign(u)
    response=np.where(abs(u)==1/1024,np.tanh(np.pi/4),1.)
    delta=80*np.sqrt(899/2700)*np.stack((sign*response,sign))
    k=np.arange(1,25)
    cos2=.5+.5*np.cos(np.pi*k/24)
    waves=np.zeros((2,30,1024))
    for j in range(4):
        displacement=np.array([-1,1,1,-1])[j]*delta
        unique,inverse=np.unique(displacement.ravel(),return_inverse=True)
        bank=1+2*(np.cos((time[None,:,None]-unique[:,None,None])*k*np.pi/512)@cos2)
        envelope=bank[inverse].reshape(2,30,1024)
        waves+=envelope*np.cos((192+64*j)*phase+angles[:,j,None])
    waves*=level/np.sqrt(np.sum(waves*waves,axis=-1,keepdims=True))
    noise=np.convolve(gen(d,100*r+5).normal(0,sigma,176000),
                      firwin(257,(2000,7500),pass_zero=False,fs=16000),'same')
    for i,t in enumerate(m['samples']):
        waves[:,i]+=noise[t-512:t+512]
    return m['samples'],waves


def main():
    start=time.process_time()
    seal=json.loads((ROOT/'s89-seal.json').read_text())
    pre=ROOT/'s89-preflight.json'
    assert sha(pre)==seal['preflight']
    data=json.loads(pre.read_text())
    idx=gen(24,91).permutation(768).reshape(24,4,4,2)
    difference=0.
    layouts=[]
    used=set()
    for d in range(24):
        wave=panel(d)[0]
        for r in (0,1):
            times,y=reference(d,r)
            for j,k in enumerate((0,3,256,259)):
                view=wave[:2,j,r]
                for i,t in enumerate(times):
                    center=t-24000+160*k
                    difference=max(difference,float(np.max(abs(y[:,i]-view[:,center-512:center+512]))))
        for c,r in np.ndindex(4,2):
            entries=[]
            for j,k in enumerate((0,3,256,259)):
                v=converted(wave[c,j,r])
                i=idx[d,c,j,r]
                assert i not in used and hashlib.sha256(v.tobytes()).hexdigest()==data['pairs'][i][1]
                used.add(i)
                entries.append((k,v))
            layouts.append(audit_permutation(entries))
    assert layouts==data['layouts'] and len(used)==768 and difference<1.e-11
    print('PASS 768 codec tensors, 192 layouts, direct pulse error',difference,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
