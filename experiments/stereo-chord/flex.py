"""A support-function bound when the baselines can have unequal lengths."""
from fractions import Fraction as Q
from pathlib import Path
from math import sqrt
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bound import TAU, GCAP, TURN, TILT, SCALE, SMALL, easy, lower, upper, translation

NEED = Q(7537639, 1000000)


def box(lo, hi, yl, yh):
    # Uniform bound on the change of image gradient along a chord.
    a = lo/2
    ell = min(Q(2), a+lower((1-a*a*yl)/(1-yl)))
    cost = translation(ell)
    # Convex in (g, U) for each fixed y and H. Enclose them in a box.
    # H is just a nonnegative test coefficient, independent of the data.
    root_lo, root_hi = lower(1-yh), upper(1-yl)
    limit = upper(1-a*a*yl)
    ans = Q(0)
    y = float((yl+yh)/2)
    for g in (lo, hi):
        for u in (Q(0), limit):
            hz = float(g)*y-2*float(TAU*u)*sqrt(1-y)
            hz -= .17*sqrt(y)*(float(g)*sqrt(1-y)+2*float(TAU*u))
            h = Q(max(0, round(hz*10000)), 10000)
            # Shift h e_z from b1 onto b2 and correct the D term.
            ax2 = yh*(g*root_hi+2*TAU*u)**2
            az = max(abs(g*yl-2*TAU*u*root_hi-h), abs(g*yh-2*TAU*u*root_lo-h))
            px2 = yh*(1-TAU)**2*max(abs(u-g*root_hi/2), abs(u-g*root_lo/2))**2
            pz = max(abs((1-TAU)*(u*root_lo+g*yl/2)-h),
                     abs((1-TAU)*(u*root_hi+g*yh/2)-h))
            dual = upper(ax2+az*az)+h*TILT+TURN*upper(px2+pz*pz)
            ans = max(ans, dual+cost)
    return ans


def main():
    assert __debug__
    n = 2048
    assert 2*n*4 < 1000000
    total = easy()
    print("small/opposite upper us", "%.9f" % float(SCALE*total))
    for a, b in ((SMALL, Q(3, 10)), (Q(3, 10), GCAP)):
        cap, k = max((box(a, b, Q(j, n), Q(j+1, n)), j) for j in range(n))
        micro = SCALE*cap
        r = -(-micro*10**9//1)
        print("upper us", "%d.%09d" % divmod(r, 10**9), "bin", k, "of", n)
        total = max(total, cap)
    print("strict exclusion", SCALE*total < NEED, "required us", float(NEED))


if __name__ == "__main__":
    main()
