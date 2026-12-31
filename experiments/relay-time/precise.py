"""Independent 80-digit evaluation of transit upper bounds (seconds).

Inputs are interpreted as their exact binary float values. This is a high
precision cross-check, not an interval-arithmetic proof. Undefined joint
linearizations (coincident centers) fall back to the separate upper bound.
"""

from decimal import Decimal, localcontext
import math


def _decimal(value):
    value = float(value)
    if not math.isfinite(value):
        raise ValueError("inputs must be finite")
    return Decimal.from_float(value)


def _point(value):
    if len(value) != 3:
        raise ValueError("centers must have three coordinates")
    return tuple(_decimal(v) for v in value)


def _sub(x, y):
    return tuple(u - v for u, v in zip(x, y))


def _dot(x, y):
    return sum((u * v for u, v in zip(x, y)), Decimal(0))


def _norm(x):
    return _dot(x, x).sqrt()


def _cos(x, y, nx, ny):
    return min(Decimal(1), max(Decimal(-1), _dot(x, y) / (nx * ny)))


def _up_float(value):
    result = float(value)
    if math.isfinite(result) and Decimal.from_float(result) < value:
        result = math.nextafter(result, math.inf)
    elif result == -math.inf:
        result = -float.fromhex("0x1.fffffffffffffp+1023")
    return result


def bounds(X, Y, I, K, a, b, h, D, slow, fast, same):
    """Return (separate_upper_seconds, joint_upper_seconds).

    Nonnegative radii and 0 < slow <= fast are required. For a common
    receiver, I and K must be equal. No feasibility threshold is applied.
    """
    with localcontext() as ctx:
        ctx.prec = 80
        X, Y, I, K = map(_point, (X, Y, I, K))
        a, b, h, D, slow, fast = map(_decimal, (a, b, h, D, slow, fast))
        if min(a, b, h) < 0 or slow <= 0 or fast < slow:
            raise ValueError("require nonnegative radii and 0 < slow <= fast")
        if not isinstance(same, bool):
            raise ValueError("same must be bool")
        if same and I != K:
            raise ValueError("common receiver requires I == K")
        u, v, w = _sub(X, I), _sub(Y, K), _sub(X, Y)
        du, dv, dw = map(_norm, (u, v, w))
        k = fast / slow
        zero, one, two = Decimal(0), Decimal(1), Decimal(2)
        separate = k * (du + a + h) - max(zero, dv - b - h) - max(zero, dw - a - b)
        if min(du, dv, dw) == 0:
            joint = separate
        else:
            # Pairwise cosine identities; no unit-vector construction.
            c13 = _cos(u, w, du, dw)
            c23 = _cos(v, w, dv, dw)
            sx = max(zero, (k - one)**2 + two * k * (one - c13)).sqrt()
            sy = max(zero, two * (one - c23)).sqrt()
            if same:
                c12 = _cos(u, v, du, dv)
                sr = max(zero, (k - one)**2 + two * k * (one - c12)).sqrt()
            else:
                sr = one + k
            joint = (k * du - dv - dw + a * sx + b * sy + h * sr
                     + k * (a + h)**2 / (two * du))
        return _up_float(D + separate / fast), _up_float(D + joint / fast)


def self_test():
    """Analytic fixtures, geometry identities, and input validation."""
    origin = (0.0, 0.0, 0.0)
    X, Y = (3.0, 0.0, 0.0), (1.0, 0.0, 0.0)
    assert bounds(X, Y, origin, origin, 0, 0, 0, 0.25, 2, 2, True) == (0.25, 0.25)
    separate, joint = bounds(X, Y, origin, origin, 0.25, 0.125, 0.5, 0, 2, 2, True)
    assert separate == 0.875 and joint == 0.046875
    assert bounds(X, Y, origin, origin, 0.25, 0.125, 0.5, 0, 2, 2, False)[1] == 0.546875
    # Exact sqrt geometry: |(3,4,0)|=5, |(3,0,0)|=3, separation=4.
    assert bounds((3, 4, 0), X, origin, origin, 0, 0, 0, 0, 1, 2, True) == (1.5, 1.5)
    assert bounds(origin, origin, origin, origin, 1, 1, 1, 0, 1, 1, True) == (2.0, 2.0)
    base = bounds((3, 4, 0), (1, 2, 2), origin, origin, .2, .3, .1, -.01, 1400, 1600, True)
    reflected = bounds((-4, 3, 0), (-2, 1, 2), origin, origin, .2, .3, .1, -.01, 1400, 1600, True)
    assert base == reflected
    shifted = bounds((3, 4, 0), (1, 2, 2), origin, origin, .2, .3, .1, .99, 1400, 1600, True)
    assert all(abs(v - u - 1) < 1e-14 for u, v in zip(base, shifted))
    for options in ({"a": -1}, {"slow": 0}, {"fast": .5}, {"same": True, "K": X}, {"D": float("nan")}):
        args = dict(X=X, Y=Y, I=origin, K=origin, a=0, b=0, h=0, D=0, slow=1, fast=1, same=True)
        args.update(options)
        try:
            bounds(**args)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid input accepted")


if __name__ == "__main__":
    self_test()
    print("precise: self_test passed (80-digit Decimal)")
