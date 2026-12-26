"""Deterministic matched-energy synthetic source for S26."""
import hashlib
import numpy as np
from scipy import signal

RATE, BIN, N_BINS = 16000, 1600, 110
FIR = signal.firwin(257, [2000, 7500], pass_zero=False,
                    window='hamming', fs=RATE, scale=True)


def _rng(i, stream):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122726, i, stream])))


def records(i, panel):
    if panel not in ('Real', 'Binary'):
        raise ValueError(panel)
    def convert(x):
        if panel == 'Real':
            return x
        return np.where(x < 0., -.9, .9) / np.sqrt(3.)
    if isinstance(i, bool) or not isinstance(i, (int, np.integer)) or not 0 <= i <= 48:
        raise ValueError('i must be an integer in 0..48')
    marks = _rng(i, 1)
    raw = marks.uniform(-.9, .9, (3, N_BINS))
    geometry = hashlib.sha256(raw.tobytes())
    qbase, tbase, sbase = convert(raw)
    assert np.array_equal(np.stack([qbase,tbase,sbase]) < 0, raw < 0)
    sforward = sbase.copy()
    qmarks, tforward, treverse = qbase.copy(), tbase.copy(), tbase.copy()
    truth, motif, spectrum_error = None, None, 0.0
    if i >= 24:
        rng = _rng(i, 0)
        length = int(rng.integers(16, 25))
        q, t, s = (int(x) for x in rng.integers(1, 40-length, size=3))
        while True:
            m = rng.uniform(-.9, .9, length)
            m[-1] = m[0]
            if not np.array_equal(m < 0, m[::-1] < 0):
                break
        geometry.update(m.tobytes())
        motif = convert(m)
        assert np.array_equal(motif < 0, m < 0)
        qmarks[60+q:60+q+length] = motif
        tforward[60+t:60+t+length] = motif
        treverse[60+t:60+t+length] = motif[::-1]
        sforward[60+s:60+s+length] = motif
        truth = (q, t, s, length)
        spectrum_error = float(np.max(np.abs(np.abs(np.fft.fft(motif)) - np.abs(np.fft.fft(motif[::-1])))))
        assert motif[0] == motif[-1] and not np.array_equal(motif, motif[::-1])
        assert spectrum_error < 1e-10
        assert np.array_equal(qmarks[60+q:60+q+length], tforward[60+t:60+t+length])
        maskq, maskt = np.ones(N_BINS, dtype=bool), np.ones(N_BINS, dtype=bool)
        maskq[60+q:60+q+length] = False
        maskt[60+t:60+t+length] = False
        assert np.array_equal(sforward[60+s:60+s+length], motif)
        masks = np.ones(N_BINS,dtype=bool)
        masks[60+s:60+s+length] = False
        assert np.array_equal(sforward[masks],sbase[masks])
        assert np.array_equal(qmarks[maskq], qbase[maskq])
        assert np.array_equal(tforward[maskt], tbase[maskt]) and np.array_equal(treverse[maskt], tbase[maskt])
    sigma = .0037
    digest = hashlib.sha256()
    def add(x):
        digest.update(np.ascontiguousarray(x).tobytes())
    for x in (np.array([i, sigma]), qbase, tbase, qmarks, tforward, treverse, sbase, sforward):
        add(x)
    if truth is not None:
        add(np.array(truth, dtype=np.int64))
    window = np.hanning(129)
    tt = np.arange(129, dtype=np.float64)/RATE
    outputs = {}
    geometries = []
    energy_error = 0.0
    for prefix, streams, variants in (
        ('q', (2, 3, 4), {'query': qmarks, **({'orphan': qbase} if truth else {})}),
        ('t', (5, 6, 7), {'null': tbase, **({'forward': tforward, 'reverse': treverse} if truth else {})}),
        ('s', (8, 9, 10), {'blank': sbase, **({'third': sforward} if truth else {})}),
    ):
        rng = _rng(i, streams[0])
        offsets = rng.integers(-400, 401, size=N_BINS)
        phases = rng.uniform(0, 2*np.pi, size=(N_BINS, 2))
        gain = float(rng.uniform(.60, .85))
        centers = np.arange(N_BINS)*BIN + 800 + offsets
        geometries.append((offsets, phases, gain))
        assert np.all(centers - 192 >= np.arange(N_BINS)*BIN)
        assert np.all(centers + 192 < (np.arange(N_BINS)+1)*BIN)
        backgrounds = [signal.convolve(_rng(i, s).normal(0, scale*sigma, N_BINS*BIN), FIR, mode='same')
                       for s, scale in zip(streams[1:], (1, 1.1))]
        for x in (offsets, phases, np.array([gain]), *backgrounds):
            add(x)
            geometry.update(np.ascontiguousarray(x).tobytes())
        noise_name = prefix + 'noise'
        local = {name: {'a': backgrounds[0].copy(), 'b': backgrounds[1].copy()}
                 for name in (*variants, noise_name)}
        for j, center in enumerate(centers):
            low = signal.convolve(window*np.cos(2*np.pi*2700*tt + phases[j, 0]), FIR, mode='full')
            high = signal.convolve(window*np.cos(2*np.pi*6800*tt + phases[j, 1]), FIR, mode='full')
            low /= np.linalg.norm(low)
            high -= low*np.dot(low, high)
            high /= np.linalg.norm(high)
            sl = slice(int(center)-192, int(center)+193)
            for name, channels in local.items():
                for channel in ('a', 'b'):
                    segment = channels[channel][sl]
                    segment -= low*np.dot(segment, low) + high*np.dot(segment, high)
                    if name != noise_name:
                        z = variants[name][j]
                        segment += gain*(np.sqrt((1+z)/2)*low + np.sqrt((1-z)/2)*high)
        for channel in ('a', 'b'):
            expected = np.sum(local[noise_name][channel].reshape(N_BINS, BIN)**2, axis=1) + gain**2
            for name, channels in local.items():
                arr = channels[channel]
                assert arr.shape == (176000,) and arr.dtype == np.float64
                assert np.isfinite(arr).all() and np.max(np.abs(arr)) < 1
                if name != noise_name:
                    actual = np.sum(arr.reshape(N_BINS, BIN)**2, axis=1)
                    energy_error = max(energy_error, float(np.max(np.abs(actual-expected)/expected)))
        outputs.update(local)
    assert len(geometries)==3
    for j in range(3):
        for k in range(j):
            for item in range(3):
                assert not np.array_equal(geometries[k][item],geometries[j][item])
    assert energy_error < 1e-10
    if truth:
        q, t, s, length = truth
        lo, hi = (60+t)*BIN, (60+t+length)*BIN
        for channel in ('a', 'b'):
            qlo, qhi = (60+q)*BIN, (60+q+length)*BIN
            a, b = outputs['query'][channel], outputs['orphan'][channel]
            assert np.array_equal(a[:qlo],b[:qlo]) and np.array_equal(a[qhi:],b[qhi:])
            assert not np.array_equal(a[qlo:qhi],b[qlo:qhi])
            f, r, n = (outputs[x][channel] for x in ('forward', 'reverse', 'null'))
            assert np.array_equal(f[:lo], r[:lo]) and np.array_equal(f[hi:], r[hi:])
            assert np.array_equal(f[:lo], n[:lo]) and np.array_equal(f[hi:], n[hi:])
            assert not np.array_equal(f, r) and not np.array_equal(f, n) and not np.array_equal(r, n)
            slo,shi=(60+s)*BIN,(60+s+length)*BIN
            third,blank=(outputs[x][channel] for x in ('third','blank'))
            assert np.array_equal(third[:slo],blank[:slo]) and np.array_equal(third[shi:],blank[shi:])
            assert not np.array_equal(third[slo:shi],blank[slo:shi])
            parts=(outputs['query'][channel][(60+q)*BIN:(60+q+length)*BIN], f[lo:hi], third[slo:shi])
            assert len({hashlib.sha256(a.tobytes()).digest() for a in parts})==3
    fingerprint = digest.hexdigest()
    for channels in outputs.values():
        channels['matched'] = fingerprint
    assert len({channels['matched'] for channels in outputs.values()}) == 1
    if truth is None:
        outputs = {key: outputs[key] for key in ('query', 'null', 'blank')}
    outputs.update(geometry=geometry.hexdigest(),truth=truth, energy_error=energy_error, spectrum_error=spectrum_error)
    return outputs


def _selftest():
    result = records(48, 'Real')
    print('PASS: index 48; energy error %.3g; spectrum error %.3g' %
          (result['energy_error'], result['spectrum_error']))


if __name__ == '__main__':
    _selftest()
