"""OMR. Later marks place windows on the same pre-issue sensor record as real ones."""
from bisect import bisect_left
from collections import Counter
from fractions import Fraction as F
from itertools import product
import math
from pathlib import Path
import sys
from typing import NamedTuple

ROOT = Path(sys.argv[2])
DATA = Path(sys.argv[3])
sys.path[:0] = [str(Path(__file__).resolve().parent), str(ROOT/"experiments")]
import onset_order as oor
import onset_transfer as otv
import onset_memory as ome
import oor_forecast as fc
import ome_forecast as prior
import otv_forecast as transfer
from omr_check import reference, fixture
import numpy as np
from scipy.io import loadmat


class Issue(NamedTuple):
    tag: str
    day: int
    tick: int
    rate: float
    past: tuple
    future: tuple
    reason: str


def forward(t, times, rate):
    k = bisect_left(times, t+6*rate)
    nxt = times[k:k+4]
    if len(nxt) != 4 or nxt[-1] > t+60*rate:
        return (), "few"
    if nxt[-1]-nxt[0] < 5*rate:
        return (), "span"
    if max(np.diff([t]+nxt)) > 15*rate:
        return (), "gap"
    assert t+oor.offsets(rate, .5).max() < nxt[0]
    return (nxt[-1]-t, nxt[0]-t), "kept"


def inventory(audit=False):
    files, sensors, bounds, calls, csv, catalog, end = otv.inputs(ROOT, DATA, oor)
    fixture()
    records = {"original": [], "extra": []}
    rates = set()
    for tag, path in sorted(sensors.items()):
        key = tag[5:]
        if key == "115b":
            continue
        day = int(tag[2:4])*1000+int(key[:3])
        if day < 15000:
            continue
        panel = "original" if tag in files else "extra"
        mat = loadmat(path, variable_names=["A", "M", "fs"], squeeze_me=True)
        rate = float(mat["fs"])
        data = np.column_stack([mat["A"], mat["M"]])
        valid = np.isfinite(data).all(axis=1)
        if panel == "extra":
            assert rate == 10
            edges = otv.segments(tag, bounds, end, len(data))
        else:
            lo, hi = bounds[tag]
            cuts = [math.ceil(lo*rate), min(len(data), math.ceil(rate*min(hi, oor.END[key])))]
            if key == "091a":
                cuts.insert(1, int(rate*6432))
            edges = zip(cuts, cuts[1:])
        for left, right in edges:
            times = sorted({math.floor(F(x)*F(rate)) for x in calls[key]})
            times = [x for x in times if left <= x < right]
            ready = []
            for t, q in oor.schedule(calls[key], rate, left, right, valid):
                start, stop = t-math.floor(60.5*rate), t+math.ceil(-.5*rate)
                target = t + oor.offsets(rate, .5)
                if start < left or not valid[start:stop].all():
                    continue
                if target.max() >= right or not valid[target].all():
                    continue
                lag = (t-q[0], t-q[-1])
                alt, reason = forward(t, times, rate)
                ready.append(Issue(tag, day, t, rate, lag, alt, reason))
                if audit and rate not in rates:
                    # The entire lag bank is available 0.5 s before issue.
                    sample = data[start:target.max()+1].copy()
                    cut = t-start
                    before = ome.at_lags(oor, sample, cut, rate)
                    bank = ome.fixed(oor, sample, cut, rate)
                    sample[cut:] = np.nan
                    np.testing.assert_array_equal(before, ome.at_lags(oor, sample, cut, rate))
                    np.testing.assert_array_equal(bank, ome.fixed(oor, sample, cut, rate))
                    assert np.isfinite(before).all()
                    rates.add(rate)
            check = reference(csv, tag, rate, left, right, [r.tick for r in ready])
            assert check == {r.tick: r.future for r in ready if r.future}, tag
            records[panel].extend(ready)
    if audit:
        assert rates == {10., 12.5}
        print("future sensor intervention passed", *sorted(rates))
    assert [len(v) for v in records.values()] == [475, 98]
    return records


def enough(rows, panel):
    minimum, groups = (100, 4) if panel == "original" else (30, 3)
    counts = Counter(oor.GROUP[r.day % 1000] for r in rows if r.future)
    return sum(counts.values()) >= minimum and sum(n >= 5 for n in counts.values()) >= groups


def support():
    print("23 input hashes and independent schedule checks")
    for panel, rows in inventory().items():
        print(panel, "tag n few span gap kept")
        for tag in sorted({r.tag for r in rows}):
            count = Counter(r.reason for r in rows if r.tag == tag)
            print(tag, sum(count.values()), *(count[k] for k in ("few", "span", "gap", "kept")))
        kept = [r for r in rows if r.future]
        print("total", len(rows), len(kept), "adequate", enough(rows, panel))
        print("groups", sorted(Counter(oor.GROUP[r.day % 1000] for r in kept).items()))
        for name in ("past", "future"):
            v = np.array([np.asarray(getattr(r, name))/r.rate for r in kept])
            print(name, "far near quartiles (s)", np.round(np.percentile(v, [25, 50, 75], axis=0), 3).tolist())
        match = np.array([np.equal(r.past, r.future) for r in kept])
        print("equal far near both", *match.sum(0), match.all(1).sum())


if __name__ == "__main__" and sys.argv[1] == "support":
    support()
