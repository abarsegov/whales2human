"""AFV. Which side of T changes when a coordinate system turns?"""
from hashlib import sha1
import json
from pathlib import Path
import sys

import numpy as np


def unit(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def angle(a, b):
    return np.degrees(np.arctan2(np.linalg.norm(np.cross(a, b)), abs(a @ b)))


def polar(m):
    u, _, vt = np.linalg.svd(m)
    return u @ vt


def published(n, f):
    # far_vertical.py, ways() at e0dcba268. The final sign is irrelevant to axes.
    return polar(n.T @ f)


def proposed(n, f):
    m = n @ f.T
    r = polar(m)
    # Independent inverse square root of the Gram matrix.
    values, vectors = np.linalg.eigh(m @ m.T)
    assert min(values) > 0
    alt = (vectors / np.sqrt(values)) @ vectors.T @ m
    assert np.max(abs(alt-r)) < 1e-10
    return r


def rotation():
    c, s = np.sqrt(3.)/2, 0.5
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def equivariance():
    rng = np.random.default_rng(4314)
    probes = np.vstack((np.eye(3), [1., 1., 0.], [1., -2., 3.], [-7., 4., 2.]))
    base = np.array([[1., .2, -.4], [0., 1.3, .3], [0., 0., .8]])
    tests = [("identity", np.eye(3), np.eye(3), np.array([1., 0., 0.])),
             ("turn", np.eye(3), rotation(), np.array([1., 0., 0.])),
             ("reflection", np.eye(3), np.diag([-1., 1., 1.]), unit(np.ones(3)))]
    for i in range(100):
        a, b = (polar(rng.normal(size=(3, 3))) for _ in range(2))
        tests.append(("random", a @ base, b @ a.T, unit(rng.normal(size=3))))
    for mapping in (published, proposed):
        errors = []
        for label, n, q, up in tests:
            f = q @ n
            r = mapping(n, f)
            # Direct images of the unit columns give Q without Procrustes.
            assert np.max(abs(np.linalg.solve(n.T, f.T)-q.T)) < 1e-10
            before = unit(probes @ n.T) @ up
            after = unit(probes @ f.T) @ (up @ r)
            err = max(abs(abs(before)-abs(after)))
            if label == "random":
                errors.append(err)
            else:
                print(mapping.__name__, label, "axis degrees", f"{angle(up@r, up@q.T):.6f}",
                      "max abs sine error", f"{err:.9f}",
                      "first ray", f"{abs(before[0]):.6f}", f"{abs(after[0]):.6f}")
            if mapping is proposed:
                assert err < 1e-10
        print(mapping.__name__, "random failures of 100", sum(e > 1e-10 for e in errors),
              "max", f"{max(errors):.9f}")


def read(path, pin):
    raw = Path(path).read_bytes()
    assert sha1(b"blob %d\0" % len(raw) + raw).hexdigest() == pin
    return json.loads(raw)


def fits(near_path, far_path):
    near = read(near_path, "a89bca1fdadfdd5b02ebf77feac265e36b5bf357")
    far = read(far_path, "6519aebe4bd7adb5685e15fcd88fbf88392a85ef")
    print("near, far, shared", len(near), len(far), len(near.keys() & far.keys()))
    print("near only", sorted(near.keys()-far.keys()))
    print("far only", sorted(far.keys()-near.keys()))
    print("site, separation deg, turn drift deg (old/new), residual (old/new), rough tilt deg (old/new)")
    g = rotation()
    rows = []
    for name in sorted(near.keys() & far.keys()):
        a, b = near[name], far[name]
        if a.get("station") != b.get("station"):
            print(name, "station labels", a.get("station"), b.get("station"))
        n, f = np.array(a["T"]), np.array(b["T"])
        up, other = unit(np.array(a["up"])), unit(np.array(b["up"]))
        old, new = published(n, f), proposed(n, f)
        delta = angle(up @ old, up @ new)
        drift = [angle(up @ fn(n, f), up @ g.T @ fn(g @ n, f)) for fn in (published, proposed)]
        residual = [np.linalg.norm(n.T @ r-f.T, "fro") for r in (old, new)]
        tilt = [angle(up @ r, other) for r in (old, new)]
        assert drift[1] < 1e-8 and residual[1] <= residual[0]+1e-10
        line = [delta, *drift, *residual, *tilt]
        print(name, *(f"{x:.6f}" for x in line))
        rows.append(line)
    for label, col in zip(("axis separation", "published drift", "candidate drift"), np.array(rows).T[:3]):
        print(label, "max", f"{max(col):.6f}", "over 1 and 5 degrees", int(sum(col > 1)), int(sum(col > 5)))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if len(sys.argv) == 1:
        equivariance()
    else:
        fits(*sys.argv[1:])
