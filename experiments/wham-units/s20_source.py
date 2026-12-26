"""Deterministic, synthetic-only matched-energy source at 16 kHz."""
import hashlib

import numpy as np
from scipy import signal

FAMILIES = ('binary', 'phase', 'saturated', 'shuffle', 'noise')
RATE = 16000
BIN = 1600
N_BINS = 110
FIR = signal.firwin(257, [2000, 7500], pass_zero=False,
                    window='hamming', fs=RATE, scale=True)


def _rng(i, stream):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122720, i, stream])))


def _index(i):
    if isinstance(i, bool) or not isinstance(i, (int, np.integer)) or not 0 <= i <= 24:
        raise ValueError('i must be an integer in 0..24')


def _latent(i):
    _index(i)
    rng = _rng(i, 0)
    positive = 3 + rng.multinomial(8, [0.25] * 4)
    negative = 3 + rng.multinomial(8, [0.25] * 4)
    x = np.concatenate([np.full(n, v, dtype=np.float64)
                        for pair in zip(positive, negative)
                        for n, v in ((pair[0], 1), (pair[1], -1))])
    x = np.roll(x, int(rng.integers(0, 40)))
    magnitude = np.abs(np.fft.rfft(x))
    spectrum = np.zeros(21, dtype=np.complex128)
    spectrum[1:20] = magnitude[1:20] * np.exp(1j * rng.uniform(0, 2 * np.pi, 19))
    spectrum[20] = magnitude[20] * rng.choice([-1, 1])
    y = np.fft.irfft(spectrum, n=40)
    c = 0.95 / max(1.0, np.max(np.abs(y)))
    contrasts = {'binary': c*x, 'phase': c*y,
                 'saturated': c*np.tanh(4*y), 'shuffle': c*rng.permutation(x)}
    return x.astype(np.int64), contrasts


def latent(i):
    """Return the four 40-bin latent contrast vectors for record i."""
    return _latent(i)[1]


def record(i, case):
    """Generate one matched synthetic pair and its nuisance fingerprint."""
    _index(i)
    if case not in FAMILIES:
        raise ValueError('unknown family')
    labels, contrasts = _latent(i)
    rng = _rng(i, 1)
    offsets = rng.integers(-400, 401, size=N_BINS)
    phases = rng.uniform(0, 2*np.pi, size=(N_BINS, 2))
    gain = rng.uniform(0.60, 0.85)
    sigma = 0.003 + 0.0002*(i % 8)
    a = signal.convolve(_rng(i, 2).normal(0, sigma, N_BINS*BIN), FIR, mode='same')
    b = signal.convolve(_rng(i, 3).normal(0, 1.1*sigma, N_BINS*BIN), FIR, mode='same')
    digest = hashlib.sha256()
    for item in (offsets, phases, np.array([gain]), a, b, labels,
                 *(contrasts[k] for k in FAMILIES[:-1])):
        digest.update(np.ascontiguousarray(item).tobytes())
    window = np.hanning(129)
    t = np.arange(129, dtype=np.float64) / RATE
    for j in range(N_BINS):
        low = signal.convolve(window*np.cos(2*np.pi*2700*t + phases[j, 0]), FIR, mode='full')
        high = signal.convolve(window*np.cos(2*np.pi*6800*t + phases[j, 1]), FIR, mode='full')
        low /= np.linalg.norm(low)
        high -= low*np.dot(low, high)
        high /= np.linalg.norm(high)
        center = j*BIN + 800 + int(offsets[j])
        start = center - 192
        sl = slice(start, start + 385)
        for arr in (a, b):
            segment = arr[sl]
            segment -= low*np.dot(segment, low) + high*np.dot(segment, high)
            if case != 'noise':
                z = contrasts[case][(j-60) % 40]
                segment += gain*(np.sqrt((1+z)/2)*low + np.sqrt((1-z)/2)*high)
    energy_a = np.sum(a.reshape(N_BINS, BIN)**2, axis=1)
    energy_b = np.sum(b.reshape(N_BINS, BIN)**2, axis=1)
    return {'a': a, 'b': b, 'labels': labels if case == 'binary' else None,
            'matched': digest.hexdigest(), 'energy_a': energy_a, 'energy_b': energy_b}


def _selftest():
    i = 24
    x, values = _latent(i)
    assert np.sum(x == 1) == np.sum(x == -1) == 20
    assert np.count_nonzero(x != np.roll(x, 1)) == 8
    assert all(np.max(np.abs(v)) <= 0.95 + 1e-14 for v in values.values())
    assert np.allclose(np.abs(np.fft.rfft(values['binary'])),
                       np.abs(np.fft.rfft(values['phase'])), rtol=1e-12, atol=1e-12)
    assert np.allclose(np.fft.irfft(abs(np.fft.rfft(values['binary']))**2, n=40),
                       np.fft.irfft(abs(np.fft.rfft(values['phase']))**2, n=40), atol=1e-12)
    records = {k: record(i, k) for k in FAMILIES}
    assert len({r['matched'] for r in records.values()}) == 1
    for r in records.values():
        for channel in ('a', 'b'):
            assert r[channel].shape == (176000,) and r[channel].dtype == np.float64
            assert np.isfinite(r[channel]).all() and np.max(np.abs(r[channel])) < 1
    for k in FAMILIES[:-1]:
        for channel in ('a', 'b'):
            expected = records['noise']['energy_'+channel] + _rng_gain(i)**2
            assert np.max(np.abs(records[k]['energy_'+channel] - expected)/expected) < 1e-10
    assert 800 - 400 - 192 >= 0 and 800 + 400 + 192 < BIN
    print('PASS: index 24; latent, clock, matched energy, finite and peak checks')


def _rng_gain(i):
    rng = _rng(i, 1)
    rng.integers(-400, 401, size=N_BINS)
    rng.uniform(0, 2*np.pi, size=(N_BINS, 2))
    return rng.uniform(0.60, 0.85)


if __name__ == '__main__':
    _selftest()
