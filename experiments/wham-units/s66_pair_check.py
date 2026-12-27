"""Independent S66 clean-pulse composition checks; no weights or file inputs."""
import numpy as np


_m = np.arange(257) - 128
TAPS = (.9375 * np.sinc(.9375 * _m) - .25 * np.sinc(.25 * _m)) * np.hamming(257)
TAPS /= np.sum(TAPS * np.cos(np.pi * .59375 * _m))


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _rng(draw, stream):
    return np.random.Generator(np.random.PCG64([26122766, draw, stream]))


def _derangement(values, draw, stream):
    shuffle = _rng(draw, stream)
    result = np.arange(30)
    for sign in (-1, 1):
        ids = np.flatnonzero(values == sign)
        _require(len(ids) > 1, 'derangement group too small')
        for _ in range(100):
            proposed = shuffle.permutation(ids)
            if np.all(proposed != ids):
                result[ids] = proposed
                break
        else:
            raise ValueError('derangement exhausted 100 attempts')
    return result


def verify(d, wave, info, permutation):
    """Verify one supplied S66 synthetic draw; return largest isolated DFT error."""
    _require(isinstance(d, (int, np.integer)) and not isinstance(d, bool)
             and 0 <= d <= 24, 'invalid draw')
    _require(isinstance(wave, np.ndarray) and wave.dtype == np.float64
             and wave.shape == (9, 2, 176000), 'invalid waveform shape/dtype')
    _require(np.isfinite(wave).all() and np.max(np.abs(wave)) < 1,
             'nonfinite or clipped waveform')
    _require(isinstance(info, list) and len(info) == 9, 'invalid metadata')
    _require(isinstance(permutation, list) and len(permutation) == 2
             and all(isinstance(row, list) and len(row) == 30 for row in permutation)
             and all(isinstance(j, (int, np.integer)) and not isinstance(j, bool)
                     for row in permutation for j in row), 'invalid permutation type')
    perm = np.asarray(permutation, dtype=np.int64)
    _require(np.all([np.array_equal(np.sort(row), np.arange(30)) for row in perm]),
             'not a permutation')

    g = _rng(d, 0)
    start = int(g.integers(35000, 36501))
    gaps = g.integers(3000, 4001, size=29)
    positions = np.empty(30, dtype=np.int64)
    positions[0] = start
    for j in range(1, 30):
        positions[j] = positions[j - 1] + gaps[j - 1]
    x = _rng(d, 1).permutation(np.repeat([-1, 1], 15))
    rank = np.empty(30)
    for sign in (-1, 1):
        rank[x == sign] = (sign * _rng(d, 4 + sign).permutation(
            np.arange(1, 30, 2)) / 30)
    arc = np.sin(2 * np.pi * (2 * np.arange(30) / 30 + _rng(d, 6).random()))
    sat = np.tanh(4 * arc)
    bits = np.where(sat >= 0, 1, -1)
    canonical_x = _derangement(x, d, 11)
    canonical_bits = _derangement(bits, d, 10)
    _require(np.array_equal(perm[0], canonical_x) and
             np.array_equal(perm[1], canonical_bits), 'wrong canonical permutation')
    _require(np.all(perm != np.arange(30)) and
             np.array_equal(x[perm[0]], x) and np.array_equal(bits[perm[1]], bits),
             'permutation sign/derangement')
    z = np.stack((x, bits, rank, rank[perm[0]], sat, sat[perm[1]], np.ones(30),
                  bits * (.70 + (1. - .70)*_rng(d,12).random(30))))
    pars = _rng(d, 7)
    norm = float(pars.uniform(.60, .85))
    sigma = float(pars.uniform(.0030, .0044))
    phase = pars.uniform(0, 2 * np.pi, 30)
    phases = np.tile(phase, (8, 1))
    _require(positions[0] > 32512 and positions[-1] < 159488
             and np.all((np.diff(positions) >= 3000) &
                        (np.diff(positions) <= 4000)), 'native support schedule')
    for c, record in enumerate(info):
        _require(isinstance(record, dict) and set(record) == {'samples', 'labels'},
                 'metadata keys')
        samples = positions.tolist() if c < 8 else []
        labels = (x if c == 0 else bits).tolist() if c in (0, 1, 7) else []
        _require(record == dict(samples=samples, labels=labels),
                 'metadata schedule or labels')
        _require(all(isinstance(v, (int, np.integer)) and not isinstance(v, bool)
                     for v in record['samples'] + record['labels']),
                 'metadata must contain integers')

    _require(TAPS is not None, 'fixed S61 filter coefficients missing')
    offsets = np.arange(1024)
    locations = positions[:, None] + offsets[None, :] - 512
    support = np.zeros(176000, dtype=bool)
    support[locations.ravel()] = True
    frequency = np.arange(160, 417)
    k = frequency - 288
    worst = 0.0
    for channel in range(2):
        noise = np.convolve(_rng(d, 8 + channel).normal(
            0, sigma * (1 + .1 * channel), 176000), TAPS, mode='same')
        isolated = wave[:8, channel, locations] - noise[locations]
        _require(isolated.shape == (8, 30, 1024), 'isolated shape')
        _require(np.max(np.abs(wave[:8, channel, ~support] - noise[~support]))
                 < 1e-12, 'signal outside native support')
        amplitude = (.5 + .5 * np.cos(np.pi * k / 128)) * (1 + channel * k / 640)
        amplitude *= norm * np.sqrt(512) / np.linalg.norm(amplitude)
        angle = phases[:, :, None] - (2.5 * np.pi / 1024) * z[:, :, None] * k**2
        positive = (-1)**channel * amplitude * (np.cos(angle) + 1j * np.sin(angle))
        spectrum = np.zeros((8, 30, 1024), dtype=np.complex128)
        spectrum[:, :, frequency] = positive
        spectrum[:, :, 1024 - frequency] = positive.conj()
        inverse = np.fft.ifft(spectrum, axis=-1)
        _require(np.max(np.abs(inverse.imag)) < 1e-13, 'nonreal reconstruction')
        expected = np.concatenate((inverse.real[:, :, 512:], inverse.real[:, :, :512]), axis=-1)
        _require(np.max(np.abs(isolated - expected)) < 1e-12,
                 'pulse phase or full waveform reconstruction')
        _require(np.max(np.abs(np.sum(isolated**2, axis=-1) - norm**2)) < 1e-11,
                 'pulse energy')
        # Undo the fixed carrier at each slot before checking a moved chirp.
        bands = np.fft.rfft(isolated, axis=-1)[:, :, frequency]
        demod = bands * np.exp(-1j * phase[None, :, None])
        for a, b, idx in [(2, 3, 0), (4, 5, 1)]:
            _require(np.max(np.abs(demod[b] - demod[a, perm[idx]])) < 1e-11,
                     'moved parameter with unpermuted carrier')
        clean_energy = np.sum((wave[:8, channel] - noise)**2, axis=-1)
        _require(np.max(np.abs(clean_energy - 30 * norm**2)) < 1e-10,
                 'full recording clean energy')
        measured = np.abs(np.fft.fft(isolated, axis=-1))[:, :, :513]
        worst = max(worst, float(np.max(np.abs(measured - measured[0:1]))))
        _require(np.max(measured[:, :, :160]) < 1e-11 and
                 np.max(measured[:, :, 417:]) < 1e-11, 'spectral support')
        equalized = noise * (np.linalg.norm(wave[0, channel]) / np.linalg.norm(noise))
        _require(np.max(np.abs(wave[8, channel] - equalized)) < 1e-12,
                 'noise-only equalization waveform')
        _require(abs(np.sum(wave[8, channel]**2 - wave[0, channel]**2)) < 1e-10,
                 'noise-only matched energy')
    _require(worst < 1e-11, 'isolated pulse DFT magnitude')
    return worst
