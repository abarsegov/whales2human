"""Change T-2986 coordinates to T-2038 using the recipe by @eugeneasib.

See isolated-start/frames.py. No parameters from observed bearings or counts.
"""
import csv
from hashlib import sha256
import json
from pathlib import Path

import numpy as np


def checked(name, pin):
    data = (Path(__file__).resolve().parent/name).read_bytes().replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != pin:
        raise ValueError(name)
    return data.decode()


def project(year, xyz):
    records = csv.DictReader(checked("whale-minutes/recorders.csv",
        "5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e").splitlines())
    record, = (r for r in records if r["recorder"] == str(year))
    original = json.loads(checked("slow-listeners/array.json",
        "4013ffa398d70a07ba42b07fdb3ceb2764e8d9285e17cd279e487bb7e8d50ab1"))[str(year)]
    xyz = np.round(xyz, 3)
    corner = int(record["corner"])-1
    lengths = np.array([float(record[col])/100 for col in ("x_cm", "y_cm", "up_cm")])
    ends = [h for h in (1, 2, 3) if h != corner]+[0]
    assert corner == 2 and ends == [1, 3, 0]
    scale = .589/(2*np.sqrt(2))
    vertex = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]]) * scale
    source = (vertex[ends]-vertex[corner])/lengths[:, None]
    target = np.array(original["T"])
    up = np.array(original["up"])
    a = np.cross(up, [1, 0, 0] if abs(up[0]) < .9 else [0, 1, 0])
    a /= np.linalg.norm(a)
    b = np.cross(up, a)
    v = xyz @ (target @ np.linalg.inv(source)).T
    norm = np.linalg.norm(v, axis=1)
    angle = np.degrees(np.arctan2(v @ b, v @ a))

    # Independent inverse. For the four nominal vertices the projections
    # sum to zero and V.T @ V == 4 * scale**2 * I. Measured arm differences
    # give each projection relative to the corner. Recover all four directly.
    d = xyz * lengths
    center = -d.sum(axis=1)/4
    z0, z1, z2, z3 = center+d[:, 2], center+d[:, 0], center, center+d[:, 1]
    raw = np.stack([z0+z1-z2-z3, z0-z1+z2-z3, z0-z1-z2+z3], axis=1)/(4*scale)
    np.testing.assert_allclose(raw @ source.T, xyz, rtol=0, atol=1e-10)
    alt = raw @ target.T
    np.testing.assert_allclose(np.sqrt((alt*alt).sum(axis=1)), norm, rtol=0, atol=1e-10)
    assert abs(up[0]) < .9
    re = alt[:, 1]*up[2] - alt[:, 2]*up[1]
    im = up[0]*(alt @ up) - alt[:, 0]*(up @ up)
    valid = np.hypot(re, im) > 1e-8
    delta = np.angle(re[valid] + 1j*im[valid], deg=True)-angle[valid]
    assert np.max(abs((delta+180) % 360-180)) < 1e-6
    return norm, angle
