"""Deterministic S10 synthetic acoustics; no fitted parameters or file I/O.

Indices 0..18 permit shuffle calibration only, 19..34 are test records,
and 35 is reserved for engineering. Truth uses interior-relative 100 ms
bins; it labels planned motif support, before bounded sample jitter.
"""

import hashlib
import numpy as np

FS = 16000
N_SAMPLES = 11 * FS
CAPACITY = 160
FREQUENCIES = np.array([2700., 4050., 5450., 6800.])
FAMILIES = ('repeat', 'shuffle', 'regular', 'smooth', 'noise')


def _rng(i, stream):
    return np.random.Generator(np.random.PCG64(
        np.random.SeedSequence([26122701, i, stream])))


def _hash_array(digest, value):
    value = np.ascontiguousarray(value)
    digest.update(str(value.dtype).encode('ascii'))
    digest.update(str(value.shape).encode('ascii'))
    digest.update(value.tobytes())


def _motif_centers(start, gaps, before, after):
    first = (60 + start) * 1600 + 800
    middle = first + np.r_[0, np.cumsum(gaps)] * 1600
    left, right = [], []
    t = int(middle[0])
    for gap in before:
        t -= int(gap) * 1600
        if t < 0:
            break
        left.append(t)
    t = int(middle[-1])
    for gap in after:
        t += int(gap) * 1600
        if t >= N_SAMPLES:
            break
        right.append(t)
    return np.asarray(left[::-1] + middle.tolist() + right, dtype=np.int64)


def record(i, name):
    """Return matched receivers, repeat-only truth and nuisance SHA256.

    Stream 0 selects K and the common motif ordering. Streams 1..4 each
    draw start, shuffle ordering, exterior gaps, parity, smooth parameters,
    offset, gain, fixed-capacity jitter/phases, then receiver A/B errors.
    Every family consumes exactly these same draws. Pulse marks attach by
    chronological pulse ordinal; repeat/shuffle have the same pulse count
    and endpoints, so their exterior samples are exactly identical.
    """
    if isinstance(i, (bool, np.bool_)) or not isinstance(i, (int, np.integer)):
        raise ValueError('i must be an integer in 0..35')
    i = int(i)
    if not 0 <= i <= 35 or name not in FAMILIES:
        raise ValueError('invalid index or family')
    if i <= 18 and name != 'shuffle':
        raise ValueError('calibration indices permit shuffle only')
    rng = _rng(i, 0)
    count = int(rng.integers(9, 13))
    third = count // 3
    bag = np.array([1] * third + [3] * third + [2] * (count - 2 * third),
                   dtype=np.int64)
    repeated = rng.permutation(bag)
    digest = hashlib.sha256(b'S10-source-v1\0')
    for value in (np.array([i, count], dtype=np.int64), bag, repeated):
        _hash_array(digest, value)
    a = np.empty((4, N_SAMPLES), dtype=np.float64)
    b = np.empty_like(a)
    truth = np.empty((4, 2), dtype=np.int64)
    kernel = np.arange(-64, 65, dtype=np.int64)
    carrier_base = (2. * np.pi / FS) * kernel[:, None] * FREQUENCIES
    window = np.hanning(129)
    sigma = .003 + .0002 * (i % 8)
    for s in range(4):
        rng = _rng(i, s + 1)
        start = int(rng.integers(1, 39 - 2 * count))
        shuffled = rng.permutation(bag)
        before = rng.integers(1, 4, size=CAPACITY, dtype=np.int64)
        after = rng.integers(1, 4, size=CAPACITY, dtype=np.int64)
        parity = int(rng.integers(0, 2))
        period = rng.uniform(3., 5.)
        phi = rng.uniform(0., 2. * np.pi)
        offset = int(rng.integers(-400, 401))
        gain = rng.uniform(.06, .10)
        jitter = rng.integers(-192, 193, size=CAPACITY, dtype=np.int64)
        phases = rng.uniform(0., 2. * np.pi, size=(CAPACITY, 4))
        error_a = rng.normal(0., sigma, N_SAMPLES)
        error_b = rng.normal(0., 1.1 * sigma, N_SAMPLES)
        for value in (np.array([start, parity, offset], dtype=np.int64),
                      shuffled, before, after,
                      np.array([period, phi, gain]), jitter, phases,
                      error_a, error_b):
            _hash_array(digest, value)
        truth[s] = (start, start + 2 * count + 1)
        if name in ('repeat', 'shuffle'):
            centers = _motif_centers(start,
                                    repeated if name == 'repeat' else shuffled,
                                    before, after)
        elif name == 'regular':
            centers = np.arange(800 + parity * 1600, N_SAMPLES, 3200,
                                dtype=np.int64)
        elif name == 'smooth':
            times = []
            t = .05
            while t < 11.:
                times.append(t)
                t += .2 + .09 * np.sin(2. * np.pi * t / period + phi)
            centers = np.rint(np.asarray(times) * FS).astype(np.int64)
        else:
            centers = np.empty(0, dtype=np.int64)
        if len(centers) > CAPACITY:
            raise RuntimeError('pulse capacity exceeded')
        centers = centers + offset + jitter[:len(centers)]
        keep = (centers >= 64) & (centers < N_SAMPLES - 64)
        selected_phases = phases[:len(centers)][keep]
        centers = centers[keep]
        source = np.zeros(N_SAMPLES, dtype=np.float64)
        pulses = gain * window[None, :] * np.cos(
            carrier_base[None, :, :] + selected_phases[:, None, :]).sum(axis=2)
        source[centers[:, None] + kernel] = pulses
        a[s] = source + error_a
        b[s] = source + error_b
    return dict(a=a, b=b, truth=truth if name == 'repeat' else None,
                matched_digest=digest.hexdigest())
