"""TWC-02. Use the exact #3799 assignments, then check closure on both sides."""
import contextlib
import hashlib
import importlib.util
import io
import json
import math
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch

import numpy as np
from scipy.spatial.transform import Rotation

from twist_closure import BUDGET, L, basis, closure

PINS = {
    "experiments/magnetic-twist/score.py": "a074d5885d7d87420e61e25520d211391dee6a706e51c7818cd4dd20e5a21b63",
    "tools/s06.py": "092ecc707559ce7471744e7e39e3f0cae945d99e6a143a38789cec0ae9a5b225",
}


class Sources:
    def __init__(self, root):
        self.path = Path(root)
        self.lookup = json.loads(self.path.read_text()) if self.path.is_file() else None

    def __truediv__(self, name):
        return Path(self.lookup[name]) if self.lookup is not None else self.path / name


def parent(folder):
    for f, digest in PINS.items():
        assert hashlib.sha256((Path(folder)/f).read_bytes()).hexdigest() == digest
    spec = importlib.util.spec_from_file_location("original", Path(folder)/next(iter(PINS)))
    module = importlib.util.module_from_spec(spec)
    sys.modules["original"] = module
    spec.loader.exec_module(module)
    assert Path(module.s06.__file__).resolve() == (Path(folder)/"tools/s06.py").resolve()
    return module


def samples(rec, limits):
    fs = Fraction(str(rec["fs"].item()))
    p = np.ravel(rec["p"]).astype(float)
    a, m = (rec[k].astype(float) for k in ("A", "M"))
    n = min(map(len, (p, a, m)))
    a, m, p = a[:n], m[:n], p[:n]
    am, mm = (np.linalg.norm(w, axis=1) for w in (a, m))
    m /= np.maximum(mm[:, None], 1e-12)
    axial = (m*a).sum(axis=1)
    perp = np.linalg.norm(a - m*axial[:, None], axis=1)
    ts = np.arange(n)/float(fs)
    ok = np.isfinite(p+am+mm+perp) & (am > 1e-10) & (mm > 1e-10) & (perp > 1e-10)
    ok &= (limits[0] <= ts) & (ts <= limits[1])
    scale = np.median(am[ok])
    return fs, np.stack([axial/scale, perp/scale, p], axis=1)


def load(base, folder):
    src = parent(base)
    data, tracks, stats = [], [], Counter()
    for tag, path, limits, marks, day, group in src.read(Sources(folder)):
        # Retain exactly the same repaired arrays for neighbourhoods around endpoints.
        record = []
        reader = src.s06.loadmat

        def retain(*args, **kwargs):
            record.append(reader(*args, **kwargs))
            return record[0]

        with patch.object(src.s06, "loadmat", side_effect=retain), contextlib.redirect_stdout(io.StringIO()):
            pairs = src.sample(tag, path, limits, marks, stats)
        assert len(record) == 1
        fs, raw = samples(record.pop(), limits)
        width = math.ceil(fs*Fraction(9, 10))
        t = np.arange(width+1)/float(fs)
        assert t[-1] >= L
        onsets = {line: u for u, line, _, _ in marks}
        used = []
        for line, lag, h, cue, ref in pairs:
            data.append((line, lag, day, group, h, [cue, ref]))
            series = []
            for dt, group_points in ((0, cue), (lag, ref)):
                u = onsets[line]+dt
                for j, (m, n, a) in zip((2, 4), group_points[2:], strict=True):
                    center = int((u+j)*fs)
                    used.append(center/float(fs))
                    assert int((u+1)*fs) <= center-width and center+width <= int((u+5)*fs)
                    assert np.allclose(raw[center, :2], [m@a, n@a], rtol=0, atol=1e-12)
                    side = raw[center + np.array([-1, 1])[:, None]*np.arange(width+1)]
                    assert np.isfinite(side).all() and np.min(side[:, :, 1]) > 0
                    series.append((t, side))
            tracks.append(series)
        assert not used or (np.diff(sorted(used)) > 2*L).all()
        del raw
    panel = src.Test(data)
    assert (len(data), sum(panel.line), sum(panel.offset), len(set(panel.group))) == (456, 871337, 5352, 6)
    keep = []
    check = panel.check_worlds

    def capture(d, cost):
        keep.append(d.copy())
        return check(d, cost)

    with patch.object(panel, "check_worlds", side_effect=capture), contextlib.redirect_stdout(io.StringIO()):
        panel.witnesses(BUDGET)
    d, = keep
    lo, hi = panel.bounds(BUDGET)
    flip = (lo == 0) & (hi == 1)
    assert flip.sum() == 87 and np.all(np.any(d != 0, axis=1) == flip)
    assert (panel.signed(d)[flip] < -1e-9).all() and (panel.signed(-d)[flip] > 1e-9).all()
    phi = (d[:, :, None]*np.array([-.5, .5])).reshape(len(d), 4)
    return panel, tracks, phi, flip


