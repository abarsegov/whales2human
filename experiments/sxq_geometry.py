"""Compare two released fits on the same delays, without looking at whale tracks."""
import json
from pathlib import Path
import re
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT/"adeon")]
import lander as a
from sxq_input import check, roster

ALT = ROOT/"depth-elsewhere/from-sound"


def unit(z):
    return z / np.linalg.norm(z, axis=-1, keepdims=True)


def sphere(n=4096):
    i = np.arange(n)
    z = 1 - 2*(i+.5)/n
    r = np.sqrt(1-z*z)
    t = i*np.pi*(3-np.sqrt(5))
    return np.column_stack([r*np.cos(t), r*np.sin(t), z])


# Columns are physical times in seconds relative to zero-based hydrophone 2.
B = np.array([[1., 0, 0], [0, 1., 0], [0, 0, 0], [0, 0, 1.]])
DELAYS = np.array([B[j]-B[i] for i, j in a.PAIRS])


def maps(cfg, alt):
    left = -np.array(cfg["T"]) @ (a.C*a.PINV) @ DELAYS
    w, v = np.linalg.eigh(alt["S"])
    assert np.all(w > 0)
    right = -(v*np.sqrt(w)) @ v.T
    return left, right


def compare(left, right, up, other):
    # For x in the first fitted frame, solve for delays yielding this x.
    x = sphere()
    d = np.linalg.solve(left, x.T).T
    transform = right @ np.linalg.inv(left)
    y = unit(d @ right.T)
    assert np.allclose(y, unit(x @ transform.T))
    u, s, vt = np.linalg.svd(transform)
    angle = np.degrees(np.arccos(np.clip((u @ vt @ unit(up)) @ unit(other), -1, 1)))
    def elevation(r, vertical):
        return np.degrees(np.arcsin(np.clip(r @ unit(vertical), -1, 1)))
    diff = np.abs(elevation(y, other)-elevation(x, up))
    return angle, np.percentile(diff, [50, 95, 100]), s


def fixture():
    # The physical time at sensor i decreases along the incoming bearing.
    x = sphere(17)
    t = -x @ a.VERT.T / a.C
    d = t[:, [0, 1, 3]]-t[:, [2]]
    left, right = maps({"T": np.eye(3)}, {"S": np.diag([4., 9., 16.])})
    assert np.allclose(x, d @ left.T)
    assert np.allclose(d @ right.T, -d*[2, 3, 4])
    turn = np.array([[0., 0, 1], [1., 0, 0], [0, 1., 0]])
    up = np.array([0., 0, 1])
    gap, err, s = compare(left, 2*turn @ left, up, turn @ up)
    assert gap < 1e-5 and err.max() < 1e-8 and np.allclose(s, 2)
    gap, err, _ = compare(left, -left, up, up)
    assert gap > 179.99 and err[-1] > 175


def inspect(cal, verbose=False):
    fixture()
    _, files = roster(cal)
    configs = {site+f[4:7]: cfg for f, (site, cfg, _) in files.items()}
    second = json.loads(check(ALT/"arrays.json", "dee96b8e57b484e8bf9decc7d768ab4da1534653"))
    audit = check(ALT/"two-verticals/leans.txt", "93b4ca151c8c22c67a22d445777fd9580f26265d").decode()
    if verbose:
        print("Common-delay and frame fixtures passed")
        print("Array periods min-days min-pairs vertical-deg abs-elevation-deg(p50 p95 max) singular-values eligible")
    keep = set()
    for k, cfg in sorted(configs.items()):
        counts = re.findall(r"^"+k+r" .*?100 clicks, (\d+) days, (\d+) pairs", audit, re.M)
        assert len(counts) == (2 if k == "wil511" else 1)
        days, pairs = np.array(counts, dtype=int).min(axis=0)
        alt = second[k]
        gap, err, scales = compare(*maps(cfg, alt), np.array(cfg["up"]), np.array(alt["up"]))
        passed = days >= 2 and pairs >= 100 and gap < 5 and err[1] < 5
        if passed:
            keep.add(k)
        if verbose:
            print(k, len(counts), days, pairs, *(f"{v:.5f}" for v in (gap, *err, *scales)), int(passed))
    return keep


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    inspect(sys.argv[1], True)
