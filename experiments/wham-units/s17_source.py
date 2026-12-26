"""Deterministic matched synthetic source for S17; no unit readout."""
import hashlib

import numpy as np
from scipy import signal

RATE = 16000
BIN = 1600
COUNT = 110
LENGTH = 176000
FIR = signal.firwin(257, [2000, 7500], pass_zero=False,
                    window='hamming', fs=RATE, scale=True)


def _rng(i, stream):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122717, i, stream])))


def records(i):
    """Return matched waveforms and source checks for index 0..24 (24 is engineering)."""
    if isinstance(i, bool) or not isinstance(i, (int, np.integer)) or not 0 <= i <= 24:
        raise ValueError('i must be an integer in 0..24')
    z = _rng(i, 0).uniform(-0.9, 0.9, COUNT)
    rng = _rng(i, 1)
    offsets = rng.integers(-400, 401, size=COUNT)
    phases = rng.uniform(0, 2*np.pi, size=(COUNT, 2))
    gain = rng.uniform(0.6, 0.85)
    grid = np.arange(COUNT)*BIN + 800 + offsets
    rng = _rng(i, 2)
    d = rng.integers(-800, 801, size=54)
    deviations = rng.permutation(np.r_[d, -d, 0])
    free = np.r_[grid[0], grid[0] + np.cumsum(BIN + deviations)]
    assert len(deviations) == 109 and deviations.sum() == 0
    assert len(grid) == len(free) == COUNT and free[-1] - free[0] == 109*BIN
    assert not np.array_equal(grid, free)
    for centers in (grid, free):
        assert np.min(np.diff(centers)) >= 800
        assert centers[0] - 192 >= 0 and centers[-1] + 192 < LENGTH
    empty = int(np.count_nonzero(np.bincount(free // BIN, minlength=COUNT)[60:100] == 0))
    sigma = 0.003 + 0.0002*(i % 8)
    background = signal.convolve(_rng(i, 3).normal(0, sigma, LENGTH), FIR, mode='same')
    digest = hashlib.sha256()
    for item in (np.array([i], dtype=np.int64), z, offsets, phases, np.array([gain]),
                 d, deviations, grid, free, np.array([sigma]), background):
        digest.update(np.ascontiguousarray(item).tobytes())
    window = np.hanning(129)
    t = np.arange(129, dtype=np.float64)/RATE
    atoms = []
    for j in range(COUNT):
        pairs = []
        for frequencies in ((2700, 6800), (3150, 6350)):
            low = signal.convolve(window*np.cos(2*np.pi*frequencies[0]*t + phases[j, 0]), FIR, mode='full')
            high = signal.convolve(window*np.cos(2*np.pi*frequencies[1]*t + phases[j, 1]), FIR, mode='full')
            low /= np.linalg.norm(low)
            high -= low*np.dot(low, high)
            high /= np.linalg.norm(high)
            assert abs(np.dot(low, high)) < 1e-12
            pairs.append((low, high))
        atoms.append(pairs)
    waves = {}
    error = 0.0
    for geometry, centers in (('grid', grid), ('free', free)):
        noise = background.copy()
        for j, center in enumerate(centers):
            sl = slice(int(center)-192, int(center)+193)
            matrix = np.column_stack([atom for pair in atoms[j] for atom in pair])
            q, r = np.linalg.qr(matrix, mode='reduced')
            assert np.min(np.abs(np.diag(r))) > 1e-10
            noise[sl] -= q @ (q.T @ noise[sl])
            assert np.max(np.abs(q.T @ noise[sl])) < 1e-12
        waves[geometry+'_noise'] = noise
        for pair_index, pair_name in enumerate(('old', 'new')):
            for sign, sign_name in ((1, 'pos'), (-1, 'neg')):
                wave = noise.copy()
                for j, center in enumerate(centers):
                    sl = slice(int(center)-192, int(center)+193)
                    low, high = atoms[j][pair_index]
                    wave[sl] += gain*(np.sqrt((1+sign*z[j])/2)*low + np.sqrt((1-sign*z[j])/2)*high)
                    expected = gain**2 + np.dot(noise[sl], noise[sl])
                    error = max(error, abs(np.dot(wave[sl], wave[sl])-expected)/expected)
                waves[f'{geometry}_{pair_name}_{sign_name}'] = wave
    assert error < 1e-10
    assert all(w.shape == (LENGTH,) and w.dtype == np.float64 and np.isfinite(w).all()
               and np.max(np.abs(w)) < 1 for w in waves.values())
    assert len({hashlib.sha256(w.tobytes()).digest() for w in waves.values()}) == 10
    return {'waves': waves, 'matched': digest.hexdigest(), 'error': error, 'empty': empty}


if __name__ == '__main__':
    result = records(24)
    print('PASS: engineering index 24; error={:.3g}; empty={}'.format(result['error'], result['empty']))
