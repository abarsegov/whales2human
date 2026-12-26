"""Small numerical verifier for the four-channel past-flank construction."""

import numpy as np
from scipy.signal.windows import tukey


_N = 128
_FS = 16_000.0
_LO, _HI = 16, 60
_BINS = np.arange(_LO, _HI + 1)
_FREQUENCIES = np.fft.rfftfreq(_N, d=1.0 / _FS)[_BINS]
_SPLITS = ((0, 1, 2, 3), (0, 2, 1, 3), (0, 3, 1, 2))


def _spectrum(raw):
    raw = np.asarray(raw)
    if raw.shape != (_N, 4):
        raise ValueError("raw data must have shape (128, 4)")
    return np.fft.rfft(raw * tukey(_N, alpha=0.5)[:, None], axis=0)[_BINS]


def response(delay, flanks):
    """Return the 45-by-4 response template for two raw past flanks.

    ``delay`` is in seconds and has one entry per channel.  ``flanks`` is a
    pair of real (or complex) arrays, each with shape ``(128, 4)``.
    """
    delay = np.asarray(delay)
    if delay.shape != (4,):
        raise ValueError("delay must have shape (4,)")
    if len(flanks) != 2:
        raise ValueError("flanks must contain two arrays")

    h = np.exp(-2j * np.pi * _FREQUENCIES[:, None] * delay[None, :])
    aligned = [_spectrum(flank) * np.conj(h) for flank in flanks]
    out = np.empty((_BINS.size, 4), dtype=np.complex128)

    for center in range(_BINS.size):
        left = max(0, center - 2)
        right = min(_BINS.size, center + 3)
        columns = []
        for spectrum in aligned:
            z = spectrum[left:right].T
            trace = float(np.sum(np.abs(z) ** 2))
            if trace > 0.0:
                # SVD of these normalized columns is equivalent to the
                # principal eigenvector of the averaged trace-normalized
                # outer-product matrices (the common factor is immaterial).
                columns.append(z / np.sqrt(trace))
        if columns:
            u, _, _ = np.linalg.svd(np.hstack(columns), full_matrices=False)
            vector = u[:, 0]
        else:
            vector = np.zeros(4, dtype=np.complex128)
            vector[0] = 1.0
        out[center] = 2.0 * vector * h[center]
    return out


def _pair_score(y, a, b):
    numerator = 0.0
    denominator = 0.0
    for i, j, k, ell in _SPLITS:
        uij = y[:, i] * a[:, j] - y[:, j] * a[:, i]
        ukl = y[:, k] * a[:, ell] - y[:, ell] * a[:, k]
        gij = b[:, i] * a[:, j] - b[:, j] * a[:, i]
        gkl = b[:, k] * a[:, ell] - b[:, ell] * a[:, k]
        left = uij * gkl
        right = ukl * gij
        numerator += np.sum(np.abs(left - right) ** 2)
        denominator += np.sum(np.abs(left) ** 2 + np.abs(right) ** 2)
    if denominator == 0.0:
        return float("-inf")
    return float(1.0 - numerator / denominator)


def scores(clip, a, b):
    """Return scores for cancelling ``a`` then ``b``, and in reverse."""
    y = _spectrum(clip)
    a = np.asarray(a)
    b = np.asarray(b)
    expected = (_BINS.size, 4)
    if a.shape != expected or b.shape != expected:
        raise ValueError("templates must have shape (45, 4)")
    return _pair_score(y, a, b), _pair_score(y, b, a)
