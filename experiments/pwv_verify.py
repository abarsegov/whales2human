"""Independent PWV-03 waveform measurement and synthetic checks."""

import numpy as np
from scipy.signal import butter, sosfilt


def measure(clip, shift):
    """Return held-channel and direction flags, peak index, and four lags."""
    if not isinstance(clip, np.ndarray) or clip.shape != (4, 3000):
        raise ValueError("clip must be an ndarray of shape (4, 3000)")
    if shift not in (0, 1100):
        raise ValueError("shift must be 0 or 1100 samples")
    sos = butter(4, (3000, 20000), fs=100000, btype="bandpass", output="sos")
    data = sosfilt(sos, clip.astype(np.float64), axis=1)
    nominal = 1000 + shift

    def rms(i):
        x = data[0, i - 15:i + 15]
        return float(np.sqrt(np.mean(x * x)))

    candidates = range(nominal - 100, nominal + 101)
    peak = max(candidates, key=rms)
    peak_rms = rms(peak)
    baseline = float(np.median([rms(i) for i in range(nominal - 800, nominal - 299)]))
    a_ok = np.isfinite(peak_rms) and np.isfinite(baseline) and baseline > 0 and peak_rms > 0 and peak_rms >= 3.5 * baseline
    template = data[0, peak - 120:peak + 120]
    template_norm = float(np.linalg.norm(template))
    lags = [0]
    passed = []
    for channel in range(1, 4):
        dots = []
        for lag in range(-32, 33):
            segment = data[channel, peak + lag - 120:peak + lag + 120]
            dots.append(float(np.dot(template, segment)))
        lag = int(np.argmax(dots)) - 32
        lags.append(lag)
        segment = data[channel, peak + lag - 120:peak + lag + 120]
        denom = template_norm * float(np.linalg.norm(segment))
        correlation = dots[lag + 32] / denom if denom > 0 else float('nan')
        passed.append(bool(np.isfinite(correlation) and correlation >= 0.60))
    held = bool(a_ok and passed[0] and passed[1])
    centered = np.array(lags, dtype=np.float64) - np.mean(lags)
    norm = float(np.linalg.norm(centered))
    direction = bool(held and passed[2] and 16 <= norm <= 22)
    return held, direction, peak, tuple(lags)


def _test(measure=measure):
    rng = np.random.default_rng(1403)
    pulse = rng.normal(size=80) * np.hanning(80)
    for shift in (0, 1100):
        for onset_offset in (-75, 0, 75):
            clip = rng.normal(0, 0.001, (4, 3000)).astype(np.float32)
            onset = 1000 + shift + onset_offset - 40
            expected = (0, 9, -9, 18)
            for ch, lag in enumerate(expected):
                clip[ch, onset + lag:onset + lag + len(pulse)] += pulse
            held, direction, peak, lags = measure(clip, shift)
            assert held and direction and lags == expected, (shift, onset_offset, peak, lags)
            assert abs(peak - (1000 + shift + onset_offset)) <= 50
            missing = clip.copy()
            missing[1] = 0
            assert not measure(missing, shift)[0]
            missing = clip.copy()
            missing[3] = 0
            assert measure(missing, shift)[0] and not measure(missing, shift)[1]
    assert not measure(np.zeros((4, 3000), dtype=np.float32), 0)[0]
    print('synthetic checks passed for', measure.__module__)


if __name__ == '__main__':
    _test()
