"""Numerical two-dimensional search. No interval certificate in this file."""
from itertools import product
from math import cos, hypot, sin, sqrt

C = 1400.
T = 5321/120000+.008
NEED = 7.537639
count = 0


def candidate(angle, rot, motion, inner):
    # Direct gradient (cos angle, sin angle). Horizontal coords signed.
    # Delta in the baseline is parametrized by rot, receiver motion by motion.
    global count
    count += 1
    j = .1801 if inner else .182
    b = .04994 if inner else .05
    d = .00099995 if inner else .001
    v = 9.985 if inner else 10
    speed = 14.999 if inner else 15
    t = T-2e-8 if inner else T
    tx, tz = v*t*cos(motion), v*t*sin(motion)
    depth = 240+max(0, -tz)+(.01 if inner else 0)
    ex, ez = sqrt(1-j*j), -j
    dx, dz = d*cos(rot), d*sin(rot)
    along = dx*ex+dz*ez
    length = sqrt(b*b-d*d+along**2)-along
    if not 0 < length <= .05:
        return -100., None
    ax, az = length*ex+dx, length*ez+dz
    if abs(az) > .182*b+1e-15 or ax <= 0:
        return -100., None

    # Solve L-R=Ct at the two midpoints before applying aperture corrections.
    h = 2*depth+tz
    dem = 2*(C*t-tx*cos(angle)+h*sin(angle))
    if dem <= 0:
        return -100., None
    r = (tx*tx+h*h-(C*t)**2)/dem
    x, z = r*cos(angle), depth-r*sin(angle)
    if r < 1 or z <= 0:
        return -100., None
    paths = []
    for (px, pz, bx, bz, rate) in ((x, depth-z, ax, az, speed),
                                   (x+tx, depth+tz+z, length*ex, length*ez, -speed)):
        r1 = hypot(px-bx/2, pz-bz/2)
        r2 = hypot(px+bx/2, pz+bz/2)
        lag = 2*(px*bx+pz*bz)/((r2+r1)*(C-rate))
        if lag <= 0:
            return -100., None
        paths.append(((r1+r2)/(2*C), lag))
    gap = paths[1][0]-paths[0][0]
    return 1e6*(paths[0][1]-paths[1][1]), (depth, x, z, tx, tz, ax, az,
           length*ex, length*ez, speed, gap, *[u[1] for u in paths])


def search(inner):
    # Fixed broad grid, then a stencil about the best point at decreasing steps.
    def run(theta):
        value, _ = candidate(*theta, inner)
        return value, theta
    best = max(run((a*.04, b*.06, c*.1)) for a, b, c in
               product(range(0, 35), range(0, 26), range(-31, 32, 2)))
    for i in range(20):
        step = .05*2**(-i)
        for _ in range(4):
            biggest = max(run(tuple(t+k*step for t, k in zip(best[1], offset)))
                          for offset in product(range(-2, 3), repeat=3))
            if biggest == best:
                break
            best = biggest
    score, args = best
    print("interior" if inner else "relaxed", "trial us %.9f" % score,
          "angles", *(round(v, 9) for v in args))
    print("trial above requirement", score > NEED)
    if inner and score > NEED:
        print("candidate for verification", candidate(*args, True)[1])


if __name__ == "__main__":
    assert __debug__
    search(False)
    search(True)
    assert count < 200000
    print("objective evaluations", count)
