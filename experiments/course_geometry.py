"""CG-01. Synthetic tracks only. Pass a local copy of the pinned answer.py."""
import hashlib
import importlib.util
import math
import pathlib
import sys

import numpy as np

SOURCE = "b8b68e446d4afed438b606af8eac06d5c7a563c3fbd44ad981c533100636eaec"
CALLER = np.array([990., 400., 800.])
SECONDS = np.arange(-80., 81.)
SCALES = (720, 1520)
CASES = ("primary", "mirror", "smooth", "direct")


def load_scorer(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE:
        raise ValueError("Use the pinned answer.py with LF endings")
    spec = importlib.util.spec_from_file_location("course_source", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.Recording


def normalize(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def directions(v):
    x, y, z = np.moveaxis(v, -1, 0)
    return np.degrees(np.arctan2(y, x)), np.degrees(np.arctan2(z, np.hypot(x, y)))


def path(case, scale):
    p = scale * np.array([1., 0., .25])
    t = SECONDS[:, None]
    if case == "direct":
        return p + (t / 600) * (CALLER - p)
    q = CALLER * (p[2] / CALLER[2])
    g = (np.hypot(t, 15) - 15) / (math.hypot(60, 15) - 15)
    xyz = p + (-1 if case == "mirror" else 1) * .07 * (q - p) * g
    if case == "smooth":
        xyz[:, 1] += .005 * scale * SECONDS / 60
    return xyz


def reference(u):
    # Compare great circle normals, with ordinary sums instead of a grid.
    a, p, z = [normalize(sum(u[abs(SECONDS - k) <= 10])) for k in (-60, 0, 60)]
    def towards(v):
        return normalize(np.cross(p, v)) @ normalize(np.cross(p, CALLER))
    def step(v):
        return math.degrees(math.acos(np.clip(p @ v, -1, 1)))
    az, el = directions(p)
    delta = abs((az - directions(CALLER)[0] + 180) % 360 - 180)
    return towards(z) + .3 * towards(a), step(a), step(z), delta, el


def official(recording, xyz):
    # A moved, invented row. Keep the original sealed exclusion guard enabled.
    b, h = directions(xyz)
    cb, ch = directions(CALLER)
    inputs = {"t/x": SECONDS + 120, "b/x": b, "h/x": h,
              "w/x": np.zeros(len(b), dtype=int), "l/x": np.zeros(len(b))}
    row = dict(seconds=240, out=False, first=28, last=30, bearing=cb, height=ch)
    rec = recording("synthetic", "x", inputs, [row])
    if not rec.sealed or len(rec.of) != 1:
        raise RuntimeError("Unexpected synthetic recording")
    score = rec.courses(np.array([[120.]]))
    return float(score.item())


def main():
    recording = load_scorer(pathlib.Path(sys.argv[1]))
    flags = []
    print("CG-01 | synthetic only | 161 clicks each | distances in m | angles in degrees")
    print("case       scale   course  crosscheck   pre    post   apart  height    range0     dRange  projected")
    for case in CASES:
        results = []
        for scale in SCALES:
            xyz = path(case, scale)
            u = normalize(xyz)
            score = official(recording, xyz)
            other, pre, post, apart, height = reference(u)
            p, z = xyz[80], xyz[140]
            start = math.dist(p, CALLER)
            change = math.dist(z, CALLER) - start
            along = (z - p) @ normalize(CALLER - p)
            print(f"{case:<10} {scale:5} {score:9.6f} {other:11.6f} {pre:6.3f} {post:7.3f}"
                  f" {apart:7.3f} {height:7.3f} {start:9.3f} {change:10.3f} {along:10.3f}")
            flags.append(np.isfinite(score) and abs(score - other) < 1e-9
                         and min(pre, post) >= .5 and apart >= 15 and height <= 60)
            results.append((u, score, start, change))
        (a, sa, da, ca), (b, sb, db, cb) = results
        if case == "direct":
            ok = min(sa, sb) > 0 and max(ca, cb) < 0
        else:
            ok = (np.max(np.linalg.norm(a - b, axis=1)) < 1e-9
                  and abs(sa - sb) < 1e-9 and abs(da - db) < 1e-6)
            if case == "primary":
                ok = ok and min(sa, sb) > 1.25 and ca * cb < 0 and min(abs(ca), abs(cb)) > 5
                primary = (ca, cb)
            else:
                sign = -1 if case == "mirror" else 1
                ok = (ok and sign * ca * primary[0] > 0 and sign * cb * primary[1] > 0
                      and (max(sa, sb) < -1.25 if case == "mirror" else min(sa, sb) > 1))
        flags.append(ok)
        print(case, "PASS" if all(flags[-3:]) else "FAIL")
    if not all(flags):
        raise SystemExit("At least one frozen requirement failed")
    print("All frozen requirements passed. Positive dRange means opening, positive projected means towards.")


if __name__ == "__main__":
    main()
