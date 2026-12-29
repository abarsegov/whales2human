import math


def _point(p):
    r, bearing, depth = p
    a = math.radians(bearing)
    return (r * math.cos(a), r * math.sin(a), depth)


def _ray_limits(center, point, fraction):
    c = _point(center)
    r, bearing, z = point
    a = math.radians(bearing)
    u = (math.cos(a), math.sin(a))
    lo, hi = r * (1 - fraction), r * (1 + fraction)
    foot = c[0] * u[0] + c[1] * u[1]
    def distance(radius):
        return math.sqrt((radius*u[0]-c[0])**2 + (radius*u[1]-c[1])**2 + (z-c[2])**2)
    return min(distance(lo), distance(hi), distance(max(lo, min(hi, foot)))), max(distance(lo), distance(hi))


def limits(center, path, fraction):
    if not 0 <= fraction < 1 or center[0] < 0 or any(p[0] < 0 for p in path):
        raise ValueError('radii must be nonnegative and fraction in [0, 1)')
    old_lo, old_hi = _ray_limits(center, path[0], fraction)
    new_lo, new_hi = _ray_limits(center, path[1], fraction)
    return old_lo - new_hi, old_hi - new_lo


def common(center, path, fraction):
    if not 0 <= fraction < 1 or center[0] < 0 or any(p[0] < 0 for p in path):
        raise ValueError('radii must be nonnegative and fraction in [0, 1)')
    c, p, q = _point(center), _point(path[0]), _point(path[1])
    horizontal = ((p[0]-c[0])**2 + (p[1]-c[1])**2
                  - (q[0]-c[0])**2 - (q[1]-c[1])**2)
    vertical = (p[2]-c[2])**2 - (q[2]-c[2])**2
    values = [horizontal * k*k + vertical for k in (1-fraction, 1+fraction)]
    return min(values), max(values)


def _test():
    def close(a, b):
        assert all(math.isclose(x, y, abs_tol=1e-10) for x, y in zip(a, b)), (a, b)
    # The closest point on the first ray is its interior perpendicular foot.
    close(limits((10, 0, 0), ((10, 60, 0), (0, 0, 0)), 0.75),
          (math.sqrt(75)-10, math.sqrt(231.25)-10))
    close(limits((0, 0, 0), ((0, 20, 3), (0, 90, 3)), 0.5), (0, 0))
    close(common((0, 0, 0), ((1, 0, 0), (1, 90, 0)), 0.5), (0, 0))
    assert limits((0, 0, 0), ((1, 0, 0), (5, 0, 0)), 0.2)[1] < 0
    close(common((2, 0, 1), ((4, 0, 4), (2, 90, 1)), 0.5), (0, 8))
    assert common((0, 0, 0), ((1, 0, 0), (5, 0, 0)), 0.2)[1] < 0
    for f in (-0.1, 1):
        try:
            limits((0, 0, 0), ((1, 0, 0), (2, 0, 0)), f)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid fraction accepted')
    print('rng29-cross: synthetic tests passed')


if __name__ == '__main__':
    _test()
