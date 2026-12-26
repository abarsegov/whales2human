"""Locked synthetic S4 waveform source; no file I/O or fitted parameters."""

import numpy as np


FS = 16000
N_SAMPLES = 120 * FS
FREQUENCIES = np.array([2700.0, 4050.0, 5450.0, 6800.0])


def record(f, i):
    """Return a deterministic matched-family waveform record.

    Draw order: period, offset, pulse spacings (including the final spacing
    crossing the end limit), pulse-by-band phases, all iid mark angles,
    receiver A noise, receiver B noise, background A, background B.
    Family selection consumes no randomness, preserving matched nuisance draws.
    """
    if not isinstance(f, (int, np.integer)) or f not in (0, 1, 2):
        raise ValueError("f must be an integer in 0..2")
    if not isinstance(i, (int, np.integer)) or not 0 <= i < 40:
        raise ValueError("i must be an integer in 0..39")
    f, i = int(f), int(i)
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122661, i])))
    period = int(rng.integers(48000, 60801))
    offset = int(rng.integers(0, period))

    center_list = []
    n = 512
    while n < N_SAMPLES - 512:
        center_list.append(n)
        n += int(rng.integers(720, 1121))
    centers = np.asarray(center_list, dtype=np.int64)
    phases = rng.uniform(0.0, 2.0 * np.pi, size=(centers.size, 4))
    iid_angles = rng.uniform(0.0, 2.0 * np.pi, size=centers.size)
    cycle = 2.0 * np.pi * ((centers + offset) % period) / period
    if f == 0:
        angles = (np.floor(cycle / (2.0 * np.pi / 8.0)) + 0.5) * (2.0 * np.pi / 8.0)
    elif f == 1:
        angles = cycle
    else:
        angles = iid_angles

    k = np.arange(-64, 65, dtype=np.int64)
    amplitudes = np.sqrt(1.0 + 0.9 * np.cos(angles[:, None] - np.arange(4) * np.pi / 2.0))
    carriers = np.cos(
        (2.0 * np.pi / FS) * k[None, :, None] * FREQUENCIES[None, None, :]
        + phases[:, None, :]
    )
    pulses = 0.09 * np.hanning(129)[None, :] * np.sum(carriers * amplitudes[:, None, :], axis=2)
    source = np.zeros(N_SAMPLES, dtype=np.float64)
    # Minimum center spacing is 720 samples; the 129-sample pulses never overlap.
    source[centers[:, None] + k[None, :]] = pulses
    sigma_a = 0.003 + 0.0002 * (i % 8)
    sigma_b = 1.1 * sigma_a
    a = source + rng.normal(0.0, sigma_a, size=N_SAMPLES)
    b = source + rng.normal(0.0, sigma_b, size=N_SAMPLES)
    bga = rng.normal(0.0, sigma_a, size=N_SAMPLES)
    bgb = rng.normal(0.0, sigma_b, size=N_SAMPLES)
    return dict(a=a, b=b, bga=bga, bgb=bgb, period=period, offset=offset, centers=centers)
