"""Coordinate-origin audit for PR 2331, with inputs in the adjacent forecast folder."""
import csv
import gzip
import hashlib
import os
from pathlib import Path
import sys

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / "forecast"), str(ROOT)]
import numpy as np
import forecast as F
import strict as S

DEV, *TEST = ("2018-2019", "2017-2018", "2019-2020")
KINDS = ("depth", "side", "rate")
HASH = {
    DEV: "68889e9ddad3e01be00f22817b2ff5504242648e23198a14a9b78940441da73c",
    TEST[0]: "06729f80ef6c5dec3c45b8c0662bc87da3d5834e38755fcf4b3bafbe293b8acf",
    TEST[1]: "b9ca061b65d40da193212dc7abe95c4c900007457bc58af1634baa7b7b4d91be",
}


def bearing(b, offset=None, circular=True):
    # Use centidegrees for single angles and half-centidegrees for midpoints.
    raw = np.rint(b * 100)
    if offset is not None:
        raw = (raw + 100 * offset + 18000) % 36000 - 18000
    buf = np.pad(raw, ((0, 0), (2, 0)), constant_values=np.nan)
    a, z = buf[:, :-2], buf[:, 1:-1]
    a, z = np.where(np.isnan(a), z, a), np.where(np.isnan(z), a, z)
    if not circular:
        return a + z
    arc = (z - a + 18000) % 36000 - 18000
    return np.where(abs(arc) == 18000, np.nan, (2*a + arc + 36000) % 72000 - 36000)


def turn(q):
    return (q + 36000) % 72000 - 36000


def fixtures():
    b = np.array([[179., -179., 0.], [-40., 140., 0.], [np.nan, 12., 0.]])
    v = bearing(b)
    assert v[0, 2] == -36000 and bearing(b, circular=False)[0, 2] == 0
    assert np.isnan(v[1, 2]) and v[2, 2] == 2400
    for r in (0, 90, 180, 270):
        np.testing.assert_equal(turn(bearing(b, r) - 200*r), v)
    print("seam, opposite, singleton, and rotation fixtures passed")


def pairs(name, kind):
    path = F.HERE / (name + ".csv.gz")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == HASH[name]
    with gzip.open(path, "rt") as fh:
        keys = list(dict.fromkeys((x["recording"], x["whale"]) for x in csv.DictReader(fh)))
    v, b, _, rec, site = F.table(kind, name)
    assert [k[0] for k in keys] == list(rec)
    hour = F.stamp(rec)
    if kind == "depth":
        v -= S.usual(v, hour, rec, site)[:, None]
    past, target = F.window(v, -2, -1), F.window(v, 1, 2)
    past[~(F.window(S.ranges(name, v.shape), -2, -1) <= S.FAR)] = np.nan
    indices = []
    for r in np.unique(rec):
        idx = np.flatnonzero(rec == r)
        ok = np.isfinite(past[idx])
        focal = ok & np.isfinite(target[idx])
        i, m, j = np.nonzero(focal[:, :, None] & ok.T[None, :, :])
        indices.extend(zip(idx[i[i != j]], m[i != j], idx[j[i != j]]))
    i, m, j = np.array(indices).T
    stamp = np.array([r.split(".")[1][:8] for r in rec])
    id_whale = np.array([k[1] for k in keys])
    batch = dict(name=np.repeat(name, len(i)), rec=rec[i], day=np.char.add(site[i], stamp[i]),
                 whale=i, minute=m, partner=j, y=target[i, m], own=past[i, m], other=past[j, m],
                 focal=id_whale[i], peer=id_whale[j])
    bp = F.window(b, -2, -1)
    batch["native"] = F.turn(bp[j, m] - bp[i, m])
    batch["left"] = np.stack([np.where(m > 1, b[u, m-2], np.nan) for u in (i, j)]).T
    batch["right"] = np.stack([b[u, m-1] for u in (i, j)]).T
    for offset in (None, 0, 90, 180, 270):
        for circular in (False, True):
            est = bearing(b, offset, circular)
            q = turn(est[j, m] - est[i, m]) / 200
            key = ("C" if circular else "A") + ("" if offset is None else str(offset))
            batch[key] = q
    return batch


