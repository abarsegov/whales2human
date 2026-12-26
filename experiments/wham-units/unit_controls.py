"""Frozen transition metrics and conservative 16 kHz copy screening."""
import numpy as np
from scipy.signal import correlate


def boundaries(labels):
    """Return 1-based gaps; a 40-bin interior has 39 possible gaps."""
    x = np.asarray(labels)
    if x.shape != (40,):
        raise ValueError('Expected 40 state labels')
    return tuple(int(i) for i in np.flatnonzero(x[:-1] != x[1:]) + 1)


def match(a, b):
    """Maximize count, minimize total lag, then choose lexicographic pairs."""
    a, b = tuple(sorted(a)), tuple(sorted(b))
    if len(set(a)) != len(a) or len(set(b)) != len(b):
        raise ValueError('Boundary indices must be unique')
    if any(i < 1 or i > 39 for i in a + b):
        raise ValueError('Boundary indices must lie in 1..39')
    n, m = len(a), len(b)
    # Each suffix stores its full optimal tuple, making residual ties explicit.
    dp = [[(0, 0, ()) for _ in range(m + 1)] for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            candidates = [dp[i + 1][j], dp[i][j + 1]]
            if abs(a[i] - b[j]) <= 1:
                count, lag, pairs = dp[i + 1][j + 1]
                candidates.append((count + 1, lag + abs(a[i] - b[j]),
                                   ((a[i], b[j]),) + pairs))
            dp[i][j] = min(candidates, key=lambda x: (-x[0], x[1], x[2]))
    return dp[0][0][2]


def _counts(a, b):
    """Vectorized ordered greedy maximum cardinalities for boundary masks."""
    n = len(a)
    # Sorted gap lists with an out-of-range sentinel; no window joins.
    x = np.sort(np.where(a, np.arange(1, 40), 100), axis=1)
    y = np.sort(np.where(b, np.arange(1, 40), 100), axis=1)
    x = np.pad(x, ((0, 0), (0, 1)), constant_values=100)
    y = np.pad(y, ((0, 0), (0, 1)), constant_values=100)
    i = np.zeros(n, dtype=np.int64)
    j = i.copy()
    result = i.copy()
    rows = np.arange(n)
    for _ in range(78):
        u, v = x[rows, i], y[rows, j]
        active = (u < 100) & (v < 100)
        if not active.any():
            break
        paired = active & (np.abs(u - v) <= 1)
        result += paired
        i += paired | (active & (u < v - 1))
        j += paired | (active & (v < u - 1))
    return result


def component(ref, alt):
    """Pool boundary counts within a component, with fixed-label agreement."""
    ref, alt = np.asarray(ref), np.asarray(alt)
    if ref.ndim != 2 or ref.shape[1:] != (40,) or ref.shape != alt.shape or not len(ref):
        raise ValueError('Expected nonempty equally shaped (n, 40) label arrays')
    a, b = ref[:, 1:] != ref[:, :-1], alt[:, 1:] != alt[:, :-1]
    nr, na = int(a.sum()), int(b.sum())
    total = nr + na
    matched = int(_counts(a, b).sum())
    f1 = 2.0 * matched / total if total else 0.0
    shift = np.mean([2.0 * _counts(a, np.roll(b, s, axis=1)).sum() / total
                     if total else 0.0 for s in range(10, 30)])
    return dict(f1=f1, shift=float(shift), excess=float(f1-shift),
                agree=float(np.mean(ref == alt)), matches=matched, nref=nr, nalt=na)


def _spectra(x):
    if len(x) < 16000:
        return np.empty((0, 32))
    frames = np.lib.stride_tricks.sliding_window_view(x, 16000)[::4000]
    freq = np.fft.rfftfreq(16000, 1 / 16000)
    edges = np.linspace(2000, 7500, 33)
    output = []
    # Chunk FFTs so long recordings do not allocate all overlapping spectra.
    for start in range(0, len(frames), 64):
        power = np.abs(np.fft.rfft(frames[start:start+64] * np.hanning(16000))) ** 2
        bands = np.stack([power[:, (freq >= edges[k]) & (freq < edges[k+1])].sum(axis=1)
                          for k in range(32)], axis=1)
        z = np.log(np.maximum(bands, 1e-12))
        z -= z.mean(axis=1, keepdims=True)
        norm = np.linalg.norm(z, axis=1, keepdims=True)
        output.append(np.divide(z, norm, out=np.zeros_like(z), where=norm > 0))
    return np.concatenate(output)


def _spectral_copy(a, b):
    a, b = _spectra(a), _spectra(b)
    # Four successive spectral matches must share the same block lag.
    for lag in range(-len(a) + 4, len(b) - 3):
        ia, ib = max(0, -lag), max(0, lag)
        size = min(len(a)-ia, len(b)-ib)
        good = np.sum(a[ia:ia+size] * b[ib:ib+size], axis=1) >= 0.98
        if len(good) >= 4 and np.any(good[:-3] & good[1:-2] & good[2:-1] & good[3:]):
            return True
    return False


def _waveform_copy(grid, free):
    if min(len(grid), len(free)) < 16000:
        return False
    # Center globally first to reduce cancellation in rolling variances.
    free = free - free.mean()
    sums = np.concatenate(([0.0], np.cumsum(free)))
    squares = np.concatenate(([0.0], np.cumsum(free * free)))
    sums = sums[16000:] - sums[:-16000]
    energy = np.maximum(0, squares[16000:] - squares[:-16000] - sums*sums/16000)
    for start in range(0, len(grid)-15999, 4000):
        template = grid[start:start+16000].copy()
        template -= template.mean()
        norm = np.dot(template, template)
        if norm == 0:
            continue
        cross = correlate(free, template, mode='valid', method='fft')
        # Correct the tiny nonzero residual template mean after floating point centering.
        cross -= sums * template.sum() / 16000
        valid = energy > 0
        if np.any(np.abs(cross[valid]) >= 0.98 * np.sqrt(norm * energy[valid])):
            return True
    return False


def duplicate(a, b):
    """Screen mono float arrays sampled at 16 kHz; flags merge conservatively."""
    a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
    if a.ndim != 1 or b.ndim != 1 or not len(a) or not len(b):
        raise ValueError('Expected nonempty mono arrays')
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError('Nonfinite samples')
    exact = bool(np.array_equal(a, b))
    spectral = bool(_spectral_copy(a, b))
    waveform = bool(_waveform_copy(a, b) or _waveform_copy(b, a))
    return dict(exact=exact, spectral=spectral, waveform=waveform,
                linked=exact or spectral or waveform)
