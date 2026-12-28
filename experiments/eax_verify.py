"""Independent straight-ray echo geometry checks on synthetic data only."""

import numpy as np


def lag(a, b, u, H=868.0, c=1500.0):
    """Return image-minus-direct travel time in seconds, or None if invalid.

    Inputs are unit directions from the receiver to source and image, and up.
    Rays must have the same horizontal azimuth. H is receiver depth.
    """
    try:
        a, b, u = (np.asarray(x, dtype=float) for x in (a, b, u))
        if any(x.shape != (3,) or not np.all(np.isfinite(x)) or
               not np.isclose(np.linalg.norm(x), 1.0, rtol=1e-8, atol=1e-10)
               for x in (a, b, u)):
            return None
        if not np.isfinite(H) or not np.isfinite(c) or H <= 0 or c <= 0:
            return None
        av, bv = float(a @ u), float(b @ u)
        ah, bh = a - av * u, b - bv * u
        an, bn = np.linalg.norm(ah), np.linalg.norm(bh)
        if an < 1e-12 or bn < 1e-12 or not np.allclose(ah / an, bh / bn, rtol=1e-8, atol=1e-10):
            return None
        ta, tb = av / an, bv / bn
        if ta >= tb or ta + tb <= 0:
            return None
        horizontal_range = 2.0 * H / (ta + tb)
        delay = horizontal_range * (1.0 / bn - 1.0 / an) / c
        # A source above the surface is not physical; nor is a negative lag.
        depth = H - horizontal_range * ta
        if depth < -1e-8 or delay < -1e-12 or not np.isfinite(delay):
            return None
        return max(0.0, float(delay))
    except (TypeError, ValueError, OverflowError):
        return None


def axis(normals, weights):
    """Return a unit minimizer of sum(weights * (normals @ axis)**2).

    The result is unsigned: either sign represents the same axis. Inputs must
    be finite, unit normals with nonnegative weights and positive total weight.
    """
    n = np.asarray(normals, dtype=float)
    w = np.asarray(weights, dtype=float)
    if (n.ndim != 2 or n.shape[1] != 3 or n.shape[0] == 0 or
            w.shape != (n.shape[0],) or not np.all(np.isfinite(n)) or
            not np.all(np.isfinite(w)) or np.any(w < 0) or not np.any(w > 0) or
            not np.allclose(np.linalg.norm(n, axis=1), 1.0, rtol=1e-8, atol=1e-10)):
        raise ValueError('expected unit normals and finite nonnegative weights')
    _, _, vh = np.linalg.svd(n * np.sqrt(w[:, None]), full_matrices=len(n) < 3)
    return vh[-1] / np.linalg.norm(vh[-1])


def main():
    up = np.array([0., 0., 1.])
    horizontal = np.array([1., 0., 0.])
    H, depth, r, c = 868., 200., 1000., 1500.
    direct = r * horizontal + (H - depth) * up
    image = r * horizontal + (H + depth) * up
    a, b = direct / np.linalg.norm(direct), image / np.linalg.norm(image)
    expected = (np.linalg.norm(image) - np.linalg.norm(direct)) / c
    assert np.isclose(lag(a, b, up, H, c), expected)
    assert lag(b, a, up, H, c) is None
    assert lag(a, a, up, H, c) is None
    assert lag(a, -b, up, H, c) is None
    angle = 0.73
    rot = np.array([[np.cos(angle), 0., np.sin(angle)], [0., 1., 0.],
                    [-np.sin(angle), 0., np.cos(angle)]])
    assert np.isclose(lag(rot @ a, rot @ b, rot @ up, H, c), expected)
    normals = np.array([[1., 0., 0.], [0., 1., 0.], [2**-0.5, 2**-0.5, 0.]])
    result = axis(normals, [1., 2., 3.])
    assert np.isclose(abs(result @ up), 1.)
    assert np.isclose(abs(axis(normals @ rot.T, [1., 2., 3.]) @ (rot @ result)), 1.)
    assert np.isclose(np.sum((normals @ result)**2), np.sum((normals @ -result)**2))
    print('eax_verify: synthetic geometry and axis checks passed')


if __name__ == '__main__':
    main()