def signed_turn(points, angles):
    frames = []
    for (m, n, _), angle in zip(points.reshape(4, 3, 3), angles, strict=True):
        x = n*math.cos(angle) + np.cross(m, n)*math.sin(angle)
        frames.append(np.column_stack((x, np.cross(m, x), m)))
    R = Rotation.from_matrix(np.array(frames))
    return (R[0].inv()*R[1]).magnitude() - (R[2].inv()*R[3]).magnitude()


def assemble(panel, tracks, phi, flip, verbose=True):
    valid = flip.copy()
    profiles, checks, identities = [], [], []
    for i, schedule in enumerate(tracks):
        row = []
        h, r = panel.h[i], panel.rad[i]
        for angle, (t, side) in zip(phi[i], schedule, strict=True):
            sides = []
            for a, b, p in side.transpose(0, 2, 1):
                if flip[i]:
                    amp, diag, ok = closure(t, b, math.sin(angle), r)
                    checks.append(diag)
                    valid[i] &= ok
                    assert abs(math.asin(amp[0])-angle) < 1e-12
                    s = basis(t)@amp
                    assert max(abs(s)) < 1
                    x, y, z = b*np.sqrt(1-s*s)-r, b*s, a-h
                    plus = np.stack((x, y, z), axis=1)
                    minus = np.stack((x, -y, z), axis=1)
                    diff = (plus-minus)@np.array([r, 0, h])
                    err = max(abs(np.linalg.norm(plus, axis=1)-np.linalg.norm(minus, axis=1)).max(),
                              abs(diff).max())
                    identities.append(err)
                    valid[i] &= err < 1e-9
                else:
                    amp = np.zeros(3)
                sides.append(amp)
            row.append(sides)
        profiles.append(row)
        if flip[i]:
            one = signed_turn(panel.x[i], phi[i])
            two = signed_turn(panel.x[i], -phi[i])
            valid[i] &= one < -1e-9 and two > 1e-9
    profiles = np.array(profiles)
    profiles[~valid] = 0.
    if verbose:
        print("matched groups dates", len(valid), len(set(panel.group)), len(set(panel.day)))
        print("reversible closed failed half-intervals", sum(flip), sum(valid), sum(flip & ~valid), len(checks))
        maxima = np.max(checks, axis=0)
        print("peak cost_g %.9f max_rate_bound_deg_s %.6f" % tuple(maxima[:2]))
        for name, x in zip(("velocity_m_s", "position_m", "force_g"), [*maxima[2:], max(identities)]):
            print(name, "<1e-12" if x < 1e-12 else f"{x:.4e}")
        base = np.array([signed_turn(row, np.zeros(4)) for row in panel.x])
        assert np.max(abs(base-panel.base)) < 1e-9
        ref = np.where(base < -1e-9, 1., np.where(base > 1e-9, 0., .5))
        smaller, larger = np.where(valid, 1., ref), np.where(valid, 0., ref)
        print("omit n closed weighted_fraction smaller_call_low reference smaller_call_high spans_half")
        for label in ["none"] + sorted(set(panel.group)):
            mask = panel.group != label
            w = panel.weights(mask)
            lo, hi = w@larger, w@smaller
            print(label, sum(mask), sum(mask & valid),
                  *(f"{x:.6f}" for x in (w@valid, lo, w@ref, hi)), bool(lo < .5 < hi))
        print("PASS 23 digests, roster, floor clocks, disjoint supports and independent rotations")
    return valid, profiles


if __name__ == "__main__":
    assert __debug__
    assemble(*load(*sys.argv[1:]))
