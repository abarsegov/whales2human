"""Independent S78 clean-pulse reconstruction audit."""

import numpy as np


_M = np.arange(257) - 128
TAPS = (.9375 * np.sinc(.9375 * _M) - .25 * np.sinc(.25 * _M)) * np.hamming(257)
TAPS /= np.sum(TAPS * np.cos(np.pi * .59375 * _M))

CASES = ('Ref', 'X', 'Rank', 'Flat', 'Match', 'Burst', 'Ring', 'Smooth', 'Sharp', 'Noise')
_DELTA = np.pi + np.array([np.pi / 8, -np.pi / 7, np.pi / 5, -np.pi / 6])
_PATTERN_REF = np.array([-1, -1, 1, 1])
_PATTERN_OTHER = np.array([-1, 1, 1, -1])


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _rng(draw, stream):
    return np.random.Generator(np.random.PCG64([26122778, draw, stream]))


def verify(d, wave, info):
    """Verify one supplied S78 draw and return its max reconstruction discrepancy."""
    _require(isinstance(d, (int, np.integer)) and not isinstance(d, bool)
             and 0 <= d <= 24, 'invalid draw')
    _require(isinstance(wave, np.ndarray) and wave.dtype == np.float64
             and wave.shape == (10, 2, 176000), 'invalid waveform shape/dtype')
    _require(np.isfinite(wave).all() and np.max(np.abs(wave)) < 1,
             'nonfinite or clipped waveform')
    _require(isinstance(info, list) and len(info) == 2, 'invalid metadata')
    _require(all(isinstance(rows, list) and len(rows) == 10 for rows in info),
             'invalid metadata rows')

    x = _rng(d, 1).permutation(np.repeat([-1, 1], 15))
    rank = np.empty(30)
    for sign in (-1, 1):
        ids = np.flatnonzero(x == sign)
        rank[ids] = sign * _rng(d, 4 + sign).permutation(np.arange(1, 30, 2)) / 30
    match = x * np.sqrt(899 / 2700)
    _require(x.sum() == 0 and np.array_equal(np.sign(rank), x)
             and np.array_equal(np.sign(match), x), 'invalid labels')
    _require(abs(np.mean(match ** 2) - np.mean(rank ** 2)) < 1e-15,
             'delay second moment')

    smooth = np.tanh(np.pi * rank)
    smooth *= np.sqrt((899 / 2700) / np.mean(smooth ** 2))
    order = np.argsort(rank)
    _require(abs(np.mean(smooth)) < 1e-15
             and abs(np.mean(smooth ** 2) - np.mean(rank ** 2)) < 1e-15
             and np.array_equal(np.sign(smooth), x)
             and np.all(np.diff(smooth[order]) > 0)
             and np.unique(smooth).size == 30,
             'smooth centering, second moment, ordering, signs, or distinctness')

    sharp = np.tanh(8 * np.pi * rank)
    sharp *= np.sqrt((899 / 2700) / np.mean(sharp ** 2))
    _require(abs(np.mean(sharp)) < 1e-15
             and abs(np.mean(sharp ** 2) - np.mean(rank ** 2)) < 1e-15
             and np.array_equal(np.sign(sharp), x)
             and np.all(np.diff(sharp[order]) >= 0)
             and np.unique(sharp).size > 2,
             'sharp centering, second moment, ordering, signs, or distinctness')

    theta = 2 * np.pi * (_rng(d, 30).permutation(30) + .25) / 30
    basis = np.array([[-1, 1, 1, -1], [-1, 1, -1, 1]])
    ring = 80 * np.sqrt(899 / 2700) * (np.cos(theta)[:, None] * basis[0] + np.sin(theta)[:, None] * basis[1])
    _require(np.max(np.abs(np.mean(ring ** 2, axis=0) - 80 ** 2 * np.mean(match ** 2))) < 1e-10,
             'ring and match second moments')
    coordinates = np.stack((ring @ basis[0], ring @ basis[1]), axis=1) / 4
    _require(np.max(np.abs(coordinates.mean(axis=0))) < 1e-12
             and np.linalg.matrix_rank(coordinates) == 2
             and np.max(np.abs(np.linalg.norm(coordinates, axis=1) - 80 * np.sqrt(899 / 2700))) < 1e-12,
             'ring is not a centered equal-radius rank-two circle')

    frequency = np.array([192, 256, 320, 384])[:, None] + np.arange(-24, 25)[None, :]
    k = np.arange(-24, 25)
    amplitude = np.cos(np.pi * k / 48) ** 2
    expected = np.zeros_like(wave)
    expected_pulses = np.empty((9, 2, 30, 1024), dtype=np.float64)

    for receiver in range(2):
        g = _rng(d, 100 * receiver + 0)
        samples = int(g.integers(35000, 36501)) + np.r_[0, np.cumsum(g.integers(2850, 3251, 29))]
        pars = _rng(d, 100 * receiver + 7)
        norm = float(pars.uniform(.60, .85))
        sigma = float(pars.uniform(.0030, .0044))
        phase = pars.uniform(0, 2 * np.pi, (30, 4))
        identity = np.arange(30) if receiver == 0 else _rng(d, 20).permutation(30)
        z = np.stack((x, x, rank, np.ones(30), match))[:, identity]
        _require(samples[0] > 32000 + 512 and samples[-1] < 160000 - 512,
                 'native support schedule')
        _require(np.all((np.diff(samples) >= 2850) & (np.diff(samples) <= 3250)),
                 'invalid sample spacing')

        rows = info[receiver]
        for c, record in enumerate(rows):
            _require(isinstance(record, dict) and set(record) == {'samples', 'labels', 'identity'},
                     'metadata keys')
            expected_labels = (x[identity].astype(int).tolist() if c in (0, 1, 4) else [])
            expected_samples = samples.tolist() if c != 9 else []
            expected_identity = identity.tolist() if c != 9 else []
            _require(record == dict(samples=expected_samples, labels=expected_labels,
                                    identity=expected_identity),
                     'metadata schedule, labels, or identity')
            if c in (0, 1, 4):
                _require(sum(record['labels']) == 0, 'unbalanced labels')
            _require(all(isinstance(v, (int, np.integer)) and not isinstance(v, bool)
                         for key in ('samples', 'labels', 'identity') for v in record[key]),
                     'metadata must contain integers')

        spectrum = np.zeros((9, 30, 1024), dtype=np.complex128)
        for case in range(5):
            pattern = _PATTERN_REF if case == 0 else _PATTERN_OTHER
            angle = (phase[None, :, :, None] + receiver * _DELTA[None, None, :, None]
                     - 2 * np.pi * k[None, None, None, :] * 80
                     * pattern[None, None, :, None] * z[case, :, None, None] / 1024)
            positive = amplitude[None, None, None, :] * np.exp(1j * angle)
            spectrum[case][:, frequency.ravel()] = positive.reshape(30, 196)
            spectrum[case][:, (1024 - frequency).ravel()] = positive.conj().reshape(30, 196)
        smooth_angle = (phase[:, :, None] + receiver * _DELTA[None, :, None]
                        - 2 * np.pi * k[None, None, :] * 80
                        * _PATTERN_OTHER[None, :, None] * smooth[identity, None, None] / 1024)
        smooth_positive = amplitude[None, None, :] * np.exp(1j * smooth_angle)
        spectrum[7][:, frequency.ravel()] = smooth_positive.reshape(30, 196)
        spectrum[7][:, (1024 - frequency).ravel()] = smooth_positive.conj().reshape(30, 196)
        sharp_angle = (phase[:, :, None] + receiver * _DELTA[None, :, None]
                       - 2 * np.pi * k[None, None, :] * 80
                       * _PATTERN_OTHER[None, :, None] * sharp[identity, None, None] / 1024)
        sharp_positive = amplitude[None, None, :] * np.exp(1j * sharp_angle)
        spectrum[8][:, frequency.ravel()] = sharp_positive.reshape(30, 196)
        spectrum[8][:, (1024 - frequency).ravel()] = sharp_positive.conj().reshape(30, 196)
        ring_angle = (phase[:, :, None] + receiver * _DELTA[None, :, None]
                      - 2 * np.pi * k[None, None, :] * ring[identity, :, None] / 1024)
        ring_positive = amplitude[None, None, :] * np.exp(1j * ring_angle)
        spectrum[6][:, frequency.ravel()] = ring_positive.reshape(30, 196)
        spectrum[6][:, (1024 - frequency).ravel()] = ring_positive.conj().reshape(30, 196)
        burst_phase = _rng(d, 100 * receiver + 9).uniform(0, 2 * np.pi, (30, 4, 49))
        burst_positive = amplitude[None, None, :] * np.exp(1j * burst_phase)
        spectrum[5][:, frequency.ravel()] = burst_positive.reshape(30, 196)
        spectrum[5][:, (1024 - frequency).ravel()] = burst_positive.conj().reshape(30, 196)
        pulses = np.roll(np.fft.ifft(spectrum, axis=2).real, 512, axis=2)
        n = np.arange(-512, 512)
        window = np.zeros(1024)
        inside = np.abs(n) <= 128
        window[inside] = np.cos(np.pi * n[inside] / 256) ** 2
        pulses[5] *= window
        pulses *= norm / np.linalg.norm(pulses, axis=2, keepdims=True)
        expected_pulses[:, receiver] = pulses
        for slot, t in enumerate(samples):
            expected[:9, receiver, t - 512:t + 512] = pulses[:, slot]

        noise = np.convolve(_rng(d, 100 * receiver + 8).normal(
            0, sigma * (1 + .1 * receiver), 176000), TAPS, mode='same')
        expected[:9, receiver] += noise[None]
        expected[9, receiver] = noise * (np.linalg.norm(expected[0, receiver]) /
                                          np.linalg.norm(noise))
        support = np.zeros(176000, dtype=bool)
        support[np.asarray(samples)[:, None] + np.arange(-512, 512)[None, :]] = True

        isolated = (wave[:9, receiver] - noise[None])[:,
                   np.asarray(samples)[:, None] + np.arange(-512, 512)[None, :]]
        _require(np.max(np.abs(isolated - expected_pulses[:, receiver])) < 1e-10,
                 'pulse timing or reconstruction')
        _require(np.max(np.abs(np.sum(isolated ** 2, axis=-1) - norm ** 2)) < 1e-10,
                 'pulse energy')
        magnitudes = np.abs(np.fft.fft(isolated, axis=-1))
        _require(np.max(np.abs(magnitudes[[0, 1, 2, 3, 4, 6, 7, 8]] - magnitudes[0:1])) < 1e-10,
                 'isolated DFT magnitudes')
        _require(np.max(np.abs(wave[:9, receiver, ~support] - noise[None, ~support])) < 1e-10,
                 'signal outside pulse support')
        _require(abs(np.sum(wave[9, receiver] ** 2) - np.sum(wave[0, receiver] ** 2)) < 1e-10,
                 'noise-only matched energy')

    discrepancy = float(np.max(np.abs(wave - expected)))
    _require(discrepancy < 1e-10, 'waveform reconstruction')
    return discrepancy