def counts(d):
    a, c = abs(d["A"]), abs(d["C"])
    old, new = a >= 15, c >= 15
    flip = old & new & ((a - 90) * (c - 90) < 0)
    return (len(old), int(old.sum()), int(new.sum()), int((old & ~new).sum()),
            int((new & ~old).sum()), int(flip.sum()))


def inventory():
    from bo_check import check
    fixtures()
    print("kind season potential arith circle lost added reversed exact-v-float undefined")
    for kind in KINDS:
        for n in [DEV, *TEST]:
            d = pairs(n, kind)
            row = counts(d)
            ref = check(F.HERE, n, kind)
            assert tuple(ref) == row, (kind, n, ref, row)
            ar, ci = d["A"], d["C"]
            float_only = (abs(d["native"]) >= 15) != (abs(ar) >= 15)
            print(kind, n, *row, float_only.sum(), np.isnan(ci).sum())
            # Show at most one example per phenomenon in each panel.
            for label, k in (("lost", (abs(ar) >= 15) & (abs(ci) < 15)),
                             ("added", (abs(ar) < 15) & (abs(ci) >= 15)),
                             ("reversed", (abs(ar) >= 15) & (abs(ci) >= 15)
                              & ((abs(ar)-90)*(abs(ci)-90) < 0))):
                if k.any():
                    t = np.flatnonzero(k)[0]
                    print(" ", label, d["rec"][t], d["focal"][t], d["peer"][t],
                          "minute", d["minute"][t], "first", *d["left"][t], "second",
                          *d["right"][t], "angles", ar[t], ci[t])
    print("nine independent counts agree")


if __name__ == "__main__" and sys.argv[1] == "links":
    inventory()


def select(batches, angle, kind):
    pieces = []
    for b in batches:
        k = abs(b[angle]) >= F.APART
        d = {key: b[key][k] for key in ("name", "day", "rec", "whale", "minute", "own", "y")}
        d["another"] = b["other"][k].copy()
        if kind == "side":
            d["another"] *= np.cos(np.radians(b[angle][k]))
        _, ix, nn = np.unique(np.stack([d["whale"], d["minute"]], axis=1),
                              axis=0, return_inverse=True, return_counts=True)
        d["share"] = 1 / nn[ix]
        pieces.append(d)
    return {key: np.concatenate([d[key] for d in pieces]) for key in pieces[0]}


def estimates(x):
    return 100 * (x[..., [0, 2]] - x[..., [1, 3]]) / x[..., [0]]


def fit_line(tr, te):
    w0, w = F.weights(tr), F.weights(te)
    columns = [te["y"]**2]
    for rule in ("another whale", "its own", F.BOTH):
        beta = F.fit(tr, rule, w0)
        columns.append((te["y"] - F.design(te, rule) @ beta)**2)
    sites, idx = np.unique(te["day"], return_inverse=True)
    sums = np.stack([np.bincount(idx, w*x) for x in columns], axis=1)
    return sites, sums


def draws(a):
    r = np.random.default_rng(0).integers(len(a), size=(4000, len(a)))
    return estimates(a[r].sum(1))


def fmt(arr):
    return " ".join(f"{x:+.6f}" for x in np.ravel(arr))


def interval(bs):
    return np.percentile(bs, [2.5, 97.5], axis=0)


def aligned(a, b):
    days = np.union1d(a[0], b[0])
    def fill(pair):
        x = np.zeros((len(days), 4))
        x[np.searchsorted(days, pair[0])] = pair[1]
        return x
    return days, fill(a), fill(b)


