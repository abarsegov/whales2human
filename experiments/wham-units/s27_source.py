"""Deterministic, synthetic-only matched-energy source at 16 kHz."""
import hashlib

import numpy as np
from scipy import signal

EXPONENTS = (1,3,7,11,15,19)
FAMILIES = ('binary', *(f'p{k}' for k in EXPONENTS), 'noise')
SECTIONS = ((0,60),(60,100),(100,110))
RATE = 16000
BIN = 1600
N_BINS = 110
FIR = signal.firwin(257, [2000, 7500], pass_zero=False,
                    window='hamming', fs=RATE, scale=True)


def _rng(i, stream):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122727, i, stream])))


def _index(i):
    if isinstance(i, bool) or not isinstance(i, (int, np.integer)) or not 0 <= i <= 24:
        raise ValueError('i must be an integer in 0..24')


def latent(i):
    _index(i)
    rng = _rng(i,0)
    b,d = np.empty(N_BINS),np.empty(N_BINS)
    for lo,hi in SECTIONS:
        n = hi-lo
        signs = rng.permutation(np.repeat([-1.,1.],n//2))
        while True:
            v = rng.uniform(-1.,1.,n)
            for z in (-1.,1.):
                v[signs==z] -= v[signs==z].mean()
            v /= np.sqrt(np.mean(v*v))
            if np.max(abs(v))<=1.9:
                break
        b[lo:hi],d[lo:hi] = signs,v
    contrasts = {}
    for c,a in zip(FAMILIES[:-1],[0.,*(2.**(-k) for k in EXPONENTS)]):
        x = (.9/np.sqrt(3.))*(b+a*d)/np.sqrt(1.+a*a)
        assert np.array_equal(np.sign(x),b) and np.max(abs(x))<.95
        for lo,hi in SECTIONS:
            y = x[lo:hi]
            assert abs(y.mean())<1e-12 and abs(np.mean(y*y)-.27)<1e-12
            assert abs(np.mean(abs(y))/np.sqrt(np.mean(y*y))-1/np.sqrt(1+a*a))<1e-12
        assert len(np.unique(x[60:100]))==(2 if a==0 else 40)
        contrasts[c]=x
    return b,contrasts


def records(i):
    signs,contrasts = latent(i)
    rng = _rng(i, 1)
    offsets = rng.integers(-400, 401, size=N_BINS)
    phases = rng.uniform(0, 2*np.pi, size=(N_BINS, 2))
    gain = rng.uniform(0.60, 0.85)
    sigma = 0.003 + 0.0002*(i % 8)
    a = signal.convolve(_rng(i, 2).normal(0, sigma, N_BINS*BIN), FIR, mode='same')
    b = signal.convolve(_rng(i, 3).normal(0, 1.1*sigma, N_BINS*BIN), FIR, mode='same')
    digest = hashlib.sha256()
    for item in (offsets, phases, np.array([gain]), a, b, signs,
                 *(contrasts[k] for k in FAMILIES[:-1])):
        digest.update(np.ascontiguousarray(item).tobytes())
    window = np.hanning(129)
    t = np.arange(129, dtype=np.float64) / RATE
    waves = {c:{'a':a.copy(),'b':b.copy()} for c in FAMILIES}
    for j in range(N_BINS):
        low = signal.convolve(window*np.cos(2*np.pi*2700*t + phases[j, 0]), FIR, mode='full')
        high = signal.convolve(window*np.cos(2*np.pi*6800*t + phases[j, 1]), FIR, mode='full')
        low /= np.linalg.norm(low)
        high -= low*np.dot(low, high)
        high /= np.linalg.norm(high)
        center = j*BIN + 800 + int(offsets[j])
        start = center - 192
        sl = slice(start, start + 385)
        for case,pair in waves.items():
            for arr in pair.values():
                segment = arr[sl]
                segment -= low*np.dot(segment, low) + high*np.dot(segment, high)
                if case != 'noise':
                    z = contrasts[case][j]
                    segment += gain*(np.sqrt((1+z)/2)*low + np.sqrt((1-z)/2)*high)
    worst = 0.
    for key in ('a','b'):
        expected = np.sum(waves['noise'][key].reshape(N_BINS,BIN)**2,axis=1) + gain*gain
        for case,pair in waves.items():
            x = pair[key]
            assert np.all(np.isfinite(x)) and np.max(abs(x))<1
            if case!='noise':
                energy = np.sum(x.reshape(N_BINS,BIN)**2,axis=1)
                worst = max(worst,float(np.max(abs(energy-expected)/expected)))
    assert worst<1e-10
    return waves,digest.hexdigest(),worst
