"""FL264. Require only local smoothness on each phone-arrival interval."""
from fractions import Fraction as Q
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bound
import flex

RATIO = Q(3, 5)
ACCEL = 10000
W = Q(1005, 100)
NEED = Q(7537639, 1000000)


def show(key, value):
    scaled = value*bound.SCALE
    n = -(-scaled*10**9//1)
    print(key, "upper us", "%d.%09d" % divmod(n, 10**9))


def constants():
    C = 1400
    width = Q(1, 20)
    lag = width/(C-15)
    radius = Q(26, 1000)
    assert width/2+15*lag/2 < radius
    assert 240*(1-bound.GCAP/(2*RATIO)) > 175
    assert 175-radius > 174
    # Midpoint motion, half the symmetric second difference, range remainder.
    effective = 10+ACCEL*lag/8+15*radius/174
    assert effective < W
    print("effective speed below", float(W), "m/s")
    return W/(C-W)


def main():
    assert __debug__
    small_lambda = (bound.GCAP*bound.K+RATIO*(bound.TURN+2*bound.TAU)
                    + bound.translation(1))
    show("lambda <= .6", small_lambda)
    show("other easy signs or projections", bound.easy())
    total = max(small_lambda, bound.easy())
    # Only change the two signed terms in flex.box. Its imported
    # translation function retains the original (larger) TAU.
    old = flex.TAU
    try:
        flex.TAU = constants()
        assert flex.TAU < old == bound.TAU
        n = 4096
        cuts = (bound.SMALL, Q(3, 10), Q(305, 1000), bound.GCAP)
        assert 4*(len(cuts)-1)*n < 10**6
        for i, (lo, hi) in enumerate(zip(cuts, cuts[1:])):
            value, j = max((flex.box(lo, hi, Q(j, n), Q(j+1, n)), j)
                           for j in range(n))
            show("slice %d, bin %d/%d" % (i, j, n), value)
            total = max(total, value)
    finally:
        flex.TAU = old
    print("strict exclusion", total*bound.SCALE < NEED, "required us", float(NEED))


if __name__ == "__main__":
    main()
