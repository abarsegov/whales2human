"""8c310af6. python -I opening_reference.py partner-loss.py S01.csv [--procs 2]"""
import argparse
from collections import defaultdict
import csv
from hashlib import sha256
from multiprocessing import get_context
from pathlib import Path
import runpy

import numpy as np

PIN = "288a7e05a8265d5aa82c73d07612e20e51cfa01f81f0ba6b7066d87695d30d91"
SEED, N = 1215, 999


def scorer(path):
    assert sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == PIN
    return runpy.run_path(str(path), run_name="reference_model")


def direct(rows, path):
    raw = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for v in csv.DictReader(f):
            t = float(v["TsTo"])
            raw[v["REC"]].append((t, int(v["Whale"]), float(v["ICI1"]), t+float(v["Duration"])))
    a, b = [], []
    for row in rows:
        rec, role = row["group"]
        t = row["call"]["t"]
        A = max((z for z in raw[rec] if z[1] == 3-role and z[3] <= t), key=lambda z: z[0])
        B = max((z for z in raw[rec] if z[1] == role and z[0] < t), key=lambda z: z[0])
        assert B[0] < A[0] and A[3] <= t
        a.append(A[2])
        b.append(B[2])
    return np.array(a), np.array(b)


def prepare(source, csv_file):
    lib = scorer(source)
    rows, _ = lib["build"](lib["load"](csv_file))
    kept, twins = lib["second_views"](rows)
    assert (len(rows), len(kept), len(twins)) == (663, 631, 32)
    assert (lib["SEED"], lib["SHIFTS"]) == (SEED, N)
    y = np.array([v["y"] for v in kept])
    day = np.array([v["date"] for v in kept])
    days = sorted(set(day.tolist()))
    assert len(days) == 13
    own = np.array([v["own"] for v in kept])
    partner = np.array([v["partner"]+[v["match"]] for v in kept])
    groups = defaultdict(list)
    for i, v in enumerate(kept):
        groups[v["group"]].append(i)
    a, b = direct(kept, csv_file)
    np.testing.assert_allclose(np.log(b), own[:, 0], atol=1e-12, rtol=0)
    np.testing.assert_allclose(np.log(a/b), partner[:, 2], atol=1e-12, rtol=0)
    score = lib["score"]
    base = score(own, y, day, days, True)
    actual = score(np.column_stack((own, partner)), y, day, days, True)
    copy = np.array([np.abs(y[day == d]).mean() for d in days])
    gain = base-actual
    assert round(float(gain.mean()), 5) == .00109 and sum(gain > 0) == 8
    print("targets dates groups singleton-groups", len(kept), len(days), len(groups),
          sum(len(ix) == 1 for ix in groups.values()))
    print("history wider copy gain wins min-omission", *np.round([base.mean(), actual.mean(), copy.mean(),
          gain.mean(), sum(gain > 0), min((gain.sum()-gain)/(len(days)-1))], 8), flush=True)
    rng = np.random.default_rng(SEED)
    perms = np.tile(np.arange(len(kept)), (N, 1))
    for perm in perms:
        for ix in groups.values():
            if len(ix) > 1:
                perm[ix] = np.roll(ix, rng.integers(1, len(ix)))
    # Compare reconstruction via stored columns to direct ratios from the source intervals.
    delta = own[perms, 0]-own[None, :, 0]
    adjusted = partner[perms, 2]+delta
    np.testing.assert_allclose(adjusted, np.log(a[perms]/b[None, :]), atol=1e-12, rtol=0)
    equal = b[perms] == b[None, :]
    np.testing.assert_array_equal(adjusted[equal], partner[perms, 2][equal])
    changed = (~equal).sum(1)
    print("changed denominator min/mean/max", changed.min(), round(changed.mean(), 5), changed.max())
    print("absolute log difference for changes median/mean/max",
          *np.round([np.median(abs(delta[~equal])), np.mean(abs(delta[~equal])), np.max(abs(delta))], 7))
    return (source, own, partner, y, day, days, base), perms, gain


def init(source, own, partner, y, day, days, base):
    global inputs
    inputs = scorer(source)["score"], own, partner, y, day, days, base


def paired(perm):
    score, own, partner, y, day, days, base = inputs
    x = np.column_stack((own, partner[perm]))
    published = base-score(x, y, day, days, True)
    x[:, -1] += own[perm, 0]-own[:, 0]
    fixed = base-score(x, y, day, days, True)
    assert np.isfinite(published).all() and np.isfinite(fixed).all()
    return np.column_stack((published, fixed))


def report(null, gain, days):
    averaged = null.mean(1)
    above = averaged >= gain.mean()
    tails = (1+above.sum(0))/(N+1)
    for j, label in enumerate(("feature-block", "partner-only")):
        print(label, "mean 95th count upper", round(averaged[:, j].mean(), 8),
              round(np.quantile(averaged[:, j], .95), 8), above[:, j].sum(), tails[j])
    paired_diff = averaged[:, 1]-averaged[:, 0]
    print("partner-only minus feature-block: mean 2.5% median 97.5% positive",
          round(paired_diff.mean(), 8), *np.round(np.quantile(paired_diff, [.025, .5, .975]), 8),
          np.sum(paired_diff > 0))
    print("exceedances feature-block only / partner-only only / both",
          np.sum(above[:, 0] & ~above[:, 1]), np.sum(above[:, 1] & ~above[:, 0]), np.sum(above.all(1)))
    print("date actual block partner-only difference")
    for day, val, (block, focal) in zip(days, gain, null.mean(0)):
        print(day, *np.round([val, block, focal, focal-block], 8))
    assert tails[0] == .003, "published tail differed"
    print("harder and exceeds .05", bool(paired_diff.mean() > 0 and tails[1] > .05))


def run(source, csv_file, procs):
    args, perms, gain = prepare(source, csv_file)
    init(*args)
    ident = paired(np.arange(len(perms[0])))
    np.testing.assert_array_equal(ident[:, 0], gain)
    np.testing.assert_array_equal(ident[:, 1], gain)
    print("identity, unchanged denominator and source-ratio checks passed", flush=True)
    out = []
    with get_context("spawn").Pool(procs, initializer=init, initargs=args) as pool:
        for j, val in enumerate(pool.imap(paired, perms, chunksize=3), 1):
            out.append(val)
            if j in (1, 100, 250, 500, 750, N):
                print("completed pairs", j, flush=True)
    report(np.stack(out), gain, args[-2])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--procs", type=int, default=1)
    arg = parser.parse_args()
    run(arg.source, arg.csv_file, arg.procs)
