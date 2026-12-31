"""Independent S138 CPU reconstruction and sealed frame/event audit."""
from pathlib import Path
from fractions import Fraction
import hashlib
import json
import math
import sys
import time
import numpy as np
from scipy.signal import firwin
from threadpoolctl import threadpool_limits
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from s89_checks import derive_clock, verify_layout
from s89_codec import audit_permutation, converted
from s89_verify import check_native, acoustic
from s89_peaks import peaks


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(2**20), b''):
            digest.update(block)
    return digest.hexdigest()


def stream(d, r, k):
    return np.random.Generator(np.random.PCG64([261231138, d, 100*r+k]))


def metadata(d, r):
    site = int(stream(d,r,1).integers(24))+3
    delays = np.tile(stream(d,r,7).uniform(-5,5,30),(18,1))
    for i,k in enumerate((-9,-3,-1,1,3,9)):
        x = k/16.
        delays[i,site] = x
        delays[i+6,site] = x+.75*x/math.sqrt(x*x+9/256)
        delays[i+12,site] = x+math.copysign(.75,x)
    g = stream(d,r,3)
    start = int(g.integers(35000, 36501))
    times = start + np.r_[0, np.cumsum(g.integers(2850, 3251, 29))]
    return dict(samples=times.tolist(), delays=delays, site=site)


def cosine_sum(z):
    def kernel(x):
        return 49*np.sinc(49*x)/np.sinc(x)
    return .5*kernel(z)+.25*(kernel(z-1/48)+kernel(z+1/48))


def taper(x, width):
    weight = np.sin(np.arange(width)*(.5*np.pi/width))**2
    out = x.copy()
    out[..., :width] *= weight
    out[..., -width:] *= weight[::-1]
    return out


def synth(d, r, meta):
    g = stream(d, r, 3)
    g.integers(35000, 36501)
    g.integers(2850, 3251, 29)
    level = g.uniform(.6, .85)
    sigma = g.uniform(.003, .0044)
    phi = g.uniform(0, 2*np.pi, (30, 4))
    t = np.arange(-512, 512)
    offset = meta['delays'][:, :, None]*16
    components = np.zeros((18, 30, 1024))
    for j in range(4):
        phase = 2*np.pi*t*(3+j)/16+phi[None, :, j, None]
        z = (t-offset*(1 if j in (1, 2) else -1))/1024
        components += cosine_sum(z)*np.cos(phase)
    components *= level/np.sqrt((components**2).sum(-1, keepdims=True))
    b = firwin(257, (2000, 7500), pass_zero=False, fs=16000)
    noise = np.convolve(stream(d, r, 5).normal(0, sigma, 176000), b, 'same')
    y = np.tile(noise, (19, 1))
    for i, pos in enumerate(meta['samples']):
        y[:18, pos-512:pos+512] += components[:, i]
    y[18] *= np.linalg.norm(y[0])/np.linalg.norm(noise)
    g = stream(d, r, 6)
    ends = [taper(np.convolve(g.normal(0, 3*sigma, 2400), b, 'same'), 160)
            for _ in range(2)]
    out = np.zeros((19, 2, 160000))
    out[:, :, 320:2720] = ends[0]
    out[:, :, 157120:159520] = ends[1]
    for j in range(2):
        lo = 4800+480*j
        out[:, j, lo:lo+104000] = taper(y[:, 28800:132800], 320)
    return out


def clock(k):
    start = min(96, 14+math.floor(Fraction(k*441, 768)+Fraction(1, 2)))
    origin = Fraction(3, 2)-Fraction(k, 100)
    times = [(origin+Fraction(384+768*i, 44100))*1411200000
             for i in range(start, start+459)]
    assert all(t.denominator == 1 for t in times)
    ticks = np.array(times, dtype=np.int64)
    old, ids = derive_clock(k)
    assert np.array_equal(ticks, old)
    assert tuple(range(start, start+459)) == ids
    assert np.all(np.diff(ticks) == 24576000)
    return ticks


def vectors(frames, ticks, wh):
    delta = np.empty((len(wh), frames.shape[1]))
    total = np.empty_like(delta)
    for i, peak in enumerate(wh):
        use = np.flatnonzero(abs(ticks-peak) <= 63504000)
        assert len(use) > 0
        tau = (ticks[use]-peak)/1411200
        pair = []
        for mu in (-12, 12):
            weights = [math.exp(-((v-mu)**2)/200) for v in tau]
            pair.append(np.average(frames[use].astype(float), axis=0, weights=weights))
        left, right = pair
        delta[i] = right-left
        total[i] = right+left
    return delta, total


