"""PBR-02 and PBR-03. Fixed decisions, two outcome measurements."""
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
from statistics import median
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from pbr_links import read_seal, dwi, pinned
from bpf_score import blocks, columns, mean, nums, EXPECTED
from bpf_verify import date_means
from dwi_verify import verify_gain
import bpf_outcome as reference

LOCK = "f4307b20b0ed0796fa13161990c6ae79b132879ed5e75b3882d06c6f27c4272c"


def read_links(path, cases):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == LOCK
    seen, links, both = set(), defaultdict(dict), set()
    for geom, shift, key, state, j, peer in json.loads(raw):
        q = tuple(key)
        item = geom, shift, q
        assert item not in seen and q in cases
        seen.add(item)
        assert (state == "unique") == (j is not None)
        if j is not None:
            links[geom, shift][q] = j
        if peer is not None and geom == "base" and not shift:
            assert cases[q]["single"] and j is not None and j != peer
            both.add(q)
    assert seen == {(g, a, q) for g in dwi.GEOS for a in dwi.TURNS for q in cases}
    return links, both


def measure(geom, assignments):
    path = dwi.windows(geom)
    pinned(ROOT/path, dwi.PINS[path])
    depth = {}
    for r in dwi.records(path):
        if not isfinite(float(r["depth"] or "nan")):
            continue
        key = dwi.name(r["recording"]), int(r["whale"]), int(r["window"])
        assert key not in depth
        depth[key] = Q(r["depth"])
    y = {}
    for q, j in assignments.items():
        f, _, t = q
        a, b = (depth.get((f, j, t//30+i)) for i in (1, 3))
        if a is not None and b is not None:
            y[q] = (b-a)/60
    check = dwi.alternate(assignments, dwi.depths(geom))
    assert check.keys() == y.keys() and all(abs(check[q]-float(v)) < 1e-10 for q, v in y.items())
    return y


def stats(name, pred, y, pooled=False):
    if not y:
        print(name, "no outcomes")
        return {}, None
    rows = [(dwi.day(q), y[q], *pred[q]) for q in sorted(y)]
    daily = date_means(rows)
    per_date = columns(daily.values())
    for i in (1, 2, 3):
        gain, _ = verify_gain([(d, v, z[i], z[0]) for d, v, *z in rows])
        assert gain == per_date[i]-per_date[0]
    codes, groups = blocks(), defaultdict(list)
    for d in sorted(daily):
        groups[codes[d]].append(daily[d])
    f, p, h, m = columns([columns(g) for g in groups.values()]) if pooled else per_date
    pct = f"{float(100*(p-f)/p):.6f}" if p else "undefined"
    print(name, len(rows), len({q[0] for q in y}), len(daily), len(groups),
          nums([f, p, p-f]), pct, nums([h-f, m-f]))
    return daily, p-f


def primary(pred, y, n_links):
    print("Base unique, missing either depth, complete", n_links, n_links-len(y), len(y))
    daily, _ = stats("primary", pred, y)
    if len(daily) <= 1:
        return
    data = np.array([daily[k] for k in sorted(daily)], float)
    print("Date P-F")
    for d in sorted(daily):
        f, p = daily[d][:2]
        print(d, nums([p-f]))
    print("Dates favouring fresh", int(np.sum(data[:, 1] > data[:, 0])))
    leave = data.sum(axis=0)-data
    ix = np.random.default_rng(178967).integers(len(data), size=(20000, len(data)))
    boot = data[ix].mean(axis=1)
    assert np.all(boot[:, 1] > 0) and np.all(leave[:, 1] > 0)
    pct = 100*(1-leave[:, 0]/leave[:, 1])
    print("Date deletion percent range", nums([pct.min(), pct.max()]))
    print("Date bootstrap percent 95 interval",
          nums(np.percentile(100*(1-boot[:, 0]/boot[:, 1]), [2.5, 97.5])))


def bpf(cases, prefix, labels, calibration, cache, gate):
    raw = labels.read_bytes()
    assert sha256(raw).hexdigest() == EXPECTED
    lookup = {tuple(x["key"]): x for x in json.loads(raw)}
    assert len(lookup) == 232
    files, _ = reference.full_tracks(cache, reference.settings(calibration), gate)
    mapping = reference.align(prefix, files)
    matched, original = set(), {}
    for q, r in cases.items():
        f, _, t = q
        state, j, strong = mapping[q]
        if state != "linked":
            continue
        key = f, j, t
        target, usual = reference.measure(files[f][j], t, r["range_m"])
        if target is None:
            assert key not in lookup
            continue
        row = lookup[key]
        assert row["predicted"] == r["predictions"] and row["single"] == r["single"]
        assert row["strong"] == strong and (row["y"], row["conventional"]) == (target, usual)
        assert key not in matched
        matched.add(key)
        original[q] = Q(target)
    assert matched == lookup.keys()
    return original


def compare(name, y, original):
    keys = sorted(y.keys() & original.keys())
    if not keys:
        print(name, len(y), "no common outcomes")
        return
    nonzero = [q for q in keys if y[q] and original[q]]
    mad = median(abs(y[q]-original[q]) for q in keys)
    print(name, len(y), len(keys), nums([mad]),
          sum(original[q]*y[q] > 0 for q in nonzero), len(nonzero))


def restrict(y, keys):
    return {q: y[q] for q in keys if q in y}


def challenge(cases, pred, y, links, both, *args):
    original = bpf(cases, *args)
    print("Verified original outcomes", len(original))
    common = sorted(y.keys() & original.keys())
    _, old = stats("common-BPF", pred, restrict(original, common))
    _, new = stats("common-second", pred, restrict(y, common))
    if common:
        change = defaultdict(list)
        for q in common:
            f, p, _, _ = pred[q]
            change[dwi.day(q)].append(2*(f-p)*(y[q]-original[q]))
        assert new-old == mean(mean(z) for z in change.values())
        print("P-F change by outcome substitution", nums([new-old]))
    high = measure("h900", links["h900", 0])
    both_heights = y.keys() & high.keys()
    print("High complete, base only, high only", len(high), len(y)-len(both_heights), len(high)-len(both_heights))
    stats("height-base", pred, restrict(y, both_heights))
    stats("height-h900", pred, restrict(high, both_heights))
    stats("omit-May-03", pred, {q: v for q, v in y.items() if dwi.day(q) != "20200503"})
    stats("equal-blocks", pred, y, pooled=True)
    stats("both-current-single", pred, restrict(y, both))
    print("Geometry+rotation complete common median-absolute-difference same-sign nonzero")
    for geom in dwi.GEOS:
        for shift in dwi.TURNS:
            target = measure(geom, links[geom, shift])
            compare(geom+"+"+str(shift), target, original)


def main(mode, seal, path, *args):
    cases = read_seal(seal)
    links, both = read_links(path, cases)
    pred = {q: tuple(map(Q, r["predictions"])) for q, r in cases.items()}
    selected = links["base", 0]
    y = measure("base", selected)
    print("Assignment SHA256", LOCK)
    print("Group rows files dates blocks F P P-F percent H-F M-F")
    if mode == "primary":
        primary(pred, y, len(selected))
    elif mode == "challenge":
        challenge(cases, pred, y, links, both, *args)
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main(sys.argv[1], *(Path(p) for p in sys.argv[2:]))