def linear():
    import re
    ref = (F.HERE / "strict.txt").read_text().splitlines()
    print("scores in points: partner over zero, then increment over own")
    for kind in KINDS:
        dev = [pairs(DEV, kind)]
        test = [pairs(n, kind) for n in TEST]
        for d in [*dev, *test]:
            for o in (0, 90, 180, 270):
                np.testing.assert_equal(d["C" + str(o)], d["C"])
        results = {}
        print(kind, "rule train test dates changedTestLinks vs native, scores and 95% bounds")
        for angle in ("native", "A", "C", "A0", "A90", "A180", "A270", "C0", "C90", "C180", "C270"):
            tr, te = select(dev, angle, kind), select(test, angle, kind)
            if angle == "native":
                for names, table in [([DEV], tr), (TEST, te)]:
                    raw = S.cases(kind, names)
                    for key in ("rec", "day", "minute", "whale", "name"):
                        np.testing.assert_equal(raw[key], table[key])
                    for key in ("own", "y", "another", "share"):
                        np.testing.assert_allclose(raw[key], table[key], atol=1e-10, rtol=0)
            days, vals = fit_line(tr, te)
            results[angle] = (days, vals)
            point = estimates(vals.sum(0))
            band = interval(draws(vals))
            diff = sum(np.sum((abs(t[angle]) >= 15) != (abs(t["native"]) >= 15)) for t in test)
            print(angle, len(tr["y"]), len(te["y"]), len(days), diff, fmt(point), fmt(band.T))
            if angle == "native":
                for i in range(2):
                    line = ref[ref.index(kind.upper()) + 5 + i]
                    actual = [f"{x:+.1f}" for x in [point[i], *band[:, i]]]
                    assert actual == re.findall(r"[+-]\d+\.\d+", line), (actual, line)
                    assert f'{len(te["y"])} forecasts, {len(days)} days' in line
            if angle.startswith("C"):
                np.testing.assert_array_equal(vals, results["C"][1])
        days, a, b = aligned(results["native"], results["C"])
        print("site-day native then circular denominator partnerError ownError combinedError")
        for day, x, y in zip(days, a, b):
            print(day, fmt(x), fmt(y))
        perturbed = estimates(b.sum(0)) - estimates(a.sum(0))
        loo = estimates(b.sum(0)-b) - estimates(a.sum(0)-a)
        print(kind, "delta", fmt(perturbed), "paired 95", fmt(interval(draws(b)-draws(a)).T))
        print("date deletion range", fmt(loo.min(0)), fmt(loo.max(0)))
        sign = lambda x: np.sign(interval(draws(x))).sum(0)
        print("flagged", *((abs(perturbed) >= 1) | (sign(a) != sign(b))))


if __name__ == "__main__" and sys.argv[1] == "linear":
    linear()


def trace(name, use_circle):
    # Recover nearest track identifiers from the strict lottery, in row order.
    v, b, _, rec, site = F.table("depth", name)
    hour = F.stamp(rec)
    z = v - S.usual(v, hour, rec, site)[:, None]
    past = F.window(z, -2, -1)
    past[~(F.window(S.ranges(name, z.shape), -2, -1) <= S.FAR)] = np.nan
    target = F.window(z, 1, 2)
    bp = bearing(b)/200 if use_circle else F.window(b, -2, -1)
    if use_circle:
        # Independent vector sum of the two past bearings, resolving only nonzero vectors.
        u = np.exp(1j * np.deg2rad(b))
        u[~np.isfinite(b)] = 0
        buf = np.pad(u, ((0, 0), (2, 0)))
        vec = buf[:, :-2] + buf[:, 1:-1]
        q = np.where(abs(vec) > 1e-9, np.degrees(np.angle(vec)), np.nan)
        assert np.array_equal(np.isnan(q), np.isnan(bp))
        assert np.nanmax(abs(F.turn(q - bp))) < 1e-8
    rng = np.random.default_rng(2)
    for s in np.unique(site):
        pool = np.flatnonzero(site == s)
        for i in pool:
            local = pool[(rec[pool] == rec[i]) & (pool != i)]
            other = np.unique(rec[pool[np.abs(hour[pool] - hour[i]) >= 72]])
            if not len(local) or not len(other):
                continue
            donor = pool[rec[pool] == rng.choice(other)]
            for m in range(1, 28):
                if not (np.isfinite(past[i, m]) and np.isfinite(target[i, m])):
                    continue
                if not np.isfinite(past[donor, m]).any():
                    continue
                q = abs(F.turn(bp[local, m] - bp[i, m]))
                k = np.isfinite(past[local, m]) & (q >= 15)
                if k.any():
                    j = local[k][q[k].argmin()]
                    yield (name, rec[i], i, m), j, target[i, m], past[i, m], z[j, m-1], q[k].min()


