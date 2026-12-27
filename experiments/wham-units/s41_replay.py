"""Recompute training references from the archived training feature means.
Regenerate S41 inputs and verify prefix projections and continuation marks without weights.
"""
import json
import csv
from hashlib import sha256
from pathlib import Path
import sys
import time
import numpy as np
from scipy import signal
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import s41_source as src
from scipy import special


def source(i):
    """Independently reconstruct the specified event and contrast schedule."""
    def rng(stream):
        return np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122741, i, stream])))
    g = rng(0)
    first = int(g.integers(640, 1920))
    centers = first + np.r_[0, g.integers(1280, 2561, 400).cumsum()]
    centers = centers[centers < 336000 - 640]
    n = len(centers)
    assert 80 < n <= 263 and np.all((np.diff(centers) >= 1280) & (np.diff(centers) <= 2560))
    fair = 2 * rng(4).integers(0, 2, n) - 1
    g = rng(5)
    offset, q = int(g.integers(3)), int(2*g.integers(2)-1)
    starts = np.arange(offset, n-2, 3)
    signs = fair.copy()
    signs[starts+2] = q*signs[starts]*signs[starts+1]
    assert np.all(np.prod(signs[starts[:, None]+np.arange(3)], axis=1) == q)
    anchor = .9 / np.sqrt(3)
    levels = {"Binary": anchor*signs}
    schedules = {j: np.full(n, anchor) for j in (0, 2)}
    for left, right, seed in ((2,10,9),(12,20,12)):
      inside = np.flatnonzero((centers >= left*16000) & (centers < right*16000))
      count = len(inside)//10
      assert count >= 4
      shuffled = rng(seed).permutation(inside)
      lows = rng(seed+1).uniform(.10, .14, count)
      for j in (0,2):
        magnitudes = schedules[j]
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
    levels['M0'] = schedules[0]*signs
    levels['M2'] = schedules[2]*signs
    mag = rng(14).uniform(0,.9,n)
    levels['Uniform'] = signs*mag
    levels['Random'] = fair*mag
    flip = signs.copy()
    close = starts+2
    flip[close[centers[close]>=184000]] *= -1
    levels['Flip'] = anchor*flip
    eps = rng(7).standard_normal(n)
    z = eps.copy()
    for j in range(1,n):
        z[j] = .85*z[j-1]+np.sqrt(1-.85**2)*eps[j]
    levels["Drift"] = .9*(2*special.ndtr(z)-1)
    g = rng(11)
    initial = g.uniform(0, 2*np.pi)
    increments = 2*np.pi/3 + .14*g.standard_normal(n-1)
    levels["Wave"] = .9*np.sin(initial + np.r_[0., np.cumsum(increments)])
    levels['Spin'] = .9*np.sin(initial+np.arange(n)*2*np.pi/3)
    return centers, starts, q, levels


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def detect(pressure,model):
    """Independent full FFT and earliest local-maximum detector on native grid."""
    h = np.arange(-3, 629)  # grid through the final in-range hop plus its neighbors
    centers = 160000 + 256*h
    windows = np.stack([pressure[t-256:t+256] for t in centers])
    power = np.abs(np.fft.fft(windows, axis=1))**2
    if model is None:
        total = power[:,64:241].sum(axis=1)
        signs = np.where(power[:,64:152].sum(axis=1)>=power[:,152:241].sum(axis=1),1,-1)
        threshold = 20.
    else:
        W,ref,bias=model
        y=np.einsum('ij,jk->ik',power[:,:257],W)+bias-ref
        total=y[:,0]
        signs=np.where(y[:,1]>=0,1,-1)
        threshold=2.
    keep = []
    for j in range(3,len(h)-3):
        if centers[j]>=320000:
            break
        if total[j]>=threshold and j==j-3+int(np.argmax(total[j-3:j+4])):
            keep.append(j)
    return centers[keep], signs[keep]