def main():
    started = time.process_time()
    load = lambda name: json.loads((ROOT/('s138-'+name+'.json')).read_bytes())
    pre, seal, lock, truth = [load(n) for n in ('preflight', 'seal', 'lock', 'truth')]
    assert sha(ROOT/'s138-preflight.json') == seal['preflight']
    assert sha(ROOT/'s138-seal.json') == lock['seal']
    assert sha(ROOT/'s138-events.npz') == lock['events']
    assert sha(ROOT/'s138-truth.json') == seal['truth']
    order = np.asarray(truth['index'])
    expected = np.random.Generator(np.random.PCG64([261231138, 8, 91]))
    assert order.shape == (8, 19, 2, 2)
    assert np.array_equal(order, expected.permutation(608).reshape(8, 19, 2, 2))
    assert len(truth['settings']) == 8 and len(pre['pairs']) == 608
    assert set(seal['files']) == {f's138-chunk-{d:02d}.npz' for d in range(8)}
    errors = dict(wave=0., projection=0., difference=0., sum=0., acoustic=0.)
    seen = set()
    layouts = []
    event_count = 0

    def compare(a, b, name, threshold):
        assert a.shape == b.shape and np.isfinite(a).all() and np.isfinite(b).all()
        error = float(np.max(abs(a-b), initial=0))
        assert error < threshold, (name, error)
        errors[name] = max(errors[name], error)

    with np.load(ROOT/'s138-events.npz', allow_pickle=False) as ev:
        assert len(ev.files) == 3520
        for d in range(8):
            path = ROOT/f's138-chunk-{d:02d}.npz'
            assert sha(path) == seal['files'][path.name]
            assert len(truth['settings'][d]) == 2
            meta = [metadata(d, r) for r in (0, 1)]
            for r in (0, 1):
                actual = truth['settings'][d][r]
                assert meta[r]['samples'] == actual['samples']
                delays = np.array(actual['delays'])
                assert delays.shape == (18, 30) and actual['site'] == meta[r]['site']
                assert np.array_equal(meta[r]['delays'], delays)
            waves = [synth(d, r, meta[r]) for r in (0, 1)]
            with np.load(path, allow_pickle=False) as z:
                assert z['projection'].shape == (1280,) and np.isfinite(z['projection']).all()
                def anchor(r,j,name):
                    stamps = np.sort([z[str(order[d,i,j,r])+'_'+name] for i in range(18)],axis=0)
                    assert stamps.shape == (18,30)
                    return (stamps[8]+stamps[9])//2
                anchors = {(r,j,a):anchor(r,j,a) for r in range(2) for j in range(2) for a in ('wh','ac')}
                for c, r in np.ndindex(19, 2):
                    entries = []
                    native = []
                    for j, k in enumerate((0, 3)):
                        i = int(order[d, c, j, r])
                        base = str(i)+'_'
                        x = z[base+'x']
                        assert x.shape == (160000,) and x.dtype == np.float64
                        compare(x, waves[r][c, j], 'wave', 1.e-11)
                        if 0<c<18:
                            ref = z[str(order[d,0,j,r])+'_x']
                            where = np.flatnonzero(x.view('u8')!=ref.view('u8'))
                            pos = meta[r]['samples'][meta[r]['site']]-24000+480*j
                            assert where.size and where.min()>=pos-512 and where.max()<pos+512
                        y = converted(x)
                        native.append(x)
                        entries.append((k, y))
                        fp = tuple(hashlib.sha256(a.tobytes()).hexdigest() for a in (x, y))
                        assert list(fp) == pre['pairs'][i] and fp not in seen
                        seen.add(fp)
                        f, g = [z[base+s].astype(float) for s in ('h', 'd')]
                        assert f.shape == (459, 1280) and g.shape == (459, 32)
                        assert np.isfinite(f).all() and np.isfinite(g).all()
                        track = z[base+'track']
                        compare(np.einsum('ij,j->i', f, z['projection']), track, 'projection', 1.e-8)
                        ticks = clock(k)
                        wh = np.array(sorted(peaks(track, ticks)), dtype=np.int64)
                        ac = check_native(x, k)
                        for name, ts in (('wh', wh), ('ac', ac)):
                            for stored in (z[base+name], ev[base+name]):
                                assert stored.ndim == 1 and stored.dtype.kind in 'iu'
                                assert np.array_equal(ts, stored)
                            assert np.all(np.diff(ts) > 0)
                            assert np.all((ts >= ticks[0]) & (ts <= ticks[-1]))
                        if c<18:
                            ts = np.array(meta[r]['samples'])*88200
                            for t in (wh,ac):
                                assert t.shape==(30,) and max(abs(t-ts))<=49392000
                            for frames,center,name in [(f,anchors[r,j,'wh'],'H'),(f,wh,'M'),(g,anchors[r,j,'wh'],'D')]:
                                delta,total = vectors(frames,ticks,center)
                                a,b = np.hsplit(ev[base+name],2)
                                compare(delta,a,'difference',1.e-7)
                                compare(total,b,'sum',1.e-7)
                            u = acoustic(x,k,anchors[r,j,'ac'])[0]
                            compare(u,ev[base+'U'],'acoustic',1.e-7)
                            event_count+=len(wh)
                    verify_layout(np.stack(native), (0, 3))
                    layouts.append(audit_permutation(entries))
    assert layouts == pre['layouts'] and len(seen) == 608
    assert len({a for a, b in seen}) == len({b for a, b in seen}) == 608
    assert event_count==17280
    print('PASS S138 raw', len(seen), 'unique', event_count, 'WhAM events',
          errors, 'CPU', round(time.process_time()-started, 2))


if __name__ == '__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Use assertions and no arguments')
    with threadpool_limits(1):
        main()
