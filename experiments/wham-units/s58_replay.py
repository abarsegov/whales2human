"""Reconstruct S58 timestamps, shared waveforms, native hashes and spectral comparator."""
from pathlib import Path
import sys,hashlib,time,json
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s58_source import render,TAPS,MAP,sha,CASES,VIEWS,DEN


def verify_wave(d,w,truth):
    assert w.shape==(5,2,176000)
    assert truth[-1]==dict(samples=[])
    samples=np.array([q['samples'] for q in truth[:-1]])
    assert samples.shape==(4,30) and np.array_equal(samples[:2],samples[2:])
    assert np.all(abs(samples[0]-samples[1])==64) and samples[0].sum()==samples[1].sum()
    a=np.random.Generator(np.random.PCG64([26122758,d,5]))
    amp,sd=a.uniform(.60,.85),a.uniform(.003,.0044)
    for v in range(2):
        background=np.convolve(TAPS,np.random.default_rng([26122758,d,6+v]).standard_normal(176000)
                                *sd*(1+.1*v),'same')
        expected=background*(np.linalg.norm(w[0,v])/np.linalg.norm(background))
        assert np.max(abs(expected-w[4,v]))<1e-12
        families=[]
        for i,radius in enumerate((192,256)):
            runs=[]
            for c in (2*i,2*i+1):
                y=w[c,v]-background
                cut=y[samples[c,:,None]+np.arange(-radius,radius+1)]
                assert np.max(abs(np.linalg.norm(cut,axis=1)-amp))<1e-12
                assert abs(y@y-30*amp**2)<1e-10
                runs.append(cut)
            assert np.max(abs(runs[0]-runs[1]))<1.e-12
            families.append(runs[0])
        assert np.all(np.linalg.norm(families[1][:,64:-64]-families[0],axis=1)>.1)


def main():
    if sys.argv[1:]==['--toy']:
        verify_wave(24,*render(24))
        print('PASS paired engineering signal and background')
        return
    t0=time.process_time()
    stamp=json.loads((ROOT/'s58-seal.json').read_text())
    assert sha(ROOT/'s58-bank.npz')==stamp['bank'] and sha(ROOT/'s58-truth.json')==stamp['truth']
    assert sha(ROOT/'s44-acoustic.npz')==MAP
    assert all(len({q[k] for q in stamp['inputs']})==480 for k in ('input','codec'))
    with np.load(ROOT/'s44-acoustic.npz',allow_pickle=False) as f:
        axis=f['A'][:,0]
    with np.load(ROOT/'s58-bank.npz',allow_pickle=False) as f:
        ticks,tracks=f['ticks'],f['tracks']
    truth=json.loads((ROOT/'s58-truth.json').read_text())
    by={(v['draw'],v['case'],v['view']):v for v in truth}
    assert len(by)==480
    order=np.random.default_rng([26122758,24,58]).permutation(480)
    err=0.
    for d in range(24):
        w,info=render(d)
        verify_wave(d,w,info)
        for c,v in np.ndindex(5,4):
            q=by[d,CASES[c],VIEWS[v]]
            i=q['row']
            assert i==order[20*d+4*c+v] and q['samples']==info[c]['samples']
            origin=(16000,9000)[v//2]
            x=w[c,v%2,origin:origin+160000]
            assert hashlib.sha256(x.tobytes()).hexdigest()==stamp['inputs'][i]['input']
            centers=np.array([round(int(t)/DEN)-origin for t in ticks[i]])
            spec=abs(np.fft.fft(x[centers[:,None]+np.arange(-256,256)],axis=1)[:,:257])**2
            err=max(err,float(abs(spec@axis-tracks[i,1]).max()))
    assert err<1e-9
    print('PASS 480 native hashes, paired signals, spectral max',err,
          'CPU',round(time.process_time()-t0,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
