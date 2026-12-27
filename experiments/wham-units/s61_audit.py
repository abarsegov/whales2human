"""Independent synthetic-only S61 numerical audit implementations."""

import numpy as np
from scipy import linalg, signal

TICKS_PER_SAMPLE = 88200


def _rounded_sample(tick):
    """Integer arithmetic implements nearest rounding with even ties."""
    q, r = divmod(int(tick), TICKS_PER_SAMPLE)
    if 2 * r > TICKS_PER_SAMPLE or (2 * r == TICKS_PER_SAMPLE and q % 2):
        q += 1
    return q


def native(wave, ticks, origin):
    """Return absolute event ticks and high-minus-low time centroids."""
    wave = np.asarray(wave, dtype=np.float64)
    ticks = np.asarray(ticks, dtype=np.int64)
    if wave.shape != (160000,) or ticks.shape != (459,):
        raise ValueError("Expected 160000 waveform samples and 459 ticks")
    if not np.all(np.isfinite(wave)) or np.any(np.diff(ticks) <= 0):
        raise ValueError("Expected finite waveform and increasing ticks")
    first = _rounded_sample(ticks[0]) - int(origin)
    last = _rounded_sample(ticks[-1]) - int(origin)
    if not 0 <= first <= last < len(wave):
        raise ValueError("Grid centers must lie in crop")
    energy = signal.fftconvolve(wave * wave, signal.windows.hann(513, sym=True), mode="same")
    # FFT roundoff can introduce negative values into a nonnegative convolution.
    energy = np.maximum(energy, 0.0)
    segment = energy[first:last + 1]
    average = float(np.mean(segment))
    if average <= 0:
        return [], np.empty(0, dtype=np.float64)
    eligible = np.flatnonzero(segment >= 4.0 * average) + first
    # Sorting once and suppressing candidates differs from repeated argmax.
    order = np.lexsort((eligible, -energy[eligible]))
    chosen = []
    for candidate in eligible[order]:
        candidate = int(candidate)
        if all(abs(candidate - previous) > 800 for previous in chosen):
            chosen.append(candidate)
    chosen.sort()
    bands = []
    for bounds in ((2500, 4500), (4500, 6500)):
        kernel = signal.firwin(257, bounds, window="hamming", pass_zero=False,
                               scale=True, fs=16000)
        bands.append(signal.fftconvolve(wave, kernel, mode="same"))
    values = []
    for center in chosen:
        lo, hi = max(0, center - 640), min(len(wave), center + 641)
        relative = np.arange(lo, hi, dtype=np.float64) - center
        centroids = []
        for band in bands:
            power = band[lo:hi] ** 2
            total = float(np.sum(power))
            centroids.append(float(np.dot(relative, power) / total) if total else 0.0)
        values.append(centroids[1] - centroids[0])
    times = [(center + int(origin)) * TICKS_PER_SAMPLE for center in chosen]
    return times, np.asarray(values, dtype=np.float64)


def contrast(frames, ticks, times):
    """Pool two separately normalized Gaussian lobes per event."""
    frames = np.asarray(frames, dtype=np.float64)
    ticks = np.asarray(ticks, dtype=np.int64)
    if frames.ndim != 2 or frames.shape[0] != 459 or ticks.shape != (459,):
        raise ValueError("Expected 459 grid rows")
    result = np.empty((len(times), frames.shape[1]), dtype=np.float64)
    for row, time in enumerate(times):
        # Subtract as Python integers before float conversion.
        tau = np.asarray([int(t) - int(time) for t in ticks], dtype=np.float64)
        tau /= 16 * TICKS_PER_SAMPLE
        keep = np.flatnonzero(np.abs(tau) <= 45.0)
        if len(keep) == 0:
            raise ValueError("Event has no grid support within 45 ms")
        coordinates = tau[keep]
        local = frames[keep]
        means = []
        for center in (-12.0, 12.0):
            weights = np.exp(-0.5 * ((coordinates - center) / 10.0) ** 2)
            weights /= weights.sum()
            means.append(np.sum(local * weights[:, None], axis=0))
        result[row] = means[1] - means[0]
    return result


def audit_axis(gram, axis):
    """Assert leading centered principal-coordinate properties; allow sign/ties."""
    gram = np.asarray(gram, dtype=np.float64)
    axis = np.asarray(axis, dtype=np.float64)
    if gram.ndim != 2 or gram.shape[0] != gram.shape[1] or axis.shape != (len(gram),):
        raise ValueError("Expected square Gram and matching axis")
    if not np.all(np.isfinite(gram)) or not np.all(np.isfinite(axis)):
        raise ValueError("Expected finite inputs")
    np.testing.assert_allclose(gram, gram.T, rtol=1e-10, atol=1e-12)
    n = len(axis)
    if n == 0:
        return True
    centered = gram - gram.mean(axis=0)[None, :] - gram.mean(axis=1)[:, None] + gram.mean()
    centered = (centered + centered.T) / 2
    leading = float(linalg.eigh(centered, subset_by_index=[n - 1, n - 1],
                               eigvals_only=True, driver="evr")[0])
    if n < 10 or leading <= 1e-16:
        np.testing.assert_array_equal(axis, np.zeros(n))
        return True
    squared_norm = float(axis @ axis)
    np.testing.assert_allclose(squared_norm, leading, rtol=2e-7, atol=1e-22)
    norm = np.sqrt(leading)
    assert abs(float(axis.sum())) <= 2e-7 * norm * np.sqrt(n), "Axis is not centered"
    residual = np.linalg.norm(centered @ axis - leading * axis)
    assert residual <= 2e-7 * max(np.linalg.norm(centered, ord="fro"), leading) * norm, "Axis is not leading eigenvector"
    return True


if __name__ == "__main__":
    assert [_rounded_sample(t) for t in (44100, 132300, -44100, -132300)] == [0, 2, 0, -2]
    origin = 9000
    ticks = (origin + np.arange(459, dtype=np.int64) * 320) * TICKS_PER_SAMPLE
    wave = np.zeros(160000, dtype=np.float64)
    times, values = native(wave, ticks, origin)
    assert times == [] and values.size == 0
    wave[30000] = 1.0
    times, values = native(wave, ticks, origin)
    assert times == [(origin + 30000) * TICKS_PER_SAMPLE]
    np.testing.assert_allclose(values, 0, atol=1e-10)
    frames = np.ones((459, 3), dtype=np.float32)
    np.testing.assert_allclose(contrast(frames, ticks, times), 0, atol=1e-15)
    ramp = ((ticks - ticks[0]) / (16 * TICKS_PER_SAMPLE)).astype(np.float64)
    assert contrast(ramp[:, None], ticks, [int(ticks[200])])[0, 0] > 0
    assert contrast(frames, ticks, []).shape == (0, 3)
    assert audit_axis(np.empty((0, 0)), np.empty(0))
    assert audit_axis(np.eye(9), np.zeros(9))
    assert audit_axis(np.zeros((10, 10)), np.zeros(10))
    x = np.arange(12, dtype=np.float64) - 5.5
    assert audit_axis(np.outer(x, x), x)
    assert audit_axis(np.outer(x, x), -x)
    try:
        audit_axis(np.outer(x, x), x * 0.5)
    except AssertionError:
        pass
    else:
        raise AssertionError("Incorrect axis scale was accepted")
    print("PASS: manufactured native, pooling, integer clocks, and Gram-axis checks")
