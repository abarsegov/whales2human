"""Recompute training references from the archived training feature means.
Regenerate native S36 inputs and check the direct acoustic targets without weights.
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
import s36_source as src
from scipy import special


def source(i):
    """Independently reconstruct the specified event and contrast schedule."""
    def rng(stream):
        return np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122736, i, stream])))
    g = rng(0)
    first = int(g.integers(640, 1920))
    centers = first + np.r_[0, g.integers(1280, 2561, 200).cumsum()]
    centers = centers[centers < 176000 - 640]
    n = len(centers)
    assert 40 < n <= 137 and np.all((np.diff(centers) >= 1280) & (np.diff(centers) <= 2560))
    fair = 2 * rng(4).integers(0, 2, n) - 1
    g = rng(5)
    offset, q = int(g.integers(3)), int(2*g.integers(2)-1)
    starts = np.arange(offset, n-2, 3)
    signs = fair.copy()
    signs[starts+2] = q*signs[starts]*signs[starts+1]
    assert np.all(np.prod(signs[starts[:, None]+np.arange(3)], axis=1) == q)
    anchor = .9 / np.sqrt(3)
    inside = np.flatnonzero((centers >= 32000) & (centers < 160000))
    shuffled = rng(9).permutation(inside)
    count = len(inside)//10
    assert count >= 4
    lows = rng(10).uniform(.10, .14, count)
    levels = {"Binary": anchor*signs}
    schedules = []
    for j in range(3):
        magnitudes = np.full(n, anchor)
        for group, low in zip(shuffled[:10*count].reshape(-1, 10), lows):
            mu = (4.8-j*low)/(10-j)
            var = (2.7-j*low**2)/(10-j)-mu**2
            assert var > 0
            mid = mu-np.sqrt(3*var/(7-j))
            high = mu+np.sqrt((7-j)*var/3)
            assert .30 <= mid <= .90 and .30 <= high <= .90
            magnitudes[group[:j]] = low
            magnitudes[group[j:7]] = mid
            magnitudes[group[7:]] = high
            assert abs(np.mean(magnitudes[group])-.48) < 1e-14
            assert abs(np.mean(magnitudes[group]**2)-.27) < 1e-14
            assert np.count_nonzero(magnitudes[group] < .30) == j
        schedules.append(magnitudes)
        levels[f"M{j}"] = magnitudes*signs
        levels[f"R{j}"] = magnitudes*fair
    assert all(abs(np.sum(x)-np.sum(schedules[0])) < 1e-12 for x in schedules)
    assert all(abs(np.dot(x,x)-np.dot(schedules[0],schedules[0])) < 1e-12 for x in schedules)
    eps = rng(7).standard_normal(n)
    z = eps.copy()
    for j in range(1,n):
        z[j] = .85*z[j-1]+np.sqrt(1-.85**2)*eps[j]
    levels["Drift"] = .9*(2*special.ndtr(z)-1)
    g = rng(11)
    initial = g.uniform(0, 2*np.pi)
    increments = 2*np.pi/3 + .14*g.standard_normal(n-1)
    levels["Wave"] = .9*np.sin(initial + np.r_[0., np.cumsum(increments)])
    return centers, starts, q, levels


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def main():
    start=time.process_time()
    ref=ROOT/'s36-ref.json'
    seal=ROOT/'s36-seal.json'
    meta=json.loads(ref.read_text())
    stamp=json.loads(seal.read_text())
    locked=json.loads((ROOT/'s36-lock.json').read_text())
    data=ROOT/'s36-tracks.npz'
    assert sha(data)==locked['predictions'] and sha(seal)==locked['seal']
    assert sha(ref)==stamp['ref'] and stamp['projection_error']<1e-8
    assert sha(ROOT/'s36-raw.npz')==stamp['raw']
    for kind,field in [('collect','code'),('source','source')]:
        assert sha256((ROOT/f's36_{kind}.py').read_text('utf8').encode()).hexdigest()==meta[field]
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
        with np.load(ROOT/'s36-raw.npz',allow_pickle=False) as origin:
            assert np.array_equal(origin['raw'],raw) and np.array_equal(origin['ticks'],ticks)
        keys=list(zip(f['draw'],f['case'],f['view']))
    assert raw.shape==(960,4,460,2) and ticks.shape==(4,460)
    for vi in range(4):
        start_native = 9000 if vi >= 2 else 16000
        grid = [start_native*88200+(2*k+1)*768*16000 for k in range(575)]
        expected = [t for t in grid if 32000*88200 <= t < 160000*88200]
        assert len(expected)==460-int(vi>=2)
        assert np.array_equal(ticks[vi,:len(expected)],expected)
        assert np.all(ticks[vi,len(expected):]==-1)
    entries={(r['draw'],r['case'],r['view']):r for r in stamp['entries']}
    assert len(entries)==960 and list(entries)==keys
    max_power=0.
    max_mark=0.
    max_source=0.
    for i in range(24):
        waves,fp,delta=src.render(i)
        pos,starts,q,marks=source(i)
        generated=src.latent(i)
        assert len(generated)==4
        assert np.array_equal(generated[0],pos) and np.array_equal(generated[1],starts) and generated[2]==q
        assert set(generated[3])==set(marks)
        for case in marks:
            assert np.allclose(generated[3][case],marks[case],rtol=0,atol=1e-14), (i,case)
        def rng(s):
            return np.random.default_rng([26122736,i,s])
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
    print('PASS 5520 training frames and 960 native inputs. Max reference error',error,
          'power',max_power,'pressure',max_source,'mark',max_mark,'CPU',round(elapsed,3))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1):
        main()
