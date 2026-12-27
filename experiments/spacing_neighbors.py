"""R66. Recount the spacing mixture and test within-block order."""
from bisect import bisect_left
from collections import defaultdict
import csv
import gzip
import hashlib
from itertools import combinations, groupby
import math
from pathlib import Path
import runpy
import sys
from typing import NamedTuple

import numpy as np

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "deep-gulf"
SITES = {f"dep0{k}_s{s}" for k in (2, 3, 4) for s in (1, 3, 6, 7, 9)
         if (k, s) not in ((2, 9), (4, 1))} | {"dep02_s9_2"}
CUTS = np.array([40, 80, 150, 300, 600, 1000, 2000])
HASHES = {
    "trains.csv.gz": "e07eb0620f5c504093c70dda39ebdbf066cedd7f76078bb0c5c232b2c4f11e5b",
    "known-days.csv": "51338ea9ae5dcf14d18c22755bdfece45bd768334f076539e9663e667648636c",
}


class Row(NamedTuple):
    deployment: str
    hour: float
    file: str
    start: float
    end: float
    space: float
    clear: bool


def read():
    for name, sha in HASHES.items():
        assert hashlib.sha256((SOURCE/name).read_bytes()).hexdigest() == sha
    with (SOURCE/"known-days.csv").open(newline="") as f:
        skip = {(p["place"], int(p["day"])) for p in csv.DictReader(f)}
    held = []
    with gzip.open(SOURCE/"trains.csv.gz", "rt", newline="") as f:
        for p in csv.DictReader(f):
            d, h, key = p["recorder"], float(p["hour"]), p["file"]
            if d not in SITES or (d.split("_")[1], int(h//24)) in skip:
                continue
            if d == "dep04_s9" and key >= "20200402":
                continue
            q, b, a = (float(p[t]) for t in ("spacing", "peak", "second"))
            if (int(p["clicks"]) >= 25 and float(p["pace"]) < 1.2
                    and float(p["jitter"]) < .045 and 2.2 < q < 7
                    and b > max(5, 1.3*a)):
                held.append(Row(d, h, key, float(p["start"]), float(p["end"]),
                                q, b >= 8 and b >= 2*a))
    return sorted(held)


def paired(rows, lo, hi):
    # Sorted within deployment. Search hours rounded by the source table.
    for _, part in groupby(range(len(rows)), lambda i: rows[i].deployment):
        ids = list(part)
        h = [rows[i].hour for i in ids]
        for t, i in zip(h, ids):
            for j in ids[bisect_left(h, t+lo):bisect_left(h, t+hi)]:
                yield i, j


def within(rows):
    def key(i):
        return rows[i].deployment, rows[i].file
    for _, part in groupby(range(len(rows)), key):
        for i, j in combinations(part, 2):
            x, y = rows[i], rows[j]
            gap = min(x.end, y.end) - max(x.start, y.start)
            if gap <= 0:
                yield i, j, "disjoint"
            elif gap >= 10 and gap >= .75 * min(x.end-x.start, y.end-y.start):
                yield i, j, "overlap"
            else:
                yield i, j, "partial"


def hist(rows, pairs, balanced=True):
    ii, jj = np.asarray(list(pairs), dtype=np.int64).reshape(-1, 2).T
    deg = np.bincount(np.r_[ii, jj], minlength=len(rows))
    wt = 1 / np.sqrt(deg[ii]*deg[jj]) if balanced else np.ones(len(ii))
    # Resample by week of first endpoint, with degrees kept fixed.
    keys = sorted({(r.deployment, int(r.hour//168)) for r in rows})
    code = {k: i for i, k in enumerate(keys)}
    wk = np.array([code[(r.deployment, int(r.hour//168))] for r in rows])
    fp = np.array([r.space for r in rows])
    micro = np.rint(fp*1000).astype(int)
    assert np.max(abs(fp*1000-micro)) < 1e-7
    gap = abs(fp[ii]-fp[jj])
    exact = abs(micro[ii]-micro[jj])
    bins = [np.searchsorted(CUTS/1000, gap, side="right"),
            np.searchsorted(CUTS, exact, side="right")]
    mats = []
    for which in bins:
        flat = np.bincount(8*wk[ii]+which, weights=wt, minlength=8*len(keys))
        mats.append(flat.reshape(-1, 8))
    diagnostics = [int((exact == k).sum()) for k in [40, 150]]
    diagnostics += [int((bins[0] != bins[1]).sum())]
    return len(ii), np.array(mats), diagnostics


def tables(rows, show=False, balanced=True):
    out = []
    for name, pairs in [("near", paired(rows, .5, 3.1)),
                        ("days", paired(rows, 120, 720)),
                        ("one", ((i, j) for i, j, k in within(rows)
                                 if k == "disjoint"))]:
        n, a, diag = hist(rows, pairs, balanced)
        if show:
            print(name, n, "ties40 ties150 changed", *diag)
        out.append(a)
    return np.stack(out, axis=1)


def rates(counts):
    return counts/counts.sum(-1, keepdims=True)


def estimate(prob, k):
    near, days, one = prob
    total = ((near[..., :k]-days[..., :k]).sum(-1) /
             (one[..., :k]-days[..., :k]).sum(-1))
    kept = total*one[..., 3:].sum(-1)/near[..., 3:].sum(-1)
    return total, kept


def replicate(rows, balanced=True):
    print("eligible trains", len(rows), "deployments", len({r.deployment for r in rows}))
    mats = tables(rows, show=True, balanced=balanced)
    for tag, a in zip(("float", "decimal"), mats):
        p = rates(a.sum(1))
        print(tag, "gap bins in %")
        for name, row in zip(("near", "days", "one"), p):
            print("%5s" % name, " ".join(f"{100*x:5.1f}" for x in row))
        for k in (3, 1):
            print("at", CUTS[k-1], "all / selected %", "%.4f %.4f" %
                  tuple(100*v for v in estimate(p, k)))


# The original correction counts pairs equally for the mixture.


def limits(p):
    near, _, one = p
    pos = one > 0
    cap = min(1., (near[pos]/one[pos]).min())
    # N = r*S + (1-r)*U. The residual histogram must be nonnegative.
    residual = near-cap*one
    assert residual.min() >= -1e-12
    assert abs(residual.sum()-(1-cap)) < 1e-12
    return cap, cap*one[3:].sum()/near[3:].sum()


def planted():
    d = np.array([.15, .20, .1, .15, .1, .1, .1, .1])
    s = np.array([.3, .2, .2, .1, .08, .04, .04, .04])
    for r in (0., .25, .75, 1.):
        p = np.array([r*s+(1-r)*d, d, s])
        for k in (3, 1):
            a, b = estimate(p, k)
            assert abs(a-r) < 1e-10 and abs(b-r*.3/p[0, 3:].sum()) < 1e-10
            assert limits(p)[0] >= r-1e-12
    p[0] = np.array([0., 0., .2, .3, .2, .2, 0., .1])
    assert limits(p) == (0., 0.)
    print("planted mixture and feasible-set tests passed")


def calibration(rows, balanced):
    h = tables(rows, balanced=balanced)
    use = h[0].sum(axis=(0, 2)) > 0
    n = int(use.sum())
    print("degree-balanced" if balanced else "equal-pair", "weeks", n)
    draw = np.random.default_rng(2666).multinomial(n, np.full(n, 1/n), 4000)
    for method, a in zip(("float", "decimal"), h):
        a = a[:, use, :]
        p = rates(a.sum(axis=1))
        near, days, one = p
        r, kept = estimate(p, 3)
        pred = (1-r)*days+r*one
        resid = (near-pred).cumsum()[:-1]
        small, _ = estimate(p, 1)
        with np.errstate(divide="ignore", invalid="ignore"):
            z = rates(draw @ a)
            v = estimate(z, 3)[0]
            error = z[0, :, 0] - (z[1, :, 0] + v*(z[2, :, 0]-z[1, :, 0]))
        good = np.isfinite(error)
        ci = np.percentile(100*error[good], [2.5, 97.5])
        print(method, "r150 %.4f selected %.4f r40 %.4f" % (r, kept, small))
        print("40us observed %.4f predicted %.4f residual %.4f pp [%.4f,%.4f]" %
              (near[0], pred[0], 100*resid[0], *ci), "undefined", int((~good).sum()))
        print("cumulative residual pp", " ".join(f"{100*x:+.3f}" for x in resid))
        print("free other histogram, intervals from zero up to %.4f / %.4f" %
              limits(p))


def local_order(rows, width=12, offset=0, simulate=False):
    verifier = runpy.run_path(str(ROOT/"rm_verify.py"))
    verifier["_self_test"]()
    by_block = defaultdict(list)
    total_pairs = 0
    for dep, part in groupby(rows, lambda r: r.deployment):
        times = []
        for _, chunk in groupby(part, lambda r: r.file):
            file = list(chunk)
            t = round(file[0].hour*10000)
            assert all(round(r.hour*10000) == t for r in file)
            times.append(t)
            marks = tuple(round(r.space*1000) for r in file)
            b = (t-offset*10000)//(width*10000)
            by_block[dep, b].append((t, marks))
        assert times == sorted(set(times))
        total_pairs += sum(bisect_left(times, t+31000) -
                           bisect_left(times, t+5000) for t in times)
    rng = np.random.default_rng(2667)
    null = np.zeros(1999)
    by_dep = defaultdict(lambda: np.zeros(3))
    blocks = 0
    varying = 0
    for (dep, b), files in sorted(by_block.items()):
        n = len(files)
        if n < 3:
            continue
        times, marks = map(list, zip(*files))
        i, j = np.triu_indices(n, 1)
        gap = np.asarray(times)[j] - np.asarray(times)[i]
        keep = (gap >= 5000) & (gap < 31000)
        if keep.all() or not keep.any():
            continue
        i0, j0 = i[keep], j[keep]
        blocks += 1
        s = np.zeros((n, n))
        for x, y in zip(i, j):
            diff = np.subtract.outer(marks[x], marks[y])
            s[x, y] = s[y, x] = np.mean(abs(diff) < 40)
        varying += int(np.ptp(s[i, j]) > 0)
        summary = np.array([len(i0), s[i0, j0].sum(), s[i, j].mean()*len(i0)])
        check = verifier["audit"](times, marks)
        assert np.allclose(summary, np.array(check, float), rtol=0, atol=1e-9)
        by_dep[dep] += summary
        if simulate:
            # Each row is an independent random order of whole files.
            p = rng.permuted(np.tile(np.arange(n), (len(null), 1)), axis=1)
            null += s[p[:, i0], p[:, j0]].sum(axis=1)
    print(f"{width} h offset {offset} h, blocks {blocks} varying {varying}, "
          f"deployments {len(by_dep)}")
    if not blocks:
        print("insufficient support")
        return
    den, obs, exp = np.sum(list(by_dep.values()), axis=0)
    print(f"near file pairs {int(den)}/{total_pairs} ({den/total_pairs:.4%})")
    delta = (obs-exp)/den
    print(f"observed {obs/den:.5%} expected {exp/den:.5%} excess {delta:.5%}")
    if simulate:
        lo, hi = np.percentile(null/den, [2.5, 97.5])
        # Include numerical ties in the upper tail.
        frac = (1 + np.count_nonzero(null >= obs-1e-9))/(len(null)+1)
        print(f"null range {lo:.5%} to {hi:.5%} upper tail {frac:.5f}")
        drops = []
        for d, (ns, os, es) in sorted(by_dep.items()):
            if den > ns:
                drops.append((obs-exp-os+es)/(den-ns))
                print("omit", d, "excess %.5f pp" % (100*drops[-1]))
        if blocks < 30 or len(by_dep) < 4:
            print("insufficient support")
        else:
            print("order prediction passed", bool(delta >= .02 and
                                                 frac <= .05 and min(drops) > 0))


def simultaneous(rows):
    edges = list(within(rows))
    for category in ("overlap", "disjoint", "partial"):
        pairs = [(i, j) for i, j, k in edges if k == category]
        n = len({(rows[i].deployment, rows[i].file) for i, j in pairs})
        print(category, n, "files", len(pairs), "pairs")
        if not pairs:
            continue
        for balanced in (True, False):
            _, a, _ = hist(rows, pairs, balanced)
            print("degree" if balanced else "equal", "exact <40us %.5f%%" %
                  (100*rates(a[1].sum(axis=0))[0]))
        if category == "overlap":
            print("overlap file floor", n >= 50)


if __name__ == "__main__":
    mode = sys.argv[-1]
    full = read()
    clear = [r for r in full if r.clear]
    if mode == "recount":
        for sample in (full, clear):
            replicate(sample)
    elif mode == "original":
        for sample in (full, clear):
            replicate(sample, balanced=False)
    elif mode == "calibration":
        planted()
        for sample in (full, clear):
            print("all" if sample is full else "clear")
            for balanced in (True, False):
                calibration(sample, balanced)
    elif mode == "order":
        local_order(full, simulate=True)
    elif mode == "stress":
        print("all")
        for w, off in ((6, 0), (24, 0), (12, 6)):
            local_order(full, w, off)
        simultaneous(full)
        print("clear")
        local_order(clear)
        simultaneous(clear)
    else:
        raise ValueError("unknown check")
