"""S69 exact clocks and native-overlap checks.

This verifier is deliberately self-contained: it reads no audio or model files.
The eight crop origins are checked on the native 16 kHz sample grid, while
frame centres are reconstructed with exact rational arithmetic.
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
SHIFTS = (0, 1393, 1347, 1439, 7105, 8498, 8452, 8544)
START_INDICES = (58, 63, 63, 63, 83, 88, 88, 88)
PARTNER_OFFSET = 4


def _nearest_hop(value):
    """Round a rational hop coordinate to the nearest integer, ties upward."""
    q, r = divmod(value.numerator, value.denominator)
    return q + (2 * r >= value.denominator)


@lru_cache(maxsize=8)
def derive_clock(shift):
    """Recompute one 459-point absolute clock from exact crop geometry."""
    if shift not in SHIFTS:
        raise ValueError("unsupported crop-origin shift")
    position = SHIFTS.index(shift)
    start = START_INDICES[position]
    origin = Fraction(16_000 - shift, 16_000)
    centres = [origin + Fraction(384 + 768 * j, RAW_RATE)
               for j in range(N_FRAMES)]
    indices = tuple(range(start, start + N_SELECTED))
    assert indices[-1] < N_FRAMES

    # The requested slice is the nearest-hop slice for the first quartet;
    # each +7105-sample partner advances exactly 25 frame hops.
    if position < PARTNER_OFFSET:
        # Return as closely as possible to the reference center at j=58.
        distance = Fraction(shift, 16_000) / Fraction(768, RAW_RATE)
        assert start == 58 + _nearest_hop(distance)
    else:
        assert start == START_INDICES[position - PARTNER_OFFSET] + 25

    tick_rate = TICKS_PER_NATIVE * 16_000
    times = tuple(int(centres[j] * tick_rate) for j in indices)
    assert all((centres[j] * tick_rate).denominator == 1 for j in indices)
    return times, indices


def verify_clock(shift, ticks):
    """Validate a 459-point absolute integer clock."""
    expected, _ = derive_clock(shift)
    got = tuple(ticks)
    if len(got) != N_SELECTED or got != expected:
        raise AssertionError("clock ticks differ from the locked exact grid")
    if any(isinstance(t, (bool, np.bool_)) or not isinstance(t, (int, np.integer))
           for t in got):
        raise AssertionError("clock values must be integer ticks")
    return True


def verify_crops(crops):
    """Check all 28 pairwise native overlaps of the eight crops."""
    array = np.asarray(crops)
    if array.shape != (len(SHIFTS), CROP_LENGTH):
        raise AssertionError("expected eight crops of length 160000")
    if not np.isfinite(array).all():
        raise AssertionError("crop contains non-finite samples")
    starts = tuple(16_000 - shift for shift in SHIFTS)
    checked = 0
    for i in range(len(SHIFTS)):
        for j in range(i + 1, len(SHIFTS)):
            left = max(starts[i], starts[j])
            right = min(starts[i] + CROP_LENGTH, starts[j] + CROP_LENGTH)
            if right <= left:
                raise AssertionError("crops have no native overlap")
            ai = slice(left - starts[i], right - starts[i])
            aj = slice(left - starts[j], right - starts[j])
            if not np.array_equal(array[i, ai], array[j, aj]):
                raise AssertionError("native overlap mismatch")
            checked += 1
    assert checked == 28
    return checked


def _fixtures():
    for position, shift in enumerate(SHIFTS):
        ticks, indices = derive_clock(shift)
        assert len(ticks) == len(indices) == N_SELECTED
        assert indices[0] == START_INDICES[position]
        assert indices[-1] == START_INDICES[position] + N_SELECTED - 1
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
    assert verify_crops(crops) == 28
    bad = crops.copy()
    bad[7, 12_345] += 1
    try:
        verify_crops(bad)
    except AssertionError:
        pass
    else:
        raise AssertionError("corrupt overlap was accepted")
    try:
        verify_crops(np.full((len(SHIFTS), CROP_LENGTH), np.nan))
    except AssertionError:
        pass
    else:
        raise AssertionError("non-finite crop was accepted")
    print("S69 fixtures: 8 clocks, 28 overlaps, corruption and edge vetoes passed")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        _fixtures()
    else:
        shift = int(sys.argv[1])
        ticks, indices = derive_clock(shift)
        verify_clock(shift, ticks)
        print(f"shift={shift} frames={indices[0]}..{indices[-1]} ticks={len(ticks)}")
