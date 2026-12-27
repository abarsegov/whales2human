"""Independent interval certificate for a disk of possible translations."""

import math
import statistics


_EPS = 1e-9
_MAX_DEPTH = 26
_MAX_BOXES = 200_000


def _bounds(points, x0, x1, y0, y1):
    lows, highs = [], []
    for x, y in points:
        dx = max(x0 - x, 0.0, x - x1)
        dy = max(y0 - y, 0.0, y - y1)
        fx = max(abs(x - x0), abs(x - x1))
        fy = max(abs(y - y0), abs(y - y1))
        lows.append(max(0.0, math.hypot(dx, dy) - _EPS))
        highs.append(math.hypot(fx, fy) + _EPS)
    return statistics.median(lows), statistics.median(highs)


def certify(b, a, threshold, radius):
    """Prove the requested median inequality throughout the closed disk.

    Raises ValueError on invalid input or an actual counterexample, and
    RuntimeError when the bounded subdivision cannot establish the result.
    """
    if not math.isfinite(radius) or radius < 0 or not math.isfinite(threshold) or threshold < 0:
        raise ValueError("radius and threshold must be finite and nonnegative")
    for points in (b,) if a is None else (b, a):
        if not points or any(len(p) != 2 or not all(math.isfinite(v) for v in p) for p in points):
            raise ValueError("point sets must be nonempty finite coordinate pairs")

    stack = [(-radius, radius, -radius, radius, 0)]
    count = 0
    while stack:
        x0, x1, y0, y1, depth = stack.pop()
        count += 1
        if count > _MAX_BOXES:
            raise RuntimeError("certificate exceeded the box budget")
        # The closest point of the box to the origin is outside the disk.
        nx = max(x0, 0.0, -x1)
        ny = max(y0, 0.0, -y1)
        if math.hypot(nx, ny) > radius + _EPS:
            continue
        _, upper_b = _bounds(b, x0, x1, y0, y1)
        lower_a = 1.0 if a is None else _bounds(a, x0, x1, y0, y1)[0]
        if upper_b <= threshold * lower_a:
            continue

        # An interior point can disprove the inequality, but never prove a box.
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if math.hypot(cx, cy) <= radius:
            mb = statistics.median(math.hypot(x - cx, y - cy) for x, y in b)
            ma = 1.0 if a is None else statistics.median(math.hypot(x - cx, y - cy) for x, y in a)
            if mb > threshold * ma + _EPS * (1 + threshold):
                raise ValueError("inequality violated at translation ({}, {})".format(cx, cy))
        if depth >= _MAX_DEPTH or cx in (x0, x1) or cy in (y0, y1):
            raise RuntimeError("certificate could not resolve a box at depth {}".format(depth))
        d = depth + 1
        stack.extend(((x0, cx, y0, cy, d), (cx, x1, y0, cy, d),
                      (x0, cx, cy, y1, d), (cx, x1, cy, y1, d)))
    return count


if __name__ == "__main__":
    assert certify([(0.0, 0.0)], None, 1.1, 1.0) > 0
    assert certify([(0.0, 0.0)], [(10.0, 0.0)], 0.2, 1.0) > 0
    for b, a, t, r in (([(2.0, 0.0)], None, 1.0, 0.5),
                       ([(2.0, 0.0)], [(1.0, 0.0)], 1.0, 0.5)):
        try:
            certify(b, a, t, r)
        except ValueError:
            pass
        else:
            raise AssertionError("expected counterexample")
    print("synthetic checks passed")
