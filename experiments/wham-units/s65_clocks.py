"""S65 exact clock and native-overlap checks.

The clock is kept in integer ticks: one 16 kHz sample is 88,200 ticks.
No audio or model files are read by this module.
"""

from fractions import Fraction
from functools import lru_cache
import sys

import numpy as np


TICKS_PER_NATIVE = 88_200
RAW_RATE = 44_100
N_FRAMES = 575
N_SELECTED = 459
CROP_LENGTH = 160_000
SHIFTS = (0, 34, 6966, 7000, 7105, 7139)


@lru_cache(maxsize=6)
def derive_clock(shift):
    """Recompute in seconds, independent of the collector's frame slice."""
    if shift not in SHIFTS:
        raise ValueError("unsupported crop-origin shift")
    origin = Fraction(16_000 - shift, 16_000)
    centers = [origin + Fraction(384 + 768*j, RAW_RATE) for j in range(N_FRAMES)]
    eligible = [j for j,x in enumerate(centers) if 2 <= x < 10]
    assert len(eligible) == (460 if shift in (0,6966) else 459)
    indices = tuple(eligible[-N_SELECTED:])
    assert (indices[0],indices[-1]) == ((58,516) if shift < 1000 else (83,541))
    tick_rate = TICKS_PER_NATIVE*16_000
    times = [centers[j]*tick_rate for j in indices]
    assert all(x.denominator == 1 for x in times)
    expected = {0:0, 34:2998800, 6966:1200, 7000:3000000, 7105:12261000, 7139:15259800}[shift]
    for i,j in enumerate(indices):
        ref = 1 + Fraction(384 + 768*(58+i), RAW_RATE)
        assert (ref-centers[j])*tick_rate == expected
    return tuple(map(int,times)), indices


def verify_clock(shift, ticks):
    """Validate a 459-point absolute integer grid."""
    expected, indices = derive_clock(shift)
    got = tuple(ticks)
    if len(got) != N_SELECTED or got != expected:
        raise AssertionError("clock ticks differ from the locked exact grid")
    if any(isinstance(t, (bool, np.bool_)) or not isinstance(t, (int, np.integer))
           for t in got):
        raise AssertionError("clock values must be integer ticks")
    return True


def verify_crops(crops):
    """Check all fifteen pairwise native overlaps of the six crops."""
    array = np.asarray(crops)
    if array.shape != (6, CROP_LENGTH):
        raise AssertionError("expected six crops of length 160000")
    if not np.isfinite(array).all():
        raise AssertionError("crop contains non-finite samples")
    starts = tuple(16_000 - shift for shift in SHIFTS)
    for i in range(6):
        for j in range(i + 1, 6):
            left = max(starts[i], starts[j])
            right = min(starts[i] + CROP_LENGTH, starts[j] + CROP_LENGTH)
            if right <= left:
                raise AssertionError("crops have no native overlap")
            ai = slice(left - starts[i], right - starts[i])
            aj = slice(left - starts[j], right - starts[j])
            if not np.array_equal(array[i, ai], array[j, aj]):
                raise AssertionError("native overlap mismatch")
    return 15


def _fixtures():
    for shift in SHIFTS:
        ticks, indices = derive_clock(shift)
        assert len(ticks) == len(indices) == N_SELECTED
        assert indices[0:2] == ((58, 59) if shift < 1_000 else (83, 84))
        assert indices[-1] == (516 if shift < 1_000 else 541)
        assert verify_clock(shift, ticks)
    try:
        verify_clock(0, list(derive_clock(0)[0][:-1]) + [1])
    except AssertionError:
        pass
    else:
        raise AssertionError("corrupt clock was accepted")

    base = np.arange(16_000 + CROP_LENGTH, dtype=np.float64)
    crops = np.stack([base[16_000 - shift:16_000 - shift + CROP_LENGTH]
                      for shift in SHIFTS])
    assert verify_crops(crops) == 15
    bad = crops.copy()
    bad[3, 12_345] += 1
    try:
        verify_crops(bad)
    except AssertionError:
        pass
    else:
        raise AssertionError("corrupt overlap was accepted")
    try:
        verify_crops(np.full((6, CROP_LENGTH), np.nan))
    except AssertionError:
        pass
    else:
        raise AssertionError("non-finite crop was accepted")
    print("S65 fixtures: 6 clocks, 15 overlaps, corruption and edge vetoes passed")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        _fixtures()
    else:
        shift = int(sys.argv[1])
        ticks, indices = derive_clock(shift)
        verify_clock(shift, ticks)
        print(f"shift={shift} frames={indices[0]}..{indices[-1]} ticks={len(ticks)}")
