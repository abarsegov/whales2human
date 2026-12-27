"""Independent S62 clean-pulse composition checks; no weights or file inputs."""
import numpy as np


# Equivalent to the specified 257-tap Hamming-window firwin bandpass.
_m = np.arange(257) - 128
TAPS = (.9375 * np.sinc(.9375 * _m) - .25 * np.sinc(.25 * _m)) * np.hamming(257)
TAPS /= np.sum(TAPS * np.cos(np.pi * .59375 * _m))


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _rng(draw, stream):
    return np.random.Generator(np.random.PCG64([26122762, draw, stream]))


def verify(d, wave, info, permutation):
    """Verify one supplied synthetic draw; return largest isolated DFT error.

    This function generates no study output and accesses no files. It checks
    full recordings, including noise and samples outside native pulse support.
    """
    _require(isinstance(d, (int, np.integer)) and not isinstance(d, bool)
             and 0 <= d <= 24, 'invalid draw')
    _require(isinstance(wave, np.ndarray) and wave.dtype == np.float64
             and wave.shape == (9, 2, 176000), 'invalid waveform shape/dtype')
    _require(np.isfinite(wave).all() and np.max(np.abs(wave)) < 1,
             'nonfinite or clipped waveform')
    _require(isinstance(info, list) and len(info) == 9, 'invalid metadata')
    _require(isinstance(permutation, list) and len(permutation) == 30
             and all(isinstance(j, (int, np.integer)) and not isinstance(j, bool)
                     for j in permutation), 'invalid permutation type')
    perm = np.asarray(permutation, dtype=np.int64)
    _require(np.array_equal(np.sort(perm), np.arange(30)), 'not a permutation')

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
    shuffle = _rng(d, 10)
    canonical = np.arange(30)
    for sign in (-1, 1):
        ids = np.flatnonzero(bits == sign)
        _require(len(ids) > 1, 'derangement group too small')
        for attempt in range(100):
            proposed = shuffle.permutation(ids)
            if np.all(proposed != ids):
                canonical[ids] = proposed
                break
        else:
            raise ValueError('derangement exhausted 100 attempts')
    _require(np.array_equal(perm, canonical), 'wrong canonical permutation')
    _require(np.all(perm != np.arange(30)) and
             np.array_equal(bits[perm], bits), 'permutation sign/derangement')
    z = np.stack((x, bits, bits[perm], sat, sat[perm], rank, arc, np.ones(30)))
    pars = _rng(d, 7)
    norm = float(pars.uniform(.60, .85))
    sigma = float(pars.uniform(.0030, .0044))
    phase = pars.uniform(0, 2 * np.pi, 30)
    phases = np.tile(phase, (8, 1))
    phases[2] = phase[perm]
    phases[4] = phase[perm]
    _require(positions[0] > 32512 and positions[-1] < 159488
             and np.all((np.diff(positions) >= 3000) &
                        (np.diff(positions) <= 4000)), 'native support schedule')
    for c, record in enumerate(info):
        _require(isinstance(record, dict) and set(record) == {'samples', 'labels'},
                 'metadata keys')
        samples = positions.tolist() if c < 8 else []
        labels = z[c].astype(int).tolist() if c < 3 else []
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
        # Explicit Hermitian spectrum and complex inverse transform, independently
        # of the source's real inverse FFT and numerical pulse normalization.
        spectrum = np.zeros((8, 30, 1024), dtype=np.complex128)
        spectrum[:, :, frequency] = positive
        spectrum[:, :, 1024 - frequency] = positive.conj()
        inverse = np.fft.ifft(spectrum, axis=-1)
        _require(np.max(np.abs(inverse.imag)) < 1e-13, 'nonreal reconstruction')
        expected = np.concatenate((inverse.real[:, :, 512:],
                                   inverse.real[:, :, :512]), axis=-1)
        _require(np.max(np.abs(isolated - expected)) < 1e-12,
                 'pulse phase or full waveform reconstruction')
        _require(np.max(np.abs(np.sum(isolated**2, axis=-1) - norm**2)) < 1e-11,
                 'pulse energy')
        _require(np.max(np.abs(isolated[4] - isolated[3, perm])) < 1e-12,
                 'Sat/Move permutation pair')
        _require(np.max(np.abs(isolated[2] - isolated[1, perm])) < 1e-12,
                 'Bits/Twin permutation pair')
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

