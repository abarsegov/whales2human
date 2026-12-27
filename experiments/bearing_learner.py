"""BL-01 to 03. Run beside bearing_table.py with the pinned forecast/ directory."""
import contextlib
import hashlib
import io
import os
from pathlib import Path
import sys
import warnings

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / "forecast")]

import numpy as np
import sklearn
import bearing_table as B
import bt_reference as R
import forecast as F
import learn as L

DEV, TEST = B.DEV, B.TEST
ALL = DEV + TEST
KIND = ("side", "depth", "rate")
PLANTS = ((.2, "always"), (.4, "close"), (.4, "above"))


def verify():
    B.verify()
    assert hashlib.sha256((F.HERE / "learn.py").read_bytes()).hexdigest() == (
        "48af8b54f1d02cc6074fdc1e1b233dd69378773e8f0dae9879c4fc929dbb4298")
    assert L.SEEDS == 10 and L.SHAPE["max_iter"] == 80
    print("numpy", np.__version__, "sklearn", sklearn.__version__)


def center(b, correct, audit):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        old = np.nanmedian(b, axis=1)
    if not correct:
        return old
    new, tied, wide = B.median(b)
    assert not tied and not wide
    if audit:
        assert R.check(b, B.window(b, -2)[0], B.window(b, 1)[0], new)
        for shift in (90, 180):
            alt = B.median(F.turn(b + shift))[0]
            assert np.array_equal(np.isfinite(alt), np.isfinite(new))
            assert np.nanmax(abs(F.turn(alt - shift - new))) < 1e-9
    return np.where(abs(F.turn(new-old)) < 1e-9, old, F.turn(new))


def features(P, group, angles, i, kind):
    a = abs(F.turn(angles[group] - angles[i]))
    selected = np.argmin(a)
    x = P[group].copy()
    if kind == "side":
        x[:, :4] *= np.cos(np.radians(angles[group] - angles[i]))[:, None]
    nearest = x[selected]
    count = np.isfinite(x).sum(0)
    avg = np.where(count, np.nansum(x, 0) / np.maximum(count, 1), np.nan)
    return np.r_[nearest, avg, nearest-P[i], a[selected], len(group)], group[selected]


def cases(kind, correct, plant=None, names=ALL, audit=False):
    rows = []
    for name in names:
        values = [B.data(k, name)[0] for k in L.KINDS[kind]]
        _, b, rec, site, hour, _, past, nxt = B.data(kind, name)
        angles = center(b, correct, audit)
        history = {m: np.concatenate([L.past(v, m) for v in values], axis=1) for m in range(1, 28)}
        rng = np.random.default_rng(2)
        for s in np.unique(site):
            tracks = np.flatnonzero(site == s)
            for i in tracks:
                same = tracks[(rec[tracks] == rec[i]) & (tracks != i)
                              & B.apart(angles[tracks] - angles[i], correct)]
                if not len(same):
                    continue
                gap = hour[i] - hour[tracks]

                def pick(mask):
                    choices = np.unique(rec[tracks[mask]])
                    return tracks[rec[tracks] == rng.choice(choices)] if len(choices) else tracks[:0]

                far = pick(abs(gap) >= 72)
                old = pick((gap >= F.HOUR[0]) & (gap <= F.HOUR[1]))
                for m, P in history.items():
                    if not (np.isfinite(past[i, m]) and np.isfinite(nxt[i, m])):
                        continue
                    groups = [x[np.isfinite(past[x, m])] for x in (same, far, old)]
                    if not len(groups[0]) or not len(groups[1]):
                        continue
                    true, j = features(P, groups[0], angles, i, kind)
                    stranger, _ = features(P, groups[1], angles, i, kind)
                    earlier = (features(P, groups[2], angles, i, kind)[0]
                               if len(groups[2]) else np.full_like(true, np.nan))
                    y = nxt[i, m]
                    difference = true[0] - P[i, 0]
                    if plant and np.isfinite(difference):
                        size, rule = plant
                        active = {"always": True, "close": true[-2] < 40, "above": difference > 0}
                        y += size * difference * active[rule]
                    rows.append((name, rec[i], s+rec[i].split(".")[1][:8], hour[i], y, past[i, m],
                                 np.r_[P[i], m], true, stranger, earlier, 1., i, m, j, rec[far[0]],
                                 rec[old[0]] if len(old) else ""))
    keys = "name rec day hour y last own true strange earlier share i m j far old"
    return {k: np.array(col) for k, col in zip(keys.split(), zip(*rows))}


def intersection(a, c):
    def index(z):
        result = {key: k for k, key in enumerate(zip(z["name"], z["i"], z["m"]))}
        assert len(result) == len(z["y"])
        return result
    p, q = index(a), index(c)
    common = [k for k in p if k in q]
    return np.array([p[k] for k in common]), np.array([q[k] for k in common])


def inputs():
    print("outcome season native corrected removed added nearest features far_record old_record far_X old_X")
    for kind in KIND:
        native = cases(kind, False)
        ref = L.cases(kind, ALL)
        for key in ref:
            np.testing.assert_array_equal(native[key], ref[key], err_msg=key)
        corrected = cases(kind, True, audit=True)
        for name in ALL:
            a, c = [B.subset(z, z["name"] == name) for z in (native, corrected)]
            ia, ic = intersection(a, c)
            for key in ("own", "y", "day", "rec"):
                np.testing.assert_array_equal(a[key][ia], c[key][ic])
            counts = []
            for key in ("j", "true", "far", "old", "strange", "earlier"):
                u, v = a[key][ia], c[key][ic]
                if u.ndim == 2:
                    counts.append((~np.isclose(u, v, atol=1e-9, rtol=0, equal_nan=True)).any(1).sum())
                else:
                    counts.append((u != v).sum())
            print(kind, name, len(a["y"]), len(c["y"]), len(a["y"])-len(ia), len(c["y"])-len(ic),
                  *counts)
    print("All native features exactly match learn.py. Reference directions and rotations agree.")


if __name__ == "__main__":
    verify()
    if sys.argv[1] == "inputs":
        inputs()
