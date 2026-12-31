"""Independent checks from the S100 frame archive. No new encoder call."""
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
from s89_checks import derive_clock
from s89_codec import audit_permutation,converted
from s89_verify import check_native,acoustic,alternate
from s89_peaks import peaks
from s100_preflight import manifest
from s100_verify import targets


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
        return np.random.Generator(np.random.PCG64([261231100,d,100*r+k]))
    g=stream(3)
    g.integers(35000,36501)
    g.integers(2850,3251,29)
    level=g.uniform(.6,.85)
    sigma=g.uniform(.003,.0044)*(1+r/10)
    phi=g.uniform(0,2*np.pi,(30,4))
    t=np.arange(-512,512)
    offset=np.array(meta['delays'])[:,None]*16
    components=np.zeros((30,1024))
    for j in range(4):
        phase=2*np.pi*t*(3+j)/16+phi[:,j,None]
        z=(t-offset*(1 if j in (1,2) else -1))/1024
        components+=cosine_sum(z)*np.cos(phase)
    components*=level/np.sqrt((components**2).sum(-1,keepdims=True))
    b=firwin(257,(2000,7500),pass_zero=False,fs=16000)
    white=stream(5).normal(0,sigma,176000)
    times=np.array(meta['samples'])
    def cuts(t):
        inside=np.hstack([np.arange(i-1152,i+1152) for i in t])
        rest=np.setdiff1d(np.arange(len(white)),inside,assume_unique=True)
        order=np.r_[inside,rest]
        assert len(order)==len(white) and np.array_equal(np.sort(order),np.arange(len(white)))
        return order
    order=cuts(times[0])
    noise=np.convolve(white,b,'same')
    y=np.tile(noise,(6,1))
    for c in (0,3,4):
        if c:
            tmp=np.empty_like(white)
            tmp[cuts(times[c])]=white[order]
            y[c]=np.convolve(tmp,b,'same')
        for i,pos in enumerate(times[c]):
            y[c,pos-512:pos+512]+=components[i]
    y[1]=y[2]=y[0]
    y[5]*=np.linalg.norm(y[0])/np.linalg.norm(noise)
    e=stream(6)
    ends=[taper(np.convolve(e.normal(0,3*sigma,2400),b,'same'),160) for _ in range(2)]
    out=np.zeros((6,2,160000))
    out[:,:,320:2720]=ends[0]
    out[:,:,157120:159520]=ends[1]
    for c,shift in enumerate([0,139,279,0,0,0]):
        for j in range(2):
            lo=4800+480*j+shift
            out[c,j,lo:lo+103520]=taper(y[c,28800:132320],320)
    return out


def compare_input(z,order,meta):
    for r,j in np.ndindex(2,2):
        a=[z[str(i)+'_x'] for i in order[:,j,r]]
        start=4800+j*480
        for c,q in ((1,139),(2,279)):
            assert np.array_equal(np.roll(a[0][start:start+104000],q),a[c][start:start+104000])
        for c in range(1,5):
            for t,u in zip(meta[r]['samples'][0],meta[r]['samples'][c]):
                i=t+j*480-24000
                k=u+j*480-24000
                assert np.array_equal(a[0][i-1024:i+1024],a[c][k-1024:k+1024])
        assert max(max(abs(v)) for v in a)<1.


def main():
    started=time.process_time()
    pre=manifest()
    seal=json.loads((ROOT/'s100-seal.json').read_bytes())
    lock=json.loads((ROOT/'s100-lock.json').read_bytes())
    assert h((ROOT/'s100-seal.json').read_bytes())==lock['seal']
    assert h((ROOT/'s100-events.npz').read_bytes())==lock['events']
    assert h((ROOT/'s100-truth.json').read_bytes())==seal['truth']
    truth=json.loads((ROOT/'s100-truth.json').read_bytes())
    order=np.asarray(truth['index'])
    assert np.array_equal(order.ravel(),np.random.Generator(np.random.PCG64([261231100,24,91])).permutation(576))
    errors=dict(wave=0.,projection=0.,wham=0.,acoustic=0.)
    seen={}
    layouts=[]
    aliases=0
    with np.load(ROOT/'s100-events.npz',allow_pickle=False) as ev:
        for d in range(24):
            path=ROOT/f's100-chunk-{d:02d}.npz'
            assert h(path.read_bytes())==seal['files'][path.name]
            with np.load(path,allow_pickle=False) as z:
                meta=[targets(d,r) for r in (0,1)]
                for r,truth0 in enumerate(truth['settings'][d]):
                    assert meta[r]['samples']==truth0['samples']
                    assert np.max(abs(np.array(meta[r]['delays'])-truth0['delays']))<1e-12
                waves=[synth(d,r,meta[r]) for r in (0,1)]
                compare_input(z,order[d],meta)
                for c,r in np.ndindex(6,2):
                    entries=[]
                    for j,k in enumerate((0,3)):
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
    assert layouts==pre['layouts'] and len(seen)+aliases==576
    assert len(set(k[0] for k in seen))==len(set(k[1] for k in seen))==len(seen)
    print('PASS S100 raw inputs, clocks, detector and vectors',len(seen),'unique',aliases,
          'aliases',errors,'CPU',round(time.process_time()-started,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Use assertions')
    with threadpool_limits(1):
        main()