def learner_table(use_circle):
    from unittest.mock import patch
    import learn as L
    original_window, original_table = F.window, F.table
    holder = {}
    data = {}

    def table(kind, name):
        tab = original_table(kind, name)
        if kind == "depth":
            holder["b"] = tab[1]
        return tab

    def window(v, a, b):
        if use_circle and v is holder["b"]:
            assert (a, b) == (-2, -1)
            return bearing(v)/200
        return original_window(v, a, b)

    class Done(Exception):
        pass

    def capture(c, test):
        assert tuple(test) == tuple(TEST)
        data.update(c)
        raise Done

    with patch.object(F, "window", window), patch.object(F, "table", table), \
            patch.object(F, "usual", F.usual), patch.object(L, "LEARNERS", L.LEARNERS), \
            patch.object(L, "seasons", capture):
        try:
            S.learner()
        except Done:
            pass
    rows = [x for n in (DEV, *TEST) for x in trace(n, use_circle)]
    ids = {r[0]: i for i, r in enumerate(rows)}
    assert len(rows) == len(ids) == len(data["y"])
    assert [(key[0], key[1], key[3]) for key in ids] == list(
        zip(data["name"], data["rec"], data["own"][:, -1]))
    np.testing.assert_allclose(np.array([x[2:] for x in rows]),
                               np.column_stack([data["y"], data["last"],
                                                data["true"][:, 0], data["true"][:, -2]]),
                               rtol=0, atol=1e-9)
    return data, ids, [x[1] for x in rows]


def learner():
    from unittest.mock import patch
    import learn as L

    a, left, old = learner_table(False)
    b, right, new = learner_table(True)
    print("season original corrected lost added nearestChanged companionFeatures strangerFeatures")
    for n in [DEV, *TEST]:
        x = {k for k in left if k[0] == n}
        y = {k for k in right if k[0] == n}
        both = sorted(x & y)
        i, j = [left[k] for k in both], [right[k] for k in both]
        np.testing.assert_array_equal(a["own"][i], b["own"][j])
        np.testing.assert_array_equal(a["y"][i], b["y"][j])
        switches = sum(old[t] != new[u] for t, u in zip(i, j))
        def changed(key):
            return (~np.isclose(a[key][i], b[key][j], rtol=0, atol=1e-9, equal_nan=True).all(1)).sum()
        print(n, len(x), len(y), len(x-y), len(y-x), switches, changed("true"), changed("strange"))
    if set(left) == set(right) and all(np.allclose(
            a[t], b[t], rtol=0, atol=1e-9, equal_nan=True) for t in ("true", "strange")):
        print("no substantive change in input, no refit")
        return
    for label, c in [("native", a), ("circular", b)]:
        with patch.object(L, "LEARNERS", ("true", "strange")):
            pred = L.seasons(c, TEST)
        k = np.isin(c["name"], TEST)
        held = {key: col[k] for key, col in c.items()}
        t, s = pred["true"][k], pred["strange"][k]
        print(label, L.more(held, t, s))
        w, y = F.weights(held), held["y"]
        score = 100 * np.sum(w * ((s-y)**2 - (t-y)**2)) / np.sum(w*y*y)
        print("points", f"{score:+.6f}")
        if label == "native":
            assert abs(score - .128533) < 1e-6


if __name__ == "__main__" and sys.argv[1] == "learner":
    learner()
