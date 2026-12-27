"""Small, dependency-free (apart from NumPy) clock and layout verifier."""

from fractions import Fraction
from functools import lru_cache

import numpy as np


K = (0, 101, 99, 103, 27, 128, 126, 130)
_RATE = 88200 * 16000


def _round_half_up(value: Fraction) -> int:
    return (value.numerator * 2 + value.denominator) // (2 * value.denominator)


@lru_cache(maxsize=8)
def derive_clock(k):
    """Return the 459 frame indices and their exact integer clock ticks."""
    if k not in K:
        raise ValueError("unexpected k")
    start = 22 + _round_half_up(Fraction(k * 441, 768))
    indices = tuple(range(start, start + 459))
    values = tuple(
        (
            (
                Fraction(24000 - 160 * k, 16000)
                + Fraction(384 + 768 * j, 44100)
            )
            * _RATE
        )
        for j in indices
    )
    assert all(t.denominator == 1 for t in values)
    return tuple(map(int, values)), indices


def verify_clock(k, ticks):
    """Check an exact clock sequence for one permitted k."""
    expected, _ = derive_clock(k)
    actual=tuple(ticks)
    if actual != expected or not all(isinstance(t,(int,np.integer)) for t in actual):
        raise ValueError("invalid frame centers")
    return True


def verify_layout(samples, converted=False):
    """Undo the prescribed translations and compare all 16 variants.

    ``samples`` is (setting, k-in-K-order, time), with native float64 or
    converted float32 samples.  The returned ``different`` counts raw value
    differences after alignment; ``worst`` is their largest absolute size.
    """
    a = np.asarray(samples)
    dtype = np.dtype(np.float32 if converted else np.float64)
    length = 441000 if converted else 160000
    unit = 441 if converted else 160
    if a.shape != (2, 8, length) or a.dtype != dtype:
        raise ValueError("bad sample shape or dtype")
    if not np.all(np.isfinite(a)):
        raise ValueError("non-finite samples")

    left = (1 * unit, 18 * unit)
    right = (981 * unit, 998 * unit)
    core_ref = (25 * unit, 849 * unit)
    core = a[0, 0, core_ref[0] : core_ref[1]]
    if np.all(core == core[0]):
        raise ValueError("constant core")
    if np.array_equal(a[0, 0, left[0] : left[1]], a[0, 0, right[0] : right[1]]):
        raise ValueError("indistinguishable edges")

    def align(row, setting, k):
        selected = np.zeros(length, dtype=bool)
        bg = row[0] if converted else 0.
        out = np.full(length,bg,dtype=dtype)
        c0, c1 = (25 + k) * unit, (849 + k) * unit
        out[core_ref[0] : core_ref[1]] = row[c0:c1]
        selected[c0:c1] = True
        if setting == 0:
            out[left[0] : left[1]] = row[left[0] : left[1]]
            out[right[0] : right[1]] = row[right[0] : right[1]]
        else:
            out[left[0] : left[1]] = row[right[0] : right[1]]
            out[right[0] : right[1]] = row[left[0] : left[1]]
        selected[left[0] : left[1]] = True
        selected[right[0] : right[1]] = True
        if np.any(row[~selected] != bg):
            raise ValueError("non-background samples")
        return out

    reference = align(a[0, 0], 0, K[0])
    different = 0
    worst = 0.0
    for setting in range(2):
        for position, k in enumerate(K):
            aligned = align(a[setting, position], setting, k)
            delta = np.abs(aligned - reference)
            different += int(np.count_nonzero(delta != 0))
            if delta.size:
                worst = max(worst, float(delta.max()))
            if converted:
                if np.any(delta > 1e-7) or np.any((delta>0) & (np.nextafter(reference,aligned)!=aligned)):
                    raise ValueError("converted values exceed one ULP")
            elif np.any(delta != 0):
                raise ValueError("native layout mismatch")
    return {"different": different, "worst": worst}


if __name__ == "__main__":
    for k in K:
        ticks, indices = derive_clock(k)
        assert len(ticks) == len(indices) == 459
        assert verify_clock(k, ticks)
        assert indices[0] == 22 + _round_half_up(Fraction(k * 441, 768))

    rng = np.random.default_rng(71)
    native = np.zeros((2, 8, 160000), dtype=np.float64)
    native[:, :, 1 * 160 : 18 * 160] = 1.0
    native[:, :, 981 * 160 : 998 * 160] = 2.0
    core = rng.standard_normal(824 * 160)
    for setting in range(2):
        for position, k in enumerate(K):
            lo, hi = (25 + k) * 160, (849 + k) * 160
            native[setting, position, lo:hi] = core
            if setting:
                native[setting, position, 1 * 160 : 18 * 160] = 2.0
                native[setting, position, 981 * 160 : 998 * 160] = 1.0
    assert verify_layout(native) == {"different": 0, "worst": 0.0}
    converted = np.zeros((2, 8, 441000), dtype=np.float32)
    converted[:, :, 1 * 441 : 18 * 441] = 1.0
    converted[:, :, 981 * 441 : 998 * 441] = 2.0
    core32 = rng.standard_normal(824 * 441).astype(np.float32)
    for setting in range(2):
        for position, k in enumerate(K):
            lo, hi = (25 + k) * 441, (849 + k) * 441
            converted[setting, position, lo:hi] = core32
            if setting:
                converted[setting, position, 1 * 441 : 18 * 441] = 2.0
                converted[setting, position, 981 * 441 : 998 * 441] = 1.0
    assert verify_layout(converted, converted=True)["worst"] <= 1e-7
    assert derive_clock(0)[0][0] == 24000*88200 + 45*768*16000
    bad=converted.copy()
    bad[0,4,26*441+27*441]=np.float32(.0625)
    for _ in range(2):
        bad[1,4,26*441+27*441]=np.nextafter(bad[1,4,26*441+27*441],np.float32(10.))
    with np.testing.assert_raises(ValueError):
        verify_layout(bad,True)
    converted += np.float32(.00017)
    assert verify_layout(converted,True)['different']==0
    point=26*441+27*441
    ref=converted[1,4,point]
    converted[1,4,point]=np.nextafter(np.nextafter(ref,np.float32(10.)),np.float32(10.))
    with np.testing.assert_raises(ValueError):
        verify_layout(converted,True)
    with np.testing.assert_raises(ValueError):
        verify_clock(0, np.asarray(derive_clock(0)[0])+1)
    print("PASS S71 rational clocks, translations, edge swaps, centering and corruption vetoes")
