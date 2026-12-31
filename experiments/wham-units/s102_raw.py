"""Independent checks from the S102 frame archive. No new encoder call."""
from pathlib import Path
import hashlib
import json
import sys
import time
import numpy as np
from scipy.signal import firwin
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s102_checks import derive_clock
from s89_codec import audit_permutation,converted
S=88200
from s89_peaks import peaks
from s102_preflight import manifest
from s102_verify import targets


def check_native(x,k):
    ticks=derive_clock(k)[0]
    off=24000-160*k
    lo,hi=[round(ticks[i]/S)-off for i in [0,-1]]
    power=np.convolve(np.square(x),np.hanning(513),'same')[lo:hi+1]
    cand=np.flatnonzero(power>=power.mean()*4)
    keep=[]
    for i in cand[np.argsort(-power[cand],kind='stable')]:
        if all(abs(i-j)>800 for j in keep):
            keep.append(i)
    return (np.array(sorted(keep),int)+lo+off)*S


def acoustic(x,k,t):
    center=t//S-24000+160*k
    y=x[center[:,None]+np.arange(-768,769)]
    limits=[(2500,3500),(3500,4500),(4500,5500),(5500,6500),(2500,4500),(4500,6500)]
    q=[]
    for band in limits:
        h=firwin(257,band,pass_zero=False,fs=16000)
        z=np.stack([np.convolve(part,h,mode='valid')**2 for part in y])
        q.append((z*np.arange(-640,641)).sum(1)/z.sum(1))
    f=np.stack(q[:4],axis=1)
    return f-f.mean(1)[:,None],(q[-1]-q[-2])[:,None]


def alternate(x,k,t):
    ticks=np.asarray(derive_clock(k)[0])
    out=[]
    for center in t:
        nearby=abs(ticks-center)<=45*16*S
        local=x[nearby].astype(float)
        delta=(ticks[nearby]-center)/(16*S)
        def average(loc):
            w=np.exp(-np.square(delta-loc)/200)
            return np.sum(local*w[:,None],axis=0)/w.sum()
        out.append(average(12)-average(-12))
    return np.stack(out)


def h(b):
    return hashlib.sha256(b).hexdigest()


def cosine_sum(z):
    # Sum of 49 centered Fourier components tapered by cos^2.
    def dirichlet(x):
        return 49*np.sinc(49*x)/np.sinc(x)
    return .5*dirichlet(z)+.25*(dirichlet(z-1/48)+dirichlet(z+1/48))


def taper(x,width):
    a=np.sin(np.arange(width)*(.5*np.pi/width))**2
    y=x.copy()
    y[...,:width]*=a
    y[...,-width:]*=a[::-1]
    return y


def synth(d,r,meta):
    def stream(k):
        return np.random.Generator(np.random.PCG64([261231102,d,100*r+k]))
    g=stream(3)
    g.integers(35000,36501)
    g.integers(2850,3251,29)
    level=g.uniform(.6,.85)
    sigma=g.uniform(.003,.0044)*(1+r/10)
    phi=g.uniform(0,2*np.pi,(30,4))
    t=np.arange(-512,512)
    offset=np.array(meta['delays'])[:,:,None]*16
    components=np.zeros((4,30,1024))
    for j in range(4):
        phase=2*np.pi*t*(3+j)/16+phi[None,:,j,None]
        z=(t-offset*(1 if j in (1,2) else -1))/1024
        components+=cosine_sum(z)*np.cos(phase)
    components*=level/np.sqrt((components**2).sum(-1,keepdims=True))
    b=firwin(257,(2000,7500),pass_zero=False,fs=16000)
    noise=np.convolve(stream(5).normal(0,sigma,176000),b,'same')
    y=np.tile(noise,(5,1))
    for i,pos in enumerate(meta['samples']):
        y[:4,pos-512:pos+512]+=components[:,i]
    y[4]*=np.linalg.norm(y[0])/np.linalg.norm(noise)
    e=stream(6)
    ends=[taper(np.convolve(e.normal(0,3*sigma,2400),b,'same'),160) for _ in range(2)]
    out=np.zeros((5,4,160000))
    out[:,:,320:2720]=ends[0]
    out[:,:,157120:159520]=ends[1]
    for j in range(4):
        lo=4800+10240*j
        out[:,j,lo:lo+104000]=taper(y[:,28800:132800],320)
    return out


