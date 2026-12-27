"""BT. Run geometry, scores, checks separately with the original forecast directory."""
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import contextlib
import io
import sys
import warnings

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "forecast"))
import forecast as F
import bt_reference as R

HASHES = {
    "forecast.py": "f034d8db6cb2cbc63780dd03dfd0c12d62046cc19411492a399e3a4ab66b26f0",
    "2017-2018.csv.gz": "06729f80ef6c5dec3c45b8c0662bc87da3d5834e38755fcf4b3bafbe293b8acf",
    "2018-2019.csv.gz": "68889e9ddad3e01be00f22817b2ff5504242648e23198a14a9b78940441da73c",
    "2019-2020.csv.gz": "b9ca061b65d40da193212dc7abe95c4c900007457bc58af1634baa7b7b4d91be",
}
KINDS = ("side", "depth", "rate")
DEV, TEST = F.FILES["development"][0], F.FILES["test"][0]
A, P, M, C = "original", "minutes", "tracks", "both"


def verify():
    for file, digest in HASHES.items():
        if sha256((F.HERE / file).read_bytes()).hexdigest() != digest:
            raise ValueError("Check source version and LF endings for " + file)


def window(b, start):
    n = b.shape[1]
    t = np.pad(b, ((0, 0), (2, 2)), constant_values=np.nan)
    x = t[:, 2+start:2+start+n]
    y = t[:, 3+start:3+start+n]
    z = np.where(np.isfinite(x), x, y)
    d = F.turn(np.where(np.isfinite(y), y, z) - z)
    opposed = np.abs(np.abs(d) - 180) <= 1e-12
    return z + np.where(opposed, 0, d / 2), int(opposed.sum())


def median(b):
    vals = np.full(len(b), np.nan)
    wide = tied = 0
    for i, row in enumerate(b):
        x = row[np.isfinite(row)]
        if not len(x):
            continue
        u = np.sort((x - x[0]) % 360)
        gaps = u - np.r_[u[-1] - 360, u[:-1]]
        cuts = np.flatnonzero(gaps.max() - gaps <= 1e-12)
        j = cuts[0]
        vals[i] = x[0] + np.median(np.r_[u[j:], u[:j] + 360])
        tied += int(len(cuts) > 1)
        wide += int(gaps.max() <= 180 + 1e-12)
    return vals, tied, wide


@lru_cache(None)
def data(kind, name):
    v, b, _, rec, site = F.table(kind, name)
    h = F.stamp(rec)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        if kind == "depth":
            v = v - F.usual(v, h, rec, site)[:, None]
        whole = np.nanmean(v, 1)
    return v, b, rec, site, h, whole, F.window(v, -2, -1), F.window(v, 1, 2)


def directions(b, mode, rotation):
    if rotation:
        b = F.turn(b + rotation)
    if mode in (P, C):
        bp, p = window(b, -2)
        bn, q = window(b, 1)
    else:
        bp, bn = F.window(b, -2, -1), F.window(b, 1, 2)
        p = q = 0
    if mode in (M, C):
        mid, ties, wide = median(b)
    else:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            mid = np.nanmedian(b, 1)
        ties = wide = 0
    return bp, bn, mid, (p, q, ties, wide)


def apart(d, rounded):
    a = abs(F.turn(d))
    return (np.round(a, 10) if rounded else a) >= F.APART


