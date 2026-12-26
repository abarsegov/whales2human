"""Deterministic S6 synthetic sources; no evaluation, file I/O, or fitting.

Indices 0..7 are calibration hold records, 8..23 are test records, and 24 is
reserved exclusively for engineering checks. All clocks span the full record;
the eight disjoint pieces are formed only after continuous synthesis.
"""

import hashlib

import numpy as np


NAMES = ('five', 'eight', 'diffusion', 'hold', 'iid', 'noise', 'jitter')
FS = 16000
N_SAMPLES = 80 * FS
FREQUENCIES = np.array([2700.0, 4050.0, 5450.0, 6800.0])
RATE = -np.log(0.75) / 0.1


def _rng(i, stream):
    return np.random.Generator(
        np.random.PCG64(np.random.SeedSequence([26122681, i, stream]))
    )


def record(name, i):
    """Return a, b, truth, and matched_digest for one matched synthetic record.

    Stream IDs are locked: 0 timing, 1 carrier phases, 2 receiver A, 3 receiver
    B, 4 renewal indicators, 5 renewal marks, 6 orientation, 7 angular jitter,
    8 Brownian increments, and 9 iid pulse angles. Family selection cannot
    affect nuisance draws. The digest encodes centers as little-endian int64,
    then phases, A noise, and B noise as little-endian float64, in C order.
    """
    if not isinstance(name, str) or name not in NAMES:
        raise ValueError("name must be one of NAMES")
    if not isinstance(i, (int, np.integer)) or isinstance(i, (bool, np.bool_)) or not 0 <= i <= 24:
        raise ValueError("i must be an integer in 0..24; 24 is engineering only")
    i = int(i)
    timing = _rng(i, 0)
    center_list = []
    n = 512
    while n < N_SAMPLES - 512:
        center_list.append(n)
        n += int(timing.integers(720, 1121))
    centers = np.asarray(center_list, dtype=np.int64)
    phases = _rng(i, 1).uniform(0.0, 2.0 * np.pi, size=(centers.size, 4))
    sigma = 0.003 + 0.0002 * (i % 8)
    noise_a = _rng(i, 2).normal(0.0, sigma, size=N_SAMPLES)
    noise_b = _rng(i, 3).normal(0.0, 1.1 * sigma, size=N_SAMPLES)
    digest = hashlib.sha256()
    for array, dtype in ((centers, '<i8'), (phases, '<f8'),
                         (noise_a, '<f8'), (noise_b, '<f8')):
        digest.update(np.asarray(array, dtype=dtype).tobytes(order='C'))

    bin_centers = (np.arange(8, dtype=np.int64)[:, None] * 160000
                   + 800 + 1600 * np.arange(50, 90, dtype=np.int64)[None, :])
    times = np.union1d(centers, bin_centers.ravel())
    gaps = np.diff(times).astype(np.float64) / FS
    pulse_locations = np.searchsorted(times, centers)
    bin_locations = np.searchsorted(times, bin_centers)
    refresh = np.empty(times.size, dtype=bool)
    refresh[0] = True
    refresh[1:] = _rng(i, 4).random(gaps.size) < -np.expm1(-RATE * gaps)
    dwell = np.cumsum(refresh, dtype=np.int64) - 1
    count = int(dwell[-1]) + 1
    marks = _rng(i, 5).random(count)
    orientation = _rng(i, 6).uniform(0.0, 2.0 * np.pi)
    truth = None

    if name in ('five', 'eight', 'jitter'):
        states = np.floor((5 if name == 'five' else 8) * marks).astype(np.int64)
        angles = orientation + 2.0 * np.pi * states[dwell] / (5 if name == 'five' else 8)
        if name == 'jitter':
            angles += _rng(i, 7).normal(0.0, np.pi / 32.0, size=count)[dwell]
        else:
            truth = states[dwell[bin_locations]]
        pulse_angles = angles[pulse_locations]
    elif name == 'hold':
        pulse_angles = orientation + 2.0 * np.pi * marks[dwell[pulse_locations]]
    elif name == 'diffusion':
        angles = np.empty(times.size, dtype=np.float64)
        angles[0] = orientation
        angles[1:] = orientation + np.cumsum(
            _rng(i, 8).normal(size=gaps.size) * np.sqrt(2.0 * RATE * gaps)
        )
        pulse_angles = angles[pulse_locations]
    elif name == 'iid':
        pulse_angles = _rng(i, 9).uniform(0.0, 2.0 * np.pi, size=centers.size)

    source = np.zeros(N_SAMPLES, dtype=np.float64)
    if name != 'noise':
        k = np.arange(-64, 65, dtype=np.int64)
        amplitudes = np.sqrt(
            1.0 + 0.9 * np.cos(pulse_angles[:, None] - np.arange(4) * np.pi / 2.0)
        )
        carriers = np.cos(
            (2.0 * np.pi / FS) * k[None, :, None] * FREQUENCIES[None, None, :]
            + phases[:, None, :]
        )
        pulses = (0.09 * np.hanning(129)[None, :]
                  * np.sum(carriers * amplitudes[:, None, :], axis=2))
        source[centers[:, None] + k[None, :]] = pulses
    return dict(a=(source + noise_a).reshape(8, 160000),
                b=(source + noise_b).reshape(8, 160000),
                truth=truth, matched_digest=digest.hexdigest())
