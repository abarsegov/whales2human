"""Independent NumPy reconstruction and invariants for synthetic S81."""
import numpy as np

_M = np.arange(257) - 128
TAPS = (.9375 * np.sinc(.9375 * _M) - .25 * np.sinc(.25 * _M)) * np.hamming(257)
TAPS /= np.sum(TAPS * np.cos(np.pi * .59375 * _M))
CASES = ('Ref', 'Match', 'Swap', 'Phase', 'Back', 'Rank', 'Reverse', 'RPhase', 'RBack', 'Sharp', 'Flat', 'Burst', 'Noise')
_DELTA = np.pi + np.array([np.pi / 8, -np.pi / 7, np.pi / 5, -np.pi / 6])
_PATTERN_REF = np.array([-1, -1, 1, 1])
_PATTERN_OTHER = np.array([-1, 1, 1, -1])


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _rng(draw, stream):
    return np.random.Generator(np.random.PCG64([26122981, draw, stream]))


def verify(d, wave, info):
    """Check one S81 draw; return maximum absolute reconstruction error."""
    _require(isinstance(d, (int, np.integer)) and not isinstance(d, bool) and 0 <= d <= 24, 'invalid draw')
    _require(isinstance(wave, np.ndarray) and wave.dtype == np.float64 and wave.shape == (13, 2, 176000), 'wave shape/dtype')
    _require(np.isfinite(wave).all() and np.max(np.abs(wave)) < 1, 'nonfinite or clipped')
    _require(isinstance(info, list) and len(info) == 2 and all(isinstance(r, list) and len(r) == 13 for r in info), 'metadata rows')
    x = _rng(d, 1).permutation(np.repeat([-1, 1], 15))
    rank = np.empty(30)
    for sign in (-1, 1):
        ids = np.flatnonzero(x == sign)
        rank[ids] = sign * _rng(d, 4 + sign).permutation(np.arange(1, 30, 2)) / 30
    selected = _rng(d, 11).permutation(15)[:7]
    magnitude_index = (np.rint(30 * np.abs(rank)).astype(int) - 1) // 2
    flip = np.where(np.isin(magnitude_index, selected), -1, 1)
    swapped = x * flip
    match = x * np.sqrt(899 / 2700)
    sharp = np.tanh(8 * np.pi * rank)
    sharp *= np.sqrt((899 / 2700) / np.mean(sharp ** 2))
    _require(np.count_nonzero(flip == -1) == 14 and np.sum(swapped) == 0, 'signed swap count or balance')
    _require(np.array_equal(np.sign(rank), x) and abs(np.mean(rank ** 2) - 899 / 2700) < 1e-15, 'rank')
    _require(abs(np.mean(sharp)) < 1e-15 and abs(np.mean(sharp ** 2) - 899 / 2700) < 1e-15 and np.array_equal(np.sign(sharp), x) and np.all(np.diff(sharp[np.argsort(rank)]) >= 0) and np.unique(sharp).size > 2, 'sharp')
    k = np.arange(-24, 25)
    frequency = np.array([192, 256, 320, 384])[:, None] + k
    amplitude = np.cos(np.pi * k / 48) ** 2
    expected = np.zeros_like(wave)
    for v in range(2):
        g = _rng(d, 100 * v)
        samples = int(g.integers(35000, 36501)) + np.r_[0, np.cumsum(g.integers(2850, 3251, 29))]
        p = _rng(d, 100 * v + 7)
        norm = float(p.uniform(.60, .85))
        sigma = float(p.uniform(.0030, .0044))
        phase = p.uniform(0, 2 * np.pi, (30, 4))
        phase_new = _rng(d, 100 * v + 12).uniform(0, 2 * np.pi, (30, 4))
        identity = np.arange(30) if v == 0 else _rng(d, 20).permutation(30)
        _require(samples[0] > 32512 and samples[-1] < 159488 and np.all((np.diff(samples) >= 2850) & (np.diff(samples) <= 3250)), 'sample clock/support')
        _require(np.array_equal(np.sort(identity), np.arange(30)), 'identity permutation')
        for c, record in enumerate(info[v]):
            labels = (swapped if c == 2 else x)[identity].astype(int).tolist() if c in (0, 1, 2, 3, 4) else []
            _require(isinstance(record, dict) and record == dict(samples=samples.tolist() if c < 12 else [], identity=identity.tolist() if c < 12 else [], labels=labels), 'metadata')
            _require(all(isinstance(value, (int, np.integer)) and not isinstance(value, bool) for key in ('samples', 'identity', 'labels') for value in record[key]), 'metadata integer types')
        reverse = np.empty_like(rank)
        for side in (-1, 1):
            idx = np.flatnonzero(np.sign(rank) == side)
            ordered = idx[np.argsort(rank[idx])]
            reverse[ordered] = rank[ordered[::-1]]
        _require(np.all(np.sign(reverse)==x) and np.count_nonzero(reverse!=rank)==28, 'reverse')
        curves = [x, match, match * flip, match, match, rank, reverse, rank, rank, sharp, np.ones(30)]
        spectrum = np.zeros((12, 30, 1024), dtype=np.complex128)
        for c, curve in enumerate(curves):
            pattern = _PATTERN_REF if c == 0 else _PATTERN_OTHER
            ph = phase_new if c in (3, 7) else phase
            angle = (ph[:, :, None] + v * _DELTA[None, :, None] - 2 * np.pi * k[None, None, :] * 80 * pattern[None, :, None] * curve[identity, None, None] / 1024)
            positive = amplitude[None, None, :] * np.exp(1j * angle)
            spectrum[c, :, frequency.ravel()] = positive.reshape(30, 196).T
            spectrum[c, :, (1024 - frequency).ravel()] = positive.conj().reshape(30, 196).T
        burst_phase = _rng(d, 100 * v + 9).uniform(0, 2 * np.pi, (30, 4, 49))
        burst_positive = amplitude[None, None, :] * np.exp(1j * burst_phase)
        spectrum[11, :, frequency.ravel()] = burst_positive.reshape(30, 196).T
        spectrum[11, :, (1024 - frequency).ravel()] = burst_positive.conj().reshape(30, 196).T
        pulses = np.roll(np.fft.ifft(spectrum, axis=2).real, 512, axis=2)
        n = np.arange(-512, 512)
        window = np.zeros(1024)
        inside = np.abs(n) <= 128
        window[inside] = np.cos(np.pi * n[inside] / 256) ** 2
        pulses[11] *= window
        pulses *= norm / np.linalg.norm(pulses, axis=2, keepdims=True)
        _require(np.max(np.abs(pulses[11, :, ~inside])) == 0, 'burst support')
        for slot, t in enumerate(samples):
            expected[:12, v, t - 512:t + 512] = pulses[:, slot]
        noise = np.convolve(_rng(d, 100 * v + 8).normal(0, sigma * (1 + .1 * v), 176000), TAPS, mode='same')
        alternate = np.convolve(_rng(d, 100 * v + 13).normal(0, sigma * (1 + .1 * v), 176000), TAPS, mode='same')
        backgrounds = np.broadcast_to(noise, (12, 176000)).copy()
        backgrounds[[4, 8]] = alternate
        expected[:12, v] += backgrounds
        expected[12, v] = noise * (np.linalg.norm(expected[0, v]) / np.linalg.norm(noise))
        support = np.zeros(176000, dtype=bool)
        indices = samples[:, None] + np.arange(-512, 512)[None, :]
        support[indices] = True
        isolated = (wave[:12, v] - backgrounds)[:, indices]
        _require(np.max(np.abs(isolated - pulses)) < 1e-10, 'pulse timing or reconstruction')
        _require(np.max(np.abs(np.sum(isolated ** 2, axis=-1) - norm ** 2)) < 1e-10, 'pulse energy')
        mag = np.abs(np.fft.fft(isolated[:11], axis=-1))
        _require(np.max(np.abs(mag - mag[0:1])) < 1e-10, 'isolated spectra')
        _require(np.max(np.abs((wave[:12, v] - backgrounds)[:, ~support])) < 1e-10, 'background outside support')
        _require(abs(np.sum(wave[12, v] ** 2) - np.sum(wave[0, v] ** 2)) < 1e-10, 'noise matched energy')
    error = float(np.max(np.abs(wave - expected)))
    _require(error < 1e-10, 'waveform reconstruction')
    return error
