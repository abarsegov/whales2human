"""OOR-01. Freeze issues before looking at the future cycle."""
import csv
import hashlib
import json
import math
import os
import sys
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
from typing import NamedTuple

os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np
from scipy.io import loadmat

import oor_prefix

END = {"106a": 30625, "114b": 23360, "119a": 33440, "061b": 26800, "078a": 35570,
       "085a": 34230, "090a": 36851, "091a": 31520, "097a": 23060, "100b": 33920,
       "103a": 22118, "115b": 3220, "133a": 22280, "134a": 13510}
LINKS = ((61,), (78, 85, 90), (91, 97, 119), (100, 114, 133, 134), (103,), (106,))
GROUP = {v: g[0] for g in LINKS for v in g}


class Row(NamedTuple):
    day: int
    group: int
    tick: int
    x: np.ndarray
    y: np.ndarray


def check(path, digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, path.name
    return path


def sources(root, folder):
    root, folder = Path(root), Path(folder)
    manifest = check(root/"experiments/coda-in-progress/inputs.tsv",
                     "c559d4ed351e44113eeec224151ce094d343eeed1f76212f44299ddd1042bce0")
    attachment = check(root/"experiments/behaviour-labels/deployments.csv",
                       "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    with attachment.open() as f:
        bounds = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"])) for r in csv.DictReader(f)}
    cache = json.loads(folder.read_text()) if folder.is_file() else None
    files, inputs = {}, []
    with manifest.open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            s = row["path"]
            if not s.startswith(("S19A/", "S06/")):
                continue
            k = "s.csv" if s.startswith("S19A/") else "S06/"+Path(s).name
            p = Path(cache[k]) if cache else folder/k
            check(p, row["sha256"])
            if k == "s.csv":
                inputs.append(p)
            else:
                files[Path(s).name[:9]] = p
    assert len(inputs) == 1 and len(files) == 14 and {k[5:] for k in files} == set(END)
    onsets = defaultdict(list)
    with inputs[0].open() as f:
        for i, r in enumerate(csv.DictReader(f), 1):
            if r["Focal"] == "0.0":
                onsets[r["Tag"][2:]].append(r["TsTo"])
    assert i == 3933
    return files, bounds, onsets, inputs[0]


def offsets(rate, start):
    return np.arange(math.ceil(rate*start), math.ceil(rate*(start+5)))


def templates(q):
    a, b, c, d = q
    return np.array([a, d, b, c, a+d-c, a+d-b])


def schedule(stamps, rate, left, right, valid):
    times = sorted({math.floor(F(s)*F(rate)) for s in stamps})
    seq = [t for t in times if left <= t < right]
    last = -math.inf
    front = offsets(rate, .5)
    past = np.concatenate([offsets(rate, x) for x in (-15.5, -10.5, -5.5)])
    issued = []
    for t in seq:
        if t-last < 6*rate:
            continue
        cut = bisect_right(seq, t-6*rate)
        if cut < 4:
            continue
        q = tuple(seq[cut-4:cut])
        if (t-q[0] > 60*rate or q[-1]-q[0] < 5*rate
                or max(np.diff(q+(t,))) > 15*rate):
            continue
        index = np.r_[past+t, (templates(q)[:, None]+front).ravel()]
        assert index.max() < t
        if index.min() < left or not valid[index].all():
            continue
        issued.append((t, q))
        last = t
    assert issued == oor_prefix.schedule(stamps, rate, left, right, valid)
    return issued


def harmonic(values, k, rate, verify):
    u = k/rate
    angle = 2*np.pi*u/5
    x = np.column_stack([np.ones(len(k)), u-u.mean(), np.cos(angle), np.sin(angle)])
    beta, _, rank, _ = np.linalg.lstsq(x, values, rcond=None)
    assert rank == 4
    z = (beta[2]-1j*beta[3]).reshape(2, 3)
    if verify:
        independent = np.linalg.solve(x.T@x, x.T@values)
        assert np.max(abs(independent-beta)) < 1e-8
    scale = np.linalg.norm(z, axis=1, keepdims=True)
    return np.divide(z, scale, out=np.zeros_like(z), where=scale >= 1e-12)


def predictors(data, t, q, rate, verify=False, bad=None):
    def fit(anchor, k, mask):
        good = k if mask is None else k[~mask]
        if len(good)*2 < len(k):
            return None
        assert (anchor+good).max() < t
        return harmonic(data[anchor+good], good, rate, verify)

    history = []
    for lo in (-5.5, -10.5, -15.5):
        k = offsets(rate, lo)
        history.append(fit(t, k, None if bad is None else bad[t+k]))
    earlier = templates(q)
    k = offsets(rate, .5)
    joint = None if bad is None else bad[earlier[:, None]+k].any(axis=0)
    a = [fit(s, k, joint) for s in earlier]
    if any(x is None for x in history+a):
        return None
    return np.stack(history+a[:2]+[(a[2]+a[3])/2, (a[4]+a[5])/2], axis=1)


def load(root, folder, verbose=False, masker=None):
    files, bounds, onsets, source = sources(root, folder)
    rows = []
    if verbose:
        print("day group marks issues missing eligible")
    for tag, path in sorted(files.items()):
        key = tag[5:]
        if key == "115b":
            continue
        day = int(tag[2:4])*1000+int(key[:3])
        group = GROUP[day % 1000]
        mat = loadmat(path, variable_names=["A", "M", "fs"], squeeze_me=True)
        rate = float(mat["fs"])
        assert rate == (12.5 if key == "134a" else 10.)
        data = np.column_stack([mat["A"], mat["M"]])
        finite = np.isfinite(data).all(axis=1)
        start, end = bounds[tag]
        limits = [math.ceil(start*rate), min(len(data), math.ceil(min(end, END[key])*rate))]
        if key == "091a":
            limits.insert(1, int(6432*rate))
        bad = masker(source, key, rate, len(data)) if masker else None
        issued = missed = 0
        for left, right in zip(limits, limits[1:]):
            for t, q in schedule(onsets[key], rate, left, right, finite):
                issued += 1
                x = predictors(data[:t], t, q, rate, verbose, bad)
                if verbose and bad is None:
                    assert np.array_equal(x, predictors(data, t, q, rate))
                k = offsets(rate, .5)
                assert min(k) > 0
                if t+max(k) >= right or x is None or not finite[t+k].all():
                    missed += 1
                    continue
                kept = k if bad is None else k[~bad[t+k]]
                if 2*len(kept) < len(k):
                    missed += 1
                    continue
                y = harmonic(data[t+kept], kept, rate, verbose)
                rows.append(Row(day, group, t, x, y))
        if verbose:
            print(day, group, len(onsets[key]), issued, missed, issued-missed)
    return rows


def folds(rows):
    for day in sorted({r.day for r in rows}):
        group = GROUP[day % 1000]
        train = [r for r in rows if r.day < day and r.group != group]
        if (len(train) >= 20 and len({r.day for r in train}) >= 2
                and len({r.group for r in train}) >= 2):
            yield day


def report(rows):
    eligible = set(folds(rows))
    held = [r for r in rows if r.day in eligible]
    n = len(held), len(eligible), len({r.group for r in held})
    print("training only", len(rows)-len(held), "held dates", *sorted(eligible))
    print("held n dates groups", *n, "adequate", all(x >= y for x, y in zip(n, (80, 5, 3))))
    print("PASS 15 inputs, attachment limits, direct prefixes, clipped history, two harmonic fits")


if __name__ == "__main__":
    assert __debug__
    report(load(*sys.argv[1:], verbose=True))
