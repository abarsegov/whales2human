"""Deterministic synthetic matched-energy source with continuous level changes."""
import hashlib
import numpy as np
from scipy import signal

RATE = 16000
BIN = 1600
N_BINS = 110
FAMILIES = ('sharp', 'twin', 'broad', 'flat', 'noise')
FIR = signal.firwin(257, [2000, 7500], pass_zero=False,
                    window='hamming', fs=RATE, scale=True)


def _rng(i, stream):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122714, i, stream])))


def _values(centers, times, levels, halfwidth):
    z = np.full(centers.shape, levels[0], dtype=np.float64)
    for t, old, new in zip(times, levels[:-1], levels[1:]):
        if halfwidth == 0:
            z[centers >= t] = new
        else:
            after = centers >= t + halfwidth
            inside = (centers > t - halfwidth) & ~after
            u = (centers[inside] - (t - halfwidth)) / (2.0 * halfwidth)
            z[inside] = old + (new - old) * (3*u*u - 2*u*u*u)
            z[after] = new
    return z


def records(i):
    """Generate five matched receiver pairs and the event metadata for index i."""
    if isinstance(i, bool) or not isinstance(i, (int, np.integer)) or not 0 <= i <= 43:
        raise ValueError('i must be an integer in 0..43')
    rng = _rng(i, 0)
    k = int(rng.integers(2, 5))
    edges = np.sort(rng.choice(np.arange(5, 36 - 8*(k-1)), size=k, replace=False)) + 8*np.arange(k)
    times = (60 + edges)*BIN + rng.integers(-128, 129, size=k)
    levels = np.empty(k + 1, dtype=np.float64)
    levels[0] = rng.uniform(-.85, .85)
    for n in range(1, k+1):
        while True:
            candidate = rng.uniform(-.85, .85)
            if abs(candidate - levels[n-1]) >= .65:
                levels[n] = candidate
                break
    rng = _rng(i, 1)
    offsets = rng.integers(-400, 401, size=N_BINS)
    phases = rng.uniform(0, 2*np.pi, size=(N_BINS, 2))
    gain = float(rng.uniform(.60, .85))
    centers = np.arange(N_BINS)*BIN + 800 + offsets
    zs = {'sharp': _values(centers, times, levels, 0),
          'twin': _values(centers, times, levels, 64),
          'broad': _values(centers, times, levels, 6400),
          'flat': np.full(N_BINS, levels[0], dtype=np.float64)}
    clearance = int(np.min(np.abs(centers[:, None] - times[None, :]) - 192 - 64))
    assert 2 <= k <= 4 and np.all((edges >= 1) & (edges <= 39))
    assert np.all(np.diff(edges) >= 9) and np.all(np.abs(levels) <= .85)
    assert np.all(np.abs(np.diff(levels)) >= .65) and clearance > 0
    assert np.array_equal(zs['sharp'], zs['twin']) and not np.array_equal(zs['sharp'], zs['broad'])
    sigma = .003 + .0002*(i % 8)
    backgrounds = [signal.convolve(_rng(i, stream).normal(0, scale*sigma, N_BINS*BIN), FIR, mode='same')
                   for stream, scale in ((2, 1), (3, 1.1))]
    digest = hashlib.sha256()
    for item in (edges, times, levels, offsets, phases, np.array([gain, sigma]), *backgrounds,
                 *(zs[name] for name in FAMILIES[:-1])):
        digest.update(np.ascontiguousarray(item).tobytes())
    fingerprint = digest.hexdigest()
    result = {name: {'a': backgrounds[0].copy(), 'b': backgrounds[1].copy(), 'matched': fingerprint}
              for name in FAMILIES}
    window = np.hanning(129)
    t = np.arange(129, dtype=np.float64) / RATE
    for j, center in enumerate(centers):
        low = signal.convolve(window*np.cos(2*np.pi*2700*t + phases[j, 0]), FIR, mode='full')
        high = signal.convolve(window*np.cos(2*np.pi*6800*t + phases[j, 1]), FIR, mode='full')
        low /= np.linalg.norm(low)
        high -= low*np.dot(low, high)
        high /= np.linalg.norm(high)
        sl = slice(int(center)-192, int(center)+193)
        for name in FAMILIES:
            for channel in ('a', 'b'):
                segment = result[name][channel][sl]
                segment -= low*np.dot(segment, low) + high*np.dot(segment, high)
                if name != 'noise':
                    z = zs[name][j]
                    segment += gain*(np.sqrt((1+z)/2)*low + np.sqrt((1-z)/2)*high)
    energy_error = 0.0
    for channel in ('a', 'b'):
        assert np.array_equal(result['sharp'][channel], result['twin'][channel])
        assert not np.array_equal(result['sharp'][channel], result['broad'][channel])
        expected = np.sum(result['noise'][channel].reshape(N_BINS, BIN)**2, axis=1) + gain**2
        for name in FAMILIES:
            arr = result[name][channel]
            assert arr.shape == (N_BINS*BIN,) and arr.dtype == np.float64
            assert np.isfinite(arr).all() and np.max(np.abs(arr)) < 1
            if name != 'noise':
                actual = np.sum(arr.reshape(N_BINS, BIN)**2, axis=1)
                energy_error = max(energy_error, float(np.max(np.abs(actual-expected)/expected)))
    assert energy_error < 1e-10
    result.update(edges=edges, times=times, levels=levels, gain=gain,
                  energy_error=energy_error, clearance=clearance)
    return result


def _selftest():
    r = records(43)
    print('PASS: index 43; clearance=%d samples; max energy error=%.3g' %
          (r['clearance'], r['energy_error']))


if __name__ == '__main__':
    _selftest()