def main():
    started=time.process_time()
    pre=manifest()
    seal=json.loads((ROOT/'s102-seal.json').read_bytes())
    lock=json.loads((ROOT/'s102-lock.json').read_bytes())
    assert h((ROOT/'s102-seal.json').read_bytes())==lock['seal']
    assert h((ROOT/'s102-events.npz').read_bytes())==lock['events']
    assert h((ROOT/'s102-truth.json').read_bytes())==seal['truth']
    truth=json.loads((ROOT/'s102-truth.json').read_bytes())
    order=np.asarray(truth['index'])
    prefix=[json.loads(row) for row in (ROOT/'s102-prefix.jsonl').read_text().splitlines()]
    assert len(prefix)==240
    assert np.array_equal(order.ravel(),np.random.Generator(np.random.PCG64([261231102,24,91])).permutation(960))
    errors=dict(wave=0.,projection=0.,wham=0.,acoustic=0.)
    seen={}
    layouts=[]
    aliases=0
    with np.load(ROOT/'s102-events.npz',allow_pickle=False) as ev:
        for d in range(24):
            path=ROOT/f's102-chunk-{d:02d}.npz'
            assert h(path.read_bytes())==seal['files'][path.name]
            with np.load(path,allow_pickle=False) as z:
                meta=[targets(d,r) for r in (0,1)]
                for r,truth0 in enumerate(truth['settings'][d]):
                    assert meta[r]['samples']==truth0['samples']
                    assert np.max(abs(np.array(meta[r]['delays'])-truth0['delays']))<1e-12
                waves=[synth(d,r,meta[r]) for r in (0,1)]
                for c,r in np.ndindex(5,2):
                    row=prefix[10*d+2*c+r]
                    assert row[:4]==[d,c,r,meta[r]['samples']]
                    assert row[4]==[pre['pairs'][i] for i in order[d,c,:,r]]
                    entries=[]
                    for j,k in enumerate((0,64,128,192)):
                        i=int(order[d,c,j,r])
                        base=str(i)+'_'
                        x=z[base+'x']
                        err=float(np.max(abs(x-waves[r][c,j])))
                        errors['wave']=max(err,errors['wave'])
                        assert err<1e-11
                        y=converted(x)
                        entries.append((k,y))
                        fp=(h(x.tobytes()),h(y.tobytes()))
                        assert list(fp)==pre['pairs'][i]
                        assert fp not in seen
                        seen[fp]=i
                        f,g=[z[base+a].astype(float) for a in ('h','d')]
                        track=z[base+'track']
                        err=float(np.max(abs(np.einsum('ij,j->i',f,z['projection'])-track)))
                        errors['projection']=max(errors['projection'],err)
                        assert err<1.e-8
                        ticks=np.array(derive_clock(k)[0])
                        wh=np.array(sorted(peaks(track,ticks)),dtype=np.int64)
                        ac=check_native(x,k)
                        for name,ts,left,right in [('wh',wh,'H','D'),('ac',ac,'J','K')]:
                            assert np.array_equal(ts,z[base+name]) and np.array_equal(ts,ev[base+name])
                            for arr,code in [(f,left),(g,right)]:
                                alt=alternate(arr,k,ts) if len(ts) else np.empty((0,arr.shape[1]))
                                orig=ev[base+code]
                                assert orig.shape==alt.shape
                                err=float(np.max(abs(alt-orig),initial=0))
                                assert err<1.e-8
                                errors['wham']=max(errors['wham'],err)
                        u=acoustic(x,k,ac)[0] if len(ac) else np.empty((0,4))
                        err=float(np.max(abs(u-ev[base+'U']),initial=0))
                        errors['acoustic']=max(errors['acoustic'],err)
                        assert err<1.e-7
                        diff=[(int(b)-int(a))/1411200 for a,b in zip(ac,ac[1:])]
                        timing=([np.median(diff) if diff else 0.]+diff)[:len(ac)]
                        assert np.array_equal(timing,ev[base+'T'].ravel())
                    layouts.append(audit_permutation(entries))
    assert layouts==pre['layouts'] and len(seen)+aliases==960
    assert len(set(k[0] for k in seen))==len(set(k[1] for k in seen))==len(seen)
    print('PASS S102 raw inputs, clocks, detector and vectors',len(seen),'unique',aliases,
          'aliases',errors,'CPU',round(time.process_time()-started,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
