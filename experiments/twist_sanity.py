"""Deterministic checks on invented motion with known physical units."""
import math
import numpy as np

from twist_closure import G, L, BUDGET, closure
from twist_pressure import half


def example():
    # Inclination and uniform acceleration in units of g, pressure as depth.
    r, h, q = .8, -.6, .1
    a, b = (1+q)*h, (1+q)*r
    t = np.linspace(0, L, 10)
    measured = []
    for side in (-1, 1):
        p = 41.3 + side*3.6*t - .5*q*G*t*t
        samples = np.column_stack((np.full_like(t, a), np.full_like(t, b), p))
        amp, errors, passed = closure(t, samples[:, 1], math.sin(math.radians(.5)), r)
        assert passed
        measured.append(half(t, samples, amp, r, h, 12))
        assert np.allclose(measured[-1], half(t, samples, -amp, r, h, 6), rtol=0., atol=1e-12)
    depth, lo, witness, hi = sum(measured)
    assert abs(depth + q*G*L*L) < 1e-12 and abs(hi+depth) < 1e-12
    assert lo < witness < hi
    assert abs((hi-lo)-G*L**2*b*BUDGET**2/(2*r)) < 1e-12
    assert abs((depth+.01)+hi) > .0099
    print(f"known depth contrast {depth:.9f}, model high {hi:.9f}, band width {hi-lo:.9f}")
    print("PASS constant acceleration, speed and offset cancellation, sign, opposite profiles, band width")


if __name__ == "__main__":
    assert __debug__
    example()
