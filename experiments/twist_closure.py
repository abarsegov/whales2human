"""TWC-01. Continuous opposing twists with exact velocity and position closure."""
from functools import lru_cache
import math

import numpy as np

from twist_check import verify

G = 9.80665
L = .90
BUDGET = .010
RATE_LIMIT = 10.
KNOTS = np.array([0., .12, .33, .54, .72, L])


@lru_cache(None)
def nodes(order):
    return np.polynomial.legendre.leggauss(order)


def grid(t, order):
    """Split at both the interpolation and pulse boundaries."""
    assert t[0] == 0 and t[-1] >= L and np.all(np.diff(t) > 0)
    ends = np.union1d(KNOTS, t[t < L])
    half = np.diff(ends)[:, None]/2
    z, w = nodes(order)
    x = ends[:-1, None] + half*(z+1)
    return x.ravel(), (half*w).ravel()


def basis(x):
    q = np.clip((x[:, None]-KNOTS[:-1])/np.diff(KNOTS), 0., 1.)
    s = q*q*(3-2*q)
    return np.column_stack((1-s[:, 0], s[:, 1]-s[:, 2], s[:, 3]-s[:, 4]))


def moments(t, b):
    # Cubic basis times linear b times 1 or t has degree at most five.
    x, w = grid(t, 3)
    v = w * np.interp(x, t, b)
    return np.stack((v, v*x)) @ basis(x)


def envelope(amp, r):
    peak = np.max(abs(amp))
    if peak >= 1:
        return math.inf, math.inf
    cost = 2*r*math.sin(math.asin(peak)/2)
    slope = 1.5 * max(abs(amp)/np.array([.12, .21, .18]))
    return cost, math.degrees(slope / math.sqrt(1-peak**2))


def closure(t, b, central, r):
    """Outward half-interval. The left half is traversed in reverse."""
    assert np.min(b) > 0
    mat = moments(t, b)
    assert np.linalg.det(mat[:, 1:]) > 0
    amp = np.r_[central, np.linalg.solve(mat[:, 1:], -central*mat[:, 0])]
    exact = np.asarray(verify(t, b, amp))
    assert np.max(abs(mat@amp - exact)) < 1e-12
    i, j = exact
    dv = 2*G*abs(i)
    dx = 2*G*max(abs(j), abs(L*i-j))
    cost, rate = envelope(amp, r)
    accepted = cost <= BUDGET+1e-10 and rate <= RATE_LIMIT and max(dv, dx) < 1e-9
    return amp, (cost, rate, dv, dx), accepted


def synthetic():
    # Opposing signs change the hand example's call/control order.
    t = np.linspace(0., 1., 11)
    r = .8
    s = math.sin(math.radians(.5))
    for b in (np.full(len(t), r), .73+.15*t+.04*np.cos(11*t)):
        amp, diag, ok = closure(t, b, s, r)
        assert ok and max(diag[2:]) < 1e-12
        reverse = closure(t, b, -s, r)[0]
        assert np.allclose(amp, -reverse, rtol=0, atol=1e-14)
        assert np.allclose(basis(KNOTS)@amp, [s, 0, amp[1], 0, amp[2], 0])
        print("pulse fractions", *(f"{a/s:.8f}" for a in amp),
              "cost_g %.8f rate_limit_deg_s %.6f" % diag[:2])
    raw = verify(t, np.full(len(t), r), [s, 0, 0])
    assert 2*G*raw[0] > .001
    print(f"unbalanced velocity error {2*G*raw[0]:.8f} m/s")
    bad = np.where(t <= .1, .8, .01)
    assert not closure(t, bad, s, r)[2]
    delta = math.degrees(2*math.asin(s))
    turns = [4+delta, 5-delta, 4-delta, 5+delta]
    assert np.allclose(turns, [5, 4, 3, 6])
    print("turns deg", *[round(x, 3) for x in turns])
    print("PASS signs, hand and varying weight, independent polynomials, unbalanced and weak-flank failures")


if __name__ == "__main__":
    assert __debug__
    synthetic()
