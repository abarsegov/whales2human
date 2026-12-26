"""Recompute training references from the archived training feature means.
Regenerate native S34 inputs and check the direct acoustic targets without weights.
"""
import json
from hashlib import sha256
from pathlib import Path
import sys
import time
import numpy as np
from scipy import signal
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import s34_source as src
from s34_check import source


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def main():
    start=time.process_time()
    ref=ROOT/'s34-ref.json'
    seal=ROOT/'s34-seal.json'
    meta=json.loads(ref.read_text())
    stamp=json.loads(seal.read_text())
    locked=json.loads((ROOT/'s34-lock.json').read_text())
    data=ROOT/'s34-tracks.npz'
    assert sha(data)==locked['predictions'] and sha(seal)==locked['seal']
    assert sha(ref)==stamp['ref'] and stamp['projection_error']<1e-8
    assert sha(ROOT/'s34-raw.npz')==stamp['raw']
    for kind,field in [('collect','code'),('source','source')]:
        assert sha256((ROOT/f's34_{kind}.py').read_text('utf8').encode()).hexdigest()==meta[field]
    train=ROOT/'s28-train.json'
    fit=ROOT/'s28-fit.npz'
    assert sha(train)==meta['training']=='d565c6c76ea98a4498d9d7729ec9371f414799d94187f09e907dd14aae599a7a'
    assert sha(fit)==meta['fit']=='a793cf3abca900a4c177c93780365ba2e6061d4618a55683059ab990bc2f9d29'
    totals={'H':np.zeros(1280),'D':np.zeros(32)}
    n=0
    for i,r in enumerate(json.loads(train.read_text())['training']):
        path=ROOT/'s28_cache'/r['file']
        assert i==r['draw'] and i<24 and r['case']=='Train' and r['view']=='A' and sha(path)==r['sha']
        with np.load(path,allow_pickle=False) as f:
            n+=len(f['ticks'])
            for a in totals:
                totals[a]+=np.sum(f[a],axis=0,dtype=np.float64)
    assert n==5520
    with np.load(fit,allow_pickle=False) as f:
        checked=np.stack([(totals[a[0]]/n)@f[a] for a in ('H','HR','D')])
        assert np.array_equal(f['bias'],meta['bias'])
    error=float(np.max(abs(checked-meta['ref'])))
    assert error<1e-10
    with np.load(data,allow_pickle=False) as f:
        assert np.array_equal(f['ref'],meta['ref']) and np.array_equal(f['bias'],meta['bias'])
        raw=f['raw']
        ticks=f['ticks']
        with np.load(ROOT/'s34-raw.npz',allow_pickle=False) as origin:
            assert np.array_equal(origin['raw'],raw) and np.array_equal(origin['ticks'],ticks)
        keys=list(zip(f['draw'],f['case'],f['view']))
    entries={(r['draw'],r['case'],r['view']):r for r in stamp['entries']}
    assert len(entries)==864 and list(entries)==keys
    max_power=0.
    max_mark=0.
    max_source=0.
    for i in range(24):
        waves,fp,delta=src.render(i)
        pos,full,pairs,q,marks=source(i)
        def rng(s):
            return np.random.default_rng([26122734,i,s])
        index=np.array(pos)[:,None]+np.arange(-192,193)
        mask=np.ones(176000,dtype=bool)
        mask[index]=False
        sigma=rng(8).uniform(.003,.0044)
        for j in range(2):
            phases=rng(1)
            phi=phases.uniform(0,2*np.pi,(len(pos),2))
            gain=phases.uniform(.60,.85)
            # Derive the two orthogonal directions and check both projection coefficients.
            t=np.arange(129)/16000.
            def basis(hz,b):
                x=np.cos(2*np.pi*hz*t[None,:]+phi[:,b,None])*np.hanning(129)
                return np.stack([np.convolve(row,src.FIR) for row in x])
            low=basis(2700,0)
            low/=np.sqrt((low*low).sum(1,keepdims=True))
            high=basis(6800,1)
            high-=low*(low*high).sum(1,keepdims=True)
            high/=np.sqrt((high*high).sum(1,keepdims=True))
            z=rng(2+j).normal(size=176000)*sigma*[1.,1.1][j]
            noise=signal.fftconvolve(z,src.FIR,mode='same')
            block=noise[index]
            noise[index]=block-low*(block*low).sum(1,keepdims=True)-high*(block*high).sum(1,keepdims=True)
            max_source=max(max_source,float(abs(noise-waves['Noise'][j]).max()))
            for c,expected in marks.items():
                x=waves[c][j]
                max_source=max(max_source,float(abs(x[mask]-noise[mask]).max()))
                residual=x[index]-noise[index]
                lo=(residual*low).sum(1)/gain
                hi=(residual*high).sum(1)/gain
                assert min(lo.min(),hi.min())>0
                max_mark=max(max_mark,float(abs(lo*lo-hi*hi-expected).max()),float(abs(lo*lo+hi*hi-1).max()))
                max_source=max(max_source,float(abs(residual-gain*(lo[:,None]*low+hi[:,None]*high)).max()))
        for c in waves:
            for vi,v in enumerate(('A','B','E','F')):
                r=entries[i,c,v]
                assert fp==r['matched'] and delta==r['energy'] and delta<1e-10
                start_native=9000 if vi>=2 else 16000
                pressure=waves[c][vi%2]
                assert sha256(pressure.tobytes()).hexdigest()==r['full']
                assert sha256(pressure[start_native:start_native+160000].tobytes()).hexdigest()==r['input']
                assert sha256(pressure[32000:160000].tobytes()).hexdigest()==r['interior']
                samples=[round(int(t)/88200) for t in ticks[vi] if t>=0]
                x=np.array([pressure[k-256:k+256] for k in samples])
                power=abs(np.fft.fft(x,axis=-1))**2
                total=power[:,64:241].sum(1)
                contrast=total-2*power[:,152:241].sum(1)
                direct=np.stack((total,contrast),axis=1)
                split=sum(t<96000*88200 for t in ticks[vi] if t>=0)
                direct[:split]/=total[:split].mean()
                direct[split:]/=total[split:].mean()
                max_power=max(max_power,float(np.max(abs(raw[keys.index((i,c,v)),3,:len(samples)]-direct))))
    elapsed=time.process_time()-start
    assert max(max_power,max_source,max_mark)<1e-10 and elapsed<900
    print('PASS 5520 training frames and 864 native inputs. Max reference error',error,
          'power',max_power,'pressure',max_source,'mark',max_mark,'CPU',round(elapsed,3))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1):
        main()