def draw(candidates, rng, shared, key):
    if not len(candidates):
        return -1
    if not shared:
        return rng.choice(candidates)
    # One deterministic uniform quantile per forecast and type, shared by variants.
    u = int.from_bytes(sha256(key.encode("utf8")).digest()[:8], "big")
    return candidates[u * len(candidates) // 2**64]


@lru_cache(None)
def cases(kind, names, mode, rotation=0, shared=False, exact=False):
    out = []
    for name in names:
        v, b, rec, site, hour, whole, past, nxt = data(kind, name)
        bp, bn, mid, _ = directions(b, mode, rotation)
        rounded = mode in (C, M) and not exact
        rng = np.random.default_rng(1)
        for s in np.unique(site):
            S = np.flatnonzero((site == s) & np.isfinite(whole))
            for i in S:
                sep = apart(mid[S] - mid[i], rounded)
                here = S[(rec[S] == rec[i]) & (S != i) & sep]
                times = np.flatnonzero(np.isfinite(past[i]) & np.isfinite(nxt[i]))
                if not len(here) or not len(times):
                    continue
                back = hour[i] - hour[S]
                old = S[(back >= F.HOUR[0]) & (back <= F.HOUR[1]) & sep]
                far = S[abs(back) >= 72]
                day = s + rec[i].split(".")[1][:8]
                for m in times:
                    J = here[np.isfinite(past[here, m])]
                    if not len(J):
                        continue
                    key = f"BT03/{kind}/{name}/{rec[i]}/{i}/{m}/"
                    h = draw(old, rng, shared, key + "hour")
                    f = draw(far, rng, shared, key + "far")

                    def see(x, a):
                        if kind == "side":
                            return x * np.cos(np.radians(a - bn[i, m]))
                        return x

                    other = see(past[J, m], bp[J, m])
                    group = np.mean(other)
                    for j, val in zip(J, other):
                        out.append((name, rec[i], day, hour[i], i, m, 1 / len(J), nxt[i, m],
                                    val, group, past[i, m],
                                    see(whole[h], mid[h]) if h >= 0 else np.nan,
                                    see(whole[f], mid[f]) if f >= 0 else np.nan, j, h, f))
    fields = "name rec day hour whale minute share y another group own hour_mate stranger j h f"
    return {k: np.array(x) for k, x in zip(fields.split(), zip(*out))}


def ids(c):
    out = {(name, i, m, j): z for z, (name, i, m, j) in
           enumerate(zip(c["name"], c["whale"], c["minute"], c["j"]))}
    assert len(out) == len(c["y"])
    return out


def overlap(x, y):
    a, c = ids(x), ids(y)
    keys = sorted(a.keys() & c.keys())
    return np.array([a[k] for k in keys]), np.array([c[k] for k in keys])


def equal(x, y):
    for col, v in x.items():
        if v.dtype.kind == "f":
            np.testing.assert_allclose(v, y[col], rtol=0, atol=1e-9, equal_nan=True, err_msg=col)
        else:
            np.testing.assert_array_equal(v, y[col], err_msg=col)


def geometry():
    print("kind season tracks valid changed_mid changed_bp changed_bn antipodal_bp bn ties wide",
          "original both lost gained changed_another sign_flips threshold_links")
    for kind in KINDS:
        for name in DEV + TEST:
            _, b, rec, site, _, _, past, nxt = data(kind, name)
            a = directions(b, A, 0)
            bp, bn, mid, desc = directions(b, C, 0)
            assert R.check(b, bp, bn, mid)
            x, y = (cases(kind, (name,), mode) for mode in (A, C))
            equal(F.cases(kind, (name,)), x)
            for shift in (90, 180):
                dirs = directions(b, C, shift)
                for old, new in zip((bp, bn, mid), dirs):
                    assert np.array_equal(np.isfinite(new), np.isfinite(old))
                    assert np.nanmax(abs(F.turn(new - shift - old))) < 1e-8
                equal(y, cases(kind, (name,), C, shift))
            groups = defaultdict(list)
            for i, r in enumerate(rec):
                groups[(site[i], r)].append(i)
            keys = set()
            for group in groups.values():
                if len(group) >= 2:
                    for i, m, j in R.keys(mid[group], past[group], nxt[group], rec[group]):
                        keys.add((name, group[i], m, group[j]))
            assert keys == set(ids(y))
            l, r = overlap(x, y)
            u, v = x["another"][l], y["another"][r]
            changed = [int((abs(F.turn(a[k] - z)) > 1e-8).sum())
                       for k, z in ((2, mid), (0, bp), (1, bn))]
            threshold = len(set(ids(y)) ^ set(ids(cases(kind, (name,), C, exact=True))))
            print(kind, name, len(mid), np.isfinite(mid).sum(), *changed, *desc,
                  len(x["y"]), len(y["y"]), len(x["y"])-len(l), len(y["y"])-len(r),
                  (abs(u-v) > 1e-8).sum(), (u*v < 0).sum(), threshold)
    print("original columns, independent masks/directions/rosters and rotations passed")


if __name__ == "__main__":
    verify()
    if sys.argv[1] == "geometry":
        geometry()
