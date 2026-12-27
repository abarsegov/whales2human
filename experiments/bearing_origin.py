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
