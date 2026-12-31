"""FL245. Rigid chord, interval certificate with rational endpoints."""
from fractions import Fraction as Q
from heapq import heappop, heappush
from math import isqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stereo

TAU = Q(15, 1385)
GCAP, MOVE, _ = stereo.parameters(5321)
TURN = Q(1, 50)
TILT = Q(182, 1000)
K = (1+TILT)/2
SCALE = Q(50000, 1400)  # convert C/b normalized contrast to microseconds
SMALL = Q(27, 100)
GRID = 10**14


def lower(x):
    assert x >= 0
    return Q(isqrt((x.numerator*GRID*GRID)//x.denominator), GRID)


def upper(x):
    return lower(x)+Q(1, GRID)


SHARED = upper((1-TAU**2)*TURN**2+4*TAU**2)


def translation(min_range):
    return (1+TAU)*MOVE/(min_range-MOVE)


def easy():
    return max(SMALL*K+TURN+2*TAU,
               GCAP/2+TURN+2*TAU,
               (1+TAU)*(GCAP*K+TURN))+translation(1)


def bound(gl, gh, yl, yh):
    assert SMALL <= gl <= gh <= GCAP and 0 <= yl <= yh <= 1
    # For a in [gl/2,1], L/h is concave in a and increasing in y.
    a = gl/2
    dist = min(2, a+lower((1-a*a*yl)/(1-yl))) if yl < 1 else Q(2)
    rl = gl/(4*(1+TAU))
    rh = gh/(4*(1+TAU))
    # The shifted norm is convex in |lambda*s|. Check both endpoints.
    max2 = 1-gl*gl*yl/4
    shifted = upper(max(rh*rh, max2+rh*rh-2*rl*lower(max2*(1-yh))))
    loss = max(0, yl-K)**2
    return (gh/2+2*TILT*rh-gl*loss + SHARED*shifted
            +TAU*gh*TURN/2 + translation(dist))


def enclose(target):
    # Each heap entry covers a closed rectangle. Use the tighter of its
    # own bound and that of its parent, both valid throughout the child.
    first = (SMALL, GCAP, Q(0), Q(1))
    queue = [(-bound(*first), *first)]
    count = 1
    while -queue[0][0]*SCALE >= target:
        if count+2 > 1000000:
            return -queue[0][0], count, "budget"
        neg, a, b, c, d = heappop(queue)
        if b-a < Q(1, 10**9) and d-c < Q(1, 10**9):
            return -neg, count, "unresolved"
        if (b-a)*12 >= d-c:
            split = (a+b)/2
            children = [(a, split, c, d), (split, b, c, d)]
        else:
            split = (c+d)/2
            children = [(a, b, c, split), (a, b, split, d)]
        for child in children:
            heappush(queue, (max(neg, -bound(*child)), *child))
        count += 2
    assert sum((b-a)*(d-c) for _, a, b, c, d in queue) == GCAP-SMALL
    return -queue[0][0], count, "certified"


def ceiling(z):
    return "%.9f" % (-((-z*10**9)//1)/10**9)


def main(path):
    pairs = stereo.verify(path)
    assert all(d-cap > 5 for _, _, d, cap in pairs[:-1])
    target = pairs[-1][2]-5
    limit, n, status = enclose(target)
    cap = max(limit, easy())*SCALE
    print("contrast needed us %.9f" % target)
    print("coarse branches cap us", ceiling(easy()*SCALE))
    print("rectangles", n, status, "joint cap us", ceiling(cap))
    print("margin us %.9f" % (target-cap))
    if status == "certified":
        assert cap < target
        print("strict exclusion in rigid-spacing submodel")


if __name__ == "__main__":
    main(sys.argv[1])
