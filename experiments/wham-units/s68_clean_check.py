"""Independent S68 clean-pulse reconstruction audit."""

import numpy as np


_M = np.arange(257) - 128
TAPS = (.9375 * np.sinc(.9375 * _M) - .25 * np.sinc(.25 * _M)) * np.hamming(257)
TAPS /= np.sum(TAPS * np.cos(np.pi * .59375 * _M))

CASES = ('Ref', 'X', 'Bits', 'Scatter', 'Rank', 'Sat', 'Flat', 'Noise')
_DELTA = np.pi + np.array([np.pi / 8, -np.pi / 7, np.pi / 5, -np.pi / 6])
_PATTERN_REF = np.array([-1, -1, 1, 1])
_PATTERN_OTHER = np.array([-1, 1, 1, -1])


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _rng(draw, stream):
    return np.random.Generator(np.random.PCG64([26122768, draw, stream]))


def verify(d, wave, info):
    """Verify one supplied S68 draw and return its max pulse discrepancy."""
    _require(isinstance(d, (int, np.integer)) and not isinstance(d, bool)
             and 0 <= d <= 24, 'invalid draw')
    _require(isinstance(wave, np.ndarray) and wave.dtype == np.float64
             and wave.shape == (8, 2, 176000), 'invalid waveform shape/dtype')
    _require(np.isfinite(wave).all() and np.max(np.abs(wave)) < 1,
             'nonfinite or clipped waveform')
    _require(isinstance(info, list) and len(info) == 8, 'invalid metadata')

    g = _rng(d, 0)
    samples = int(g.integers(35000, 36501)) + np.r_[0, np.cumsum(g.integers(3000, 4001, 29))]
    x = _rng(d, 1).permutation(np.repeat([-1, 1], 15))
    rank = np.empty(30)
    for sign in (-1, 1):
        ids = np.flatnonzero(x == sign)
        rank[ids] = sign * _rng(d, 4 + sign).permutation(np.arange(1, 30, 2)) / 30
    arc = np.sin(2 * np.pi * (2 * np.arange(30) / 30 + _rng(d, 6).random()))
    sat = np.tanh(4 * arc)
    bits = np.where(sat >= 0, 1, -1)
    scatter = bits * _rng(d, 12).uniform(.70, 1., 30)
    z = np.stack((x, x, bits, scatter, rank, sat, np.ones(30)))

    pars = _rng(d, 7)
    norm = float(pars.uniform(.60, .85))
    sigma = float(pars.uniform(.0030, .0044))
    phase = pars.uniform(0, 2 * np.pi, (30, 4))
    _require(samples[0] > 32000 + 512 and samples[-1] < 160000 - 512,
             'native support schedule')
    _require(np.all((np.diff(samples) >= 3000) & (np.diff(samples) <= 4000)),
             'invalid sample spacing')
    _require(x.sum() == 0 and np.array_equal(np.sign(rank), x),
             'invalid labels')

    for c, record in enumerate(info):
        _require(isinstance(record, dict) and set(record) == {'samples', 'labels'},
                 'metadata keys')
        expected_samples = samples.tolist() if c != 7 else []
        expected_labels = (np.sign(z[c]).astype(int).tolist() if c < 4 else [])
        _require(record == dict(samples=expected_samples, labels=expected_labels),
                 'metadata schedule or labels')
        _require(all(isinstance(v, (int, np.integer)) and not isinstance(v, bool)
                     for v in record['samples'] + record['labels']),
                 'metadata must contain integers')

    frequency = np.array([192, 256, 320, 384])[:, None] + np.arange(-24, 25)[None, :]
    k = np.arange(-24, 25)
    amplitude = np.cos(np.pi * k / 48) ** 2
    clean = np.zeros((8, 2, 176000), dtype=np.float64)
    expected_pulses = np.empty((7, 2, 30, 1024), dtype=np.float64)
    for receiver in range(2):
        spectrum = np.zeros((7, 30, 1024), dtype=np.complex128)
        for case in range(7):
            pattern = _PATTERN_REF if case == 0 else _PATTERN_OTHER
            angle = (phase[None, :, :, None]
                     + receiver * _DELTA[None, None, :, None]
                     - 2 * np.pi * k[None, None, None, :] * 80
                     * pattern[None, None, :, None] * z[case, :, None, None] / 1024)
            positive = amplitude[None, None, None, :] * np.exp(1j * angle)
            spectrum[case][:, frequency.ravel()] = positive.reshape(30, 196)
            spectrum[case][:, (1024 - frequency).ravel()] = positive.conj().reshape(30, 196)
        pulses = np.roll(np.fft.ifft(spectrum, axis=2).real, 512, axis=2)
        pulses *= norm / np.linalg.norm(pulses, axis=2, keepdims=True)
        expected_pulses[:7, receiver] = pulses
        for slot, t in enumerate(samples):
            clean[:7, receiver, t - 512:t + 512] = pulses[:, slot]

    noise = np.stack([
        np.convolve(_rng(d, 8 + receiver).normal(0, sigma * (1 + .1 * receiver), 176000),
                    TAPS, mode='same')
        for receiver in range(2)
    ])
    expected = clean + noise[None]
    for receiver in range(2):
        expected[7, receiver] = noise[receiver] * (
            np.linalg.norm(expected[0, receiver]) / np.linalg.norm(noise[receiver]))

    support = np.zeros(176000, dtype=bool)
    support[np.asarray(samples)[:, None] + np.arange(-512, 512)[None, :]] = True
    discrepancy = float(np.max(np.abs(wave - expected)))
    _require(discrepancy < 1e-10, 'waveform reconstruction')
    _require(np.max(np.abs(wave[7] - expected[7])) < 1e-10,
             'noise-only waveform reconstruction')
    _require(np.max(np.abs(wave[:7, :, ~support] - noise[None, :, ~support])) < 1e-10,
             'signal outside pulse support')

    isolated = (wave[:7] - noise[None])[:, :, np.asarray(samples)[:, None] + np.arange(-512, 512)[None, :]]
    _require(np.max(np.abs(isolated - expected_pulses[:7])) < 1e-10,
             'pulse timing or reconstruction')
    _require(np.max(np.abs(np.sum(isolated ** 2, axis=-1) - norm ** 2)) < 1e-10,
             'pulse energy')
    magnitudes = np.abs(np.fft.fft(isolated, axis=-1))
    _require(np.max(np.abs(magnitudes - magnitudes[0:1])) < 1e-10,
             'isolated DFT magnitudes')
    clean_energy = np.sum((wave[:7] - noise[None]) ** 2, axis=-1)
    _require(np.max(np.abs(clean_energy - 30 * norm ** 2)) < 1e-10,
             'total clean energy')
    _require(abs(np.sum(wave[7] ** 2, axis=(1,)) - np.sum(wave[0] ** 2, axis=(1,))).max() < 1e-10,
             'noise-only matched energy')
    return discrepancy
