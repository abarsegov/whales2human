"""Exact apparent compass bearing under a rigid, zero-twist instrument tilt.

Coordinates are east, north, up. Bearing is clockwise from north; altitude is
above horizontal. Tilt components are the east and north components of the
upward axis's angular displacement in degrees. Its length is the tilt angle;
the instrument-to-world rotation is the minimum rotation carrying up to the
new up axis, with no extra twist. Rays stay fixed in world coordinates.
Bearing is undefined for vertical rays, including when a rotation makes a ray
vertical; such input produces NaN when numerically indistinguishable from it.
"""

import numpy as np


def apparent(bearing, altitude, tilt):
    """Return apparent-minus-true bearing, in degrees wrapped to [-180, 180).

    `bearing` is a one-dimensional array of n bearings, `altitude` is a scalar,
    and `tilt` has shape (n, 2), ordered east, north. Angles are in degrees.
    """
    bearing = np.asarray(bearing, dtype=float)
    tilt = np.asarray(tilt, dtype=float)
    if bearing.ndim != 1 or tilt.shape != (bearing.size, 2):
        raise ValueError('bearing must have shape (n,) and tilt shape (n, 2)')
    if np.ndim(altitude) != 0:
        raise ValueError('altitude must be scalar')
    b = np.deg2rad(bearing)
    a = np.deg2rad(float(altitude))
    rays = np.column_stack((np.cos(a) * np.sin(b),
                            np.cos(a) * np.cos(b),
                            np.full(b.shape, np.sin(a))))
    t = np.deg2rad(tilt)
    angle = np.linalg.norm(t, axis=1)
    # Rotation axis for up -> tilted up is (-north, east, 0).
    axis = np.column_stack((-t[:, 1], t[:, 0], np.zeros_like(angle)))
    axis = np.divide(axis, angle[:, None], out=np.zeros_like(axis),
                     where=angle[:, None] != 0)
    cross = np.cross(axis, rays)
    # Inverse Rodrigues rotation: world coordinates -> instrument coordinates.
    rotated = (rays - np.sin(angle)[:, None] * cross
               + (1 - np.cos(angle))[:, None] * np.cross(axis, cross))
    observed = np.rad2deg(np.arctan2(rotated[:, 0], rotated[:, 1]))
    result = (observed - bearing + 180) % 360 - 180
    result[np.hypot(rotated[:, 0], rotated[:, 1]) < 1e-14] = np.nan
    return result


def selftest():
    """Exercise zero, signs, wrapping and the analytic infinitesimal limit."""
    b = np.array([0., 90., 180., 270., 359.9])
    np.testing.assert_allclose(apparent(b, 30, np.zeros((5, 2))), 0, atol=1e-12)
    # A northward ray at positive altitude shifts west under eastward tilt.
    assert apparent([0], 30, [[1, 0]])[0] < 0
    assert apparent([90], 30, [[0, 1]])[0] > 0
    wrapped = apparent([359.9], 30, [[-1, 0]])[0]
    assert 0 < wrapped < 1
    # d bearing (degrees) = -tan(altitude) * (east*cos(b) - north*sin(b)).
    tilt = np.array([[1., 2.], [-2., 1.], [0.3, -0.7], [1., 1.], [-1., 0.]]) * 1e-5
    expected = -np.tan(np.deg2rad(30)) * (tilt[:, 0] * np.cos(np.deg2rad(b))
                                           - tilt[:, 1] * np.sin(np.deg2rad(b)))
    np.testing.assert_allclose(apparent(b, 30, tilt), expected, atol=1e-11, rtol=1e-6)
    assert np.isnan(apparent([0], 90, [[0, 0]])[0])
    return True


if __name__ == '__main__':
    selftest()
    print('Synthetic self-test passed')
