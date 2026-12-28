"""Independent routing of putative echo pairs and blocked orientation check."""
import csv
from datetime import datetime
from hashlib import sha1, sha256
import json
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from eax_verify import axis as check_axis, lag as check_lag

COS6 = np.cos(np.radians(6.))
COS3 = np.cos(np.radians(3.))


def unit(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def config(path, pin):
    raw = Path(path).read_bytes()
    assert sha1(b"blob %d\0" % len(raw)+raw).hexdigest() == pin
    return json.loads(raw)["bleAMAR705"]


def link(t, u):
    if len(t) < 14:
        return []
    # Sparse list of ordered time neighbours.
    stop = np.searchsorted(t, t+1.16, side="right")
    start = np.searchsorted(t, t+.04)
    i = np.repeat(np.arange(len(t)), stop-start)
    j = np.concatenate([np.arange(l, r) for l, r in zip(start, stop)])
    dot = (u[i]*u[j]).sum(1)
    use = (dot <= COS6) & (dot >= np.cos(np.radians(100.)))
    i, j = i[use], j[use]
    if len(i) < 7:
        return []
    lag = t[j]-t[i]
    scale = np.sqrt(2-2*COS3)
    tree = cKDTree(np.c_[u[i]/scale, u[j]/scale, lag/.008])
    # The infinity-norm box is only a prefilter. Check both spherical caps.
    candidates = tree.query_ball_tree(tree, 1+1e-10, p=np.inf)
    groups = []
    for k, near in enumerate(candidates):
        if len(near) < 7:
            continue
        a = np.array(near)
        a = a[(u[i[a]] @ u[i[k]] >= COS3) & (u[j[a]] @ u[j[k]] >= COS3)
              & (np.abs(lag[a]-lag[k]) <= .008)]
        if len(a) >= 7:
            groups.append((-len(a), k, a))
    used, rows = set(), []
    for count, k, a in sorted(groups, key=lambda r: r[:2]):
        if i[k] in used or j[k] in used:
            continue
        ids, seen = [], set()
        for h in a[np.lexsort((a, abs(lag[a]-lag[k])))]:
            if i[h] in used or j[h] in used or i[h] in seen or j[h] in seen:
                continue
            ids.append(h)
            seen.update([i[h], j[h]])
        if len(ids) < 7 or np.ptp(t[i[ids]]) < 5:
            continue
        first, second = (unit(u[x[ids]].mean(0)) for x in (i, j))
        if first @ second > COS6:
            continue
        used.update(seen)
        rows.append([np.median(t[i[ids]]), len(ids), *first, *second, np.median(lag[ids])])
    return sorted(rows)


def fixture():
    a = np.array([1., 0., 0.])
    b = unit(np.array([1., 0., .5]))
    lag = check_lag(a, b, np.array([0., 0., 1.]))
    t = np.arange(8)*1.5
    ts, rays = np.c_[t, t+lag].ravel(), np.tile([a, b], (8, 1))
    g, = link(ts, rays)
    assert g[1] == 8 and abs(g[-1]-lag) < 1e-12
    assert not link(ts[:12], rays[:12])


def collect(folder, transform, gate):
    with open(gate, newline="", encoding="utf-8-sig") as src:
        rows = [r for r in csv.DictReader(src) if r["recording"].startswith("AMAR705.")]
    assert len(rows) == 51
    names = [row["recording"] for row in rows]
    assert len(set(names)) == len(rows)
    result = []
    for k, row in enumerate(rows):
        path = Path(folder)/(Path(names[k]).stem+".npz")
        with np.load(path, allow_pickle=False) as z:
            d, noise = z["d"], z["noise"]
            assert sha256(d.tobytes()+noise.tobytes()).hexdigest() == row["sha256_d_noise"]
        v = d[:, 2:5].astype(float) @ transform.T
        mask = (d[:, 1] >= 14) & (d[:, 7] >= .55) & (abs(np.linalg.norm(v, axis=1)-1) <= .1)
        u, t = unit(v[mask]), d[mask, 0].astype(float)
        assert np.all(np.diff(t) >= 0)
        for window in np.unique(t//30):
            z = t//30 == window
            for group in link(t[z], u[z]):
                result.append([k, *group])
    return names, np.asarray(result, dtype=float).reshape(-1, 10)


def blocks(names):
    dates = [n.split(".")[1][:8] for n in names]
    mapping = {}
    prev, block = None, 0
    for s in sorted(set(dates)):
        day = datetime.strptime(s, "%Y%m%d")
        block += int(not prev or (day-prev).days > 1)
        mapping[s], prev = block, day
    return np.array(dates), np.array([mapping[d] for d in dates])


def first(mode, folder, depth, gate, target):
    fixture()
    t = np.asarray(config(depth, "a89bca1fdadfdd5b02ebf77feac265e36b5bf357")["T"])
    names, z = collect(folder, t, gate)
    dates, codes = blocks(names)
    idx = z[:, 0].astype(int)
    print("Synthetic path and insufficient-pair checks passed, 51 detector digests matched")
    print("Groups, distinct pairs, files, days, blocks", len(idx), int(z[:, 2].sum()),
          len(set(idx)), len(set(dates[idx])), len(set(codes[idx])))
    for d in np.unique(dates):
        m = dates[idx] == d
        print(d, "files with groups/all", len(set(idx[m])), int(sum(dates == d)),
              "groups", int(m.sum()), "pairs", int(z[m, 2].sum()))
    print("Groups SHA256", sha256(z.astype("<f8").tobytes()).hexdigest())
    np.savez(target, names=np.array(names), z=z)



def weights(ids, day):
    c = np.bincount(ids)
    active = np.nonzero(c)[0]
    count = {d: sum(day[active] == d) for d in sorted(set(day[active]))}
    w = np.array([1./(len(count)*count[day[k]]*c[k]) for k in ids])
    assert np.isclose(w.sum(), 1.)
    return w


def acute(u, v):
    return np.degrees(np.arctan2(np.linalg.norm(np.cross(u, v)), abs(u @ v)))


def fit(normals, w, verify=False):
    base = w.copy()
    for step in range(6):
        s = normals.T @ (w[:, None]*normals)
        values, vectors = np.linalg.eigh(s)
        assert values[1] > values[0]+1e-12
        up = vectors[:, 0]
        if verify:
            assert acute(up, check_axis(normals, w)) < 1e-7
        w = base/(1+(normals @ up/np.sin(np.radians(5.)))**2)
    return up


def folds(day, codes, ids):
    split = []
    for h in sorted(set(codes[ids])):
        held = codes[ids] == h
        train = ~held
        split.append((h, train, held, weights(ids[train], day)))
    return split


def cross(normals, split, w, verify=False):
    angles = np.full(len(normals), np.nan)
    estimates = []
    for h, train, held, local in split:
        up = fit(normals[train], local, verify)
        estimates.append(up)
        angles[held] = np.degrees(np.arcsin(np.clip(abs(normals[held] @ up), 0, 1)))
    assert np.isfinite(angles).all()
    return w @ angles, estimates


def rotations(normals, split, w, dates):
    days, indices = np.unique(dates, return_inverse=True)
    rng = np.random.default_rng(4314705)
    values = []
    for trial in range(199):
        q = Rotation.random(len(days), random_state=rng).as_matrix()
        rotated = np.einsum("nij,nj->ni", q[indices], normals)
        values.append(cross(rotated, split, w)[0])
    return np.asarray(values)


def evaluate(mode, path, *refs):
    with np.load(path, allow_pickle=False) as group:
        names, z = group["names"], group["z"]
    day, codes = blocks(names)
    ids = z[:, 0].astype(int)
    first, second = z[:, 3:6], z[:, 6:9]
    assert len(z) and len(set(codes[ids])) >= 2
    normal = unit(np.cross(first, second))
    w = weights(ids, day)
    split = folds(day, codes, ids)
    full = fit(normal, w, True)
    observed, estimates = cross(normal, split, w, True)
    random = rotations(normal, split, w, day[ids])
    passes = len(split) >= 6 and sum(random <= observed) <= 1
    print("Verified all observed eigenvector and weighted SVD fits")
    print("Held-out plane error degrees", f"{observed:.6f}", "blocks", len(split))
    print("Date rotations min/median/max", *(f"{v:.6f}" for v in np.percentile(random, [0,50,100])))
    print("Controls no worse than observed", int(sum(random <= observed)), "/199, pass", bool(passes))
    if mode == "geometry":
        geometry(refs, full, estimates, split, first, second, z, w, ids, day, passes)



def delay(first, second, up, H):
    a, b = (np.arcsin(np.clip(x @ up, -1., 1.)) for x in (first, second))
    # Compare to the independent range solution with the same two elevations
    # projected into one vertical plane, irrespective of their azimuth noise.
    va, vb = ([np.cos(t), 0., np.sin(t)] for t in (a, b))
    test = check_lag(va, vb, [0., 0., 1.], H)
    if b <= a or b+a <= 0:
        assert test is None
        return np.inf
    result = 2*H/1500 * np.sin((b-a)/2)/np.cos((b+a)/2)
    assert test is not None and abs(test-result) < 1e-8
    return result


def geometry(refs, full, estimates, split, first, second, z, w, ids, day, passes):
    depth = config(refs[0], "a89bca1fdadfdd5b02ebf77feac265e36b5bf357")
    far = config(refs[1], "6519aebe4bd7adb5685e15fcd88fbf88392a85ef")
    p, _, vt = np.linalg.svd(np.array(far["T"]) @ np.array(depth["T"]).T)
    ref, rough = unit(np.array(depth["up"])), unit(np.array(far["up"]) @ p @ vt)
    print("Full axis angle to depth and transported rough", f"{acute(full,ref):.5f}",
          f"{acute(full,rough):.5f}")
    held_axis = np.zeros_like(first)
    tilts = []
    for (h, train, held, local), u in zip(split, estimates):
        sign = np.sign(local @ ((second[train]-first[train]) @ u))
        assert sign != 0
        held_axis[held] = sign*u
        tilts.append(acute(u, ref))
        print("Omitted", h, *np.unique(day[ids[held]]), "degrees to depth/rough",
              f"{tilts[-1]:.5f}", f"{acute(u, rough):.5f}")
    shifted = z[:, -1].copy()
    keep = np.zeros(len(z), dtype=bool)
    for k in np.unique(ids):
        idx = np.flatnonzero(ids == k)
        idx = idx[np.argsort(z[idx, 1], kind="stable")]
        if len(idx) >= 2:
            keep[idx] = True
            shifted[idx] = np.roll(z[idx, -1], len(idx)//2)
    paired = weights(ids[keep], day)
    print("Delay comparisons", sum(keep), "groups", len(np.unique(ids[keep])), "files")
    for height in (868., 900.):
        pred = np.array([delay(a, b, v, height) for a, b, v in zip(first, second, held_axis)])
        ok = abs(pred-z[:, -1]) <= .025
        valid = np.isfinite(pred)
        wrong = abs(pred-shifted) <= .025
        observed, null = paired @ ok[keep], paired @ wrong[keep]
        if height == 868.:
            margin = observed-null
        print("Height", int(height), "valid", int(sum(valid)), "raw hits", int(sum(ok)),
              "weighted valid/all hits", f"{w@valid:.6f}", f"{w@ok:.6f}")
        print("  paired hit/shift/gain", *(f"{x:.6f}" for x in (observed, null, observed-null)))
    print("Within angle bounds", bool(acute(full, ref) <= 5 and max(tilts) <= 10))
    print("All gates passed", bool(passes and acute(full, ref) <= 5 and max(tilts) <= 10 and margin >= .1))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if sys.argv[1] == "group":
        first(*sys.argv[1:])
    elif sys.argv[1] in ("planes", "geometry"):
        evaluate(*sys.argv[1:])
    else:
        raise ValueError(sys.argv[1])
