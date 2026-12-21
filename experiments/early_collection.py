"""Frozen pre-2013 count/age calibration. Only the calibration inventory changes collections."""
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from datetime import datetime
from fractions import Fraction
import hashlib
import math
from pathlib import Path
import runpy
import sys

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name("prefix_origin.py")))
Model = p["Model"]


def read(path, expected):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def inventory(s01, s19):
    exclude = {r["codaNUM2018"] for r in read(
        s19, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")}
    tally, final, wait = Counter(), Counter(), defaultdict(list)
    for r in read(s01, "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"):
        date = datetime.strptime(r["Date"].strip().replace("-", "/"), "%d/%m/%Y")
        if not 2005 <= date.year <= 2012:
            continue
        tally["candidate"] += 1
        if r["codaNUM2018"] in exclude:
            tally["ID also on tags"] += 1
            continue
        try:
            n = int(r["nClicks"])
            if not 1 <= n <= 10:
                tally["length"] += 1
                continue
            gaps = [Fraction(r[f"ICI{i}"]) for i in range(1, n)]
            if any(v <= 0 for v in gaps):
                raise ValueError("invalid gap")
        except (ValueError, ZeroDivisionError):
            tally["malformed"] += 1
            continue
        tally["kept"] += 1
        final[n] += 1
        for i, gap in enumerate(gaps, 1):
            wait[i].append(gap)
    assert tally["candidate"] == 4930 and tally["kept"]
    final[0] = sum(final.values())
    wait[0] = [v for seq in wait.values() for v in seq]
    for seq in wait.values():
        seq.sort()
    print("calibration", dict(tally), "lengths (0=all)", sorted(final.items()),
          "nonfinal", len(wait[0]))

    def estimate(k, age):
        seq = wait.get(k, ())
        count = len(seq) - bisect_left(seq, age)
        observed = final[k] + count
        if k >= 10 or observed == 0:
            return estimate(0, age)
        return (final[k] + 0.5)/(observed + 1)
    return estimate


def fit(inputs):
    x, at, _ = p["design"](p["origin"]["input465"](*inputs))
    all_rows = np.ones(len(at), bool)
    b = Model(x[:, [7, 1, 2, 3, 4]], at).fit(all_rows)
    n = Model(x[:, 1:5], at).fit(all_rows)
    assert abs(np.exp(b[0]) - 0.689859877) < 1e-6
    print("locked full, reduced", b, n)
    return b, n


def estimate_positions(data, x, at, estimate):
    api, iv, _, _ = data
    pred = np.zeros((len(x), 3))
    count = np.zeros(len(x), int)
    idx, ties = 0, 0
    for g, (i, risk, dt) in enumerate(api["risk_sets"](iv)):
        assert idx == at[g]
        for j in [i] + [v for v in risk if v != i]:
            v = iv[j]
            t = v["E"] + dt
            if x[idx, 0]:
                seen = [s[:bisect_left(s, t)] for s in api["series"][v["stem"]]
                        if v["E"] < s[0] < t]
                last = max(s[-1] for s in seen)
                candidates = [len(s) for s in seen if s[-1] == last]
                k = candidates[0] if len(candidates) == 1 else 0
                ties += int(k == 0)
                age = t - last
                assert 1 <= 4*age < 8
                pooled = estimate(0, age)
                pred[idx] = [estimate(k, age), pooled, int(k >= 3) if k else pooled]
                count[idx] = k
            idx += 1
    assert idx == len(x)
    print("Q positions, ties, fallback >=10", int(x[:, 0].sum()), ties, (count >= 10).sum())
    return pred, count


def audit(label, data, estimate, b, n):
    print(label)
    x, at, dates = p["design"](data)
    pred, click = estimate_positions(data, x, at, estimate)
    raw = x[:, 1:5]
    ref = Model(raw, at).logp(n)
    eta = (raw @ b[1:])[:, None] + np.log1p(pred * np.expm1(b[0]))
    den = np.add.reduceat(np.exp(eta), at, axis=0)
    gain = eta[at] - np.log(den) - ref[:, None]
    delim = np.r_[at, len(x)]
    for j, (lo, hi) in enumerate(zip(at, delim[1:])):
        # Direct check against uncompressed relative rates. No fitting to May.
        rr = raw[lo:hi]
        ref_mass = math.fsum(np.exp((rr - raw[lo]) @ n))
        for arm in range(3):
            zz = pred[lo:hi, arm]
            rate = np.exp(rr @ b[1:]) * (1 - zz + zz * math.exp(b[0]))
            direct = math.log(rate[0] * ref_mass / math.fsum(rate))
            assert abs(direct - gain[j, arm]) < 1e-11
    days = np.unique(dates)
    repeated = np.repeat(dates, np.diff(delim))
    err = (pred - x[:, 7:8])**2
    rows = np.arange(len(x))
    event = np.isin(rows, at)
    kept = []
    for day in days:
        mask = dates == day
        q = (repeated == day) & (x[:, 0] > 0)
        print("day", day, "starts", int(mask.sum()), "gain", gain[mask].mean(0))
        for desc, take in [("all Q", q), ("starts Q", q & event), ("short", q & (click < 3)),
                           ("long", q & (click >= 3))]:
            if take.any():
                print(desc, int(take.sum()), "labelled end", int(x[take, 7].sum()),
                      "Brier", err[take].mean(0))
        diff = gain[mask].mean(0)
        loss = err[q].mean(0)
        kept.append(bool(diff[0] > max(0, *diff[1:]) and loss[0] < min(loss[1:])))
        if label == "all":
            ixs = np.flatnonzero(mask)
            events = [i for i, _, _ in data[0]["risk_sets"](data[1])]
            worst = ixs[np.argmin(gain[mask, 0])]
            iv = data[1][events[worst]]
            print("worst", iv["stem"], iv["target"], gain[worst, 0])
            by_clip = Counter()
            for ix in ixs:
                by_clip[data[1][events[ix]]["stem"]] += int(q[at[ix]:delim[ix+1]].sum())
            print("largest Q risk contribution by event clip", by_clip.most_common(1))
    print("equal days", np.mean([gain[dates == d].mean(0) for d in days], axis=0),
          "passes per date", kept)


if __name__ == "__main__":
    args = list(map(Path, sys.argv[1:]))
    np.set_printoptions(precision=8, suppress=True)
    est = inventory(*args[1:3])
    weights = fit(args[:3])
    m, api, iv, other, own = p["may"]["may"](*args[3:])
    print("arms in order: count+age, age only, minimum three")
    for label, remove in [("all", ()), ("omit uncertain", m["UNCERTAIN"]),
                          ("omit sw140b", ("sw140b",))]:
        sub = [v for v in iv if v["stem"] not in remove and v["tag"] not in remove]
        audit(label, (api, sub, other, own), est, *weights)