def main():
    start=time.process_time()
    ref=ROOT/'s41-ref.json'
    seal=ROOT/'s41-seal.json'
    meta=json.loads(ref.read_text())
    stamp=json.loads(seal.read_text())
    locked=json.loads((ROOT/'s41-lock.json').read_text())
    data=ROOT/'s41-tracks.npz'
    assert sha(data)==locked['predictions'] and sha(seal)==locked['seal']
    assert meta['noise']=='intact'==stamp['noise']
    assert sha(ref)==stamp['ref'] and stamp['projection_error']<1e-8
    assert sha(ROOT/'s41-raw.npz')==stamp['raw']
    for kind,field in [('collect','code'),('source','source')]:
        assert sha256((ROOT/f's41_{kind}.py').read_text('utf8').encode()).hexdigest()==meta[field]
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
    cal=ROOT/'s41-calibration.json'
    assert sha(cal)==meta['calibration']
    frozen=json.loads(cal.read_text())
    assert sha(ROOT/'s41-calibration.npz')==frozen['examples']
    assert sha(ROOT/'s41-acoustic.npz')==frozen['weights']
    with np.load(ROOT/'s41-acoustic.npz',allow_pickle=False) as f:
        model = W,aref,abias = (f['W'],f['ref'],f['bias'])
    with np.load(ROOT/'s41-calibration.npz',allow_pickle=False) as f:
        checked[2]=(f['X'].mean(axis=(0,1)))@W
    assert np.max(abs(aref-checked[2]))<1e-10 and np.array_equal(abias,meta['bias'])
    error=float(np.max(abs(checked-meta['ref'])))
    assert error<1e-10
    with np.load(data,allow_pickle=False) as f:
        assert np.array_equal(f['ref'],meta['ref']) and np.array_equal(f['bias'],meta['bias'])
        raw=f['raw']
        ticks=f['ticks']
        with np.load(ROOT/'s41-raw.npz',allow_pickle=False) as origin:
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
    streams=[]
    for label in ('','known-'):
        with (ROOT/('s41-'+label+'continuation.csv')).open(newline='',encoding='utf8') as f:
            rows=list(csv.DictReader(f))
        targets={(int(r['draw']),r['case'],r['receiver']):r for r in rows}
        assert len(rows)==len(targets)==480
        streams.append(targets)
    max_acoustic=0.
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
            return np.random.default_rng([26122741,i,s])
        fingerprint=sha256()
        prefix=pos<176000
        for a in (pos,*marks.values()):
            fingerprint.update(a[prefix].tobytes())
        index=np.array(pos)[:,None]+np.arange(-192,193)
        mask=np.ones(336000,dtype=bool)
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
            # Match the scale multiplication order for the exact prefix digest.
            z=rng(2+j).normal(size=336000)*(sigma*[1.,1.1][j])
            noise_exact=signal.convolve(z,src.FIR,mode='same')
            for a in (phi[prefix],np.array([gain]),noise_exact[:176000]):
                fingerprint.update(a.tobytes())
            noise=signal.fftconvolve(z,src.FIR,mode='same')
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
        assert fingerprint.hexdigest()==fp
        for c in waves:
            for vi,v in enumerate(('A','B','E','F')):
                r=entries[i,c,v]
                assert fp==r['matched'] and delta==r['energy'] and delta<1e-10
                start_native=9000 if vi>=2 else 16000
                pressure=waves[c][vi%2]
                assert sha256(pressure[:176000].tobytes()).hexdigest()==r['full']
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
                acoustic=np.einsum('ij,jk->ik',power[:,:257],W)
                index_row=keys.index((i,c,v))
                max_acoustic=max(max_acoustic,float(abs(raw[index_row,2,:len(samples)]-acoustic).max()))
                if vi<2:
                    for targets,projection in zip(streams,(model,None)):
                        observed=targets[i,c,v]
                        assert sha256(pressure.tobytes()).hexdigest()==observed['wave']
                        detected,signs=detect(pressure,projection)
                        assert tuple(detected)==tuple(map(int,observed['samples'].split()))
                        assert tuple(signs)==tuple(map(int,observed['signs'].split()))
    print('Peak error in full-spectrum projections',max_acoustic)
    assert max_acoustic<1e-8
    elapsed=time.process_time()-start
    assert max(max_power,max_source,max_mark)<1e-10 and elapsed<2700
    print('PASS 5520 training frames and 960 native inputs. Max reference error',error,
          'power',max_power,'pressure',max_source,'mark',max_mark,'CPU',round(elapsed,3))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1):
        main()
