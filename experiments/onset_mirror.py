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


def panels(audit=False):
    marks = inventory(audit)
    extra, flags = otv.load(ROOT, DATA)
    d, tags = otv.panel(extra)
    master = ome.load(ROOT, DATA)
    held = np.isin(master.day, master.dates)
    assert len(master.day) == 500 and held.sum() == 475
    for label, table in [("original", transfer.subset(master, held)), ("extra", d)]:
        rows = marks[label]
        np.testing.assert_array_equal([r.day for r in rows], table.day)
        np.testing.assert_array_equal([r.past for r in rows], table.lag)
        np.testing.assert_array_equal([r.rate for r in rows], table.rate)
        if label == "extra":
            assert [(r.tag, r.tick) for r in rows] == [(r.tag, r.tick) for r in extra]
        matched = np.array([bool(r.future) for r in rows])
        alt = np.array([r.future or r.past for r in rows])
        yield label, master, table, matched, alt, flags if label == "extra" else None


def predict(train, x, y, w, test):
    beta = transfer.coefficients(x, y, w)
    estimate = transfer.apply(test, beta)
    ref = fc.predict(x, y, w, test)
    assert len(train.day) == len(x)
    np.testing.assert_allclose(ref, estimate, rtol=0, atol=1e-9)
    return estimate


def forecast(master, d, alt, sensor, plant=False):
    study = prior.Study(master)
    y = transfer.target(d, sensor, plant)
    guesses = np.zeros((len(y), 5, 3), dtype=complex)
    coverage = np.zeros(len(y), int)
    for mask, original, w, median in study.folds:
        date = master.day[original][0]
        ids = d.day == date
        if not ids.any():
            continue
        tr = transfer.subset(master, mask)
        te = transfer.subset(d, ids)
        assert tr.day.max() < date and set(tr.group).isdisjoint(te.group)
        coverage[ids] += 1
        # Typical delays are computed with training weights only.
        seconds, _ = prior.medians(master, mask, w)
        med = np.array([[math.floor(x*F(float(rate))+F(1, 2)) for x in seconds] for rate in te.rate])
        inputs = transfer.features(tr, sensor, median[mask])[:3]
        trial = transfer.features(te, sensor, med)[:3]
        control = transfer.features(te, sensor, med, alt[ids])[2]
        response = transfer.target(tr, sensor, plant)
        for col, (a, b) in enumerate(zip(inputs, trial), 1):
            guesses[ids, col] = predict(tr, a, response, w, b)
        guesses[ids, 4] = predict(tr, inputs[2], response, w, control)
    assert (coverage == 1).all()
    return guesses, y


def loss(guess, y):
    return np.sum(abs(guess-y[:, None, :])**2, axis=-1)


def average(d, errors, k):
    assert k.any()
    return fc.weights(d.day[k], d.group[k]) @ errors[k]


def gain(row):
    return 100*(1-row[3]/row[4])


def typical(row):
    return 100*(1-row[3]/row[2])


EXPECTED = {
    ("original", 0): [1., 1.0135843, 1.0231426, .9545845],
    ("original", 1): [1., 1.0014361, 1.0212248, .9613118],
    ("extra", 0): [1., .9300996, .9029112, .8530365],
    ("extra", 1): [1., 1.0345992, 1.0924781, 1.0069199],
}


def report():
    print("panel sensor selection n zero recent median true mirror vs_median% vs_mirror% win loss tie")
    for label, master, d, keep, alt, _ in panels():
        for s, axis in enumerate("AM"):
            pred, y = forecast(master, d, alt, s)
            err = loss(pred, y)
            all_rows = np.ones(len(keep), bool)
            full = average(d, err, all_rows)
            np.testing.assert_allclose(full[:4], EXPECTED[label, s], rtol=0, atol=1e-7)
            def line(name, k, equal=False, joint=True):
                row = err[k].mean(0) if equal else average(d, err, k)
                msg = [label, axis, name, k.sum(), *(f"{v:.7f}" for v in row[:4])]
                if joint:
                    gap = err[k, 4] - err[k, 3]
                    print(*msg, f"{row[4]:.7f}", f"{typical(row):+.5f}", f"{gain(row):+.5f}",
                          (gap > 0).sum(), (gap < 0).sum(), (gap == 0).sum())
                else:
                    print(*msg, "-", f"{typical(row):+.5f}", "-")
                return row
            line("all", all_rows, joint=False)
            line("excluded", ~keep, joint=False)
            main = line("paired", keep)
            eq = line("equal_row", keep, True)
            for day in np.unique(d.day[keep]):
                line("day_"+str(day), keep & (d.day == day))
            positives, deletions = [], []
            for g in np.unique(d.group[keep]):
                positives.append(gain(line("group_"+str(g), keep & (d.group == g))) > 0)
                deletions.append(gain(line("omit_"+str(g), keep & (d.group != g))) > 0)
            if s == 0 and label == "original":
                ok = (gain(main) >= 1 and main[3] < min(main[:3]) and
                      sum(positives) >= 4 and all(deletions) and gain(eq) > 0)
            elif label == "extra":
                ok = gain(main) > 0 and all(positives) and all(deletions)
            else:
                ok = gain(main) > 0
            print(label, axis, "performance gate alone", bool(ok))
    print("full replay and independent ridge solvers agree")


if __name__ == "__main__" and sys.argv[1] == "score":
    report()


def challenges():
    for name, master, d, k, alt, links in panels(audit=True):
        actual, y = forecast(master, d, alt, 0)
        err = loss(actual, y)
        # Rows outside the matched roster used identical lags by construction.
        assert (~k).any()
        np.testing.assert_array_equal(actual[~k, 3], actual[~k, 4])
        blocks = np.unique(d.group[k])
        delta = []
        for g in blocks:
            row = average(d, err, k & (d.group == g))
            delta.append(row[4]-row[3])
        signs = np.array(list(product([1., -1.], repeat=len(delta))))
        diff = signs @ np.asarray(delta) / len(delta)
        print(name, "linked groups", *blocks, "loss difference", *(f"{x:+.8f}" for x in delta))
        print("all reversals identity first", *(f"{x:+.8f}" for x in diff))
        print("as large incl identity", (diff >= diff[0]).sum(), "of", len(diff))
        if links is not None:
            keep = k & ~links[:, 2]
            counts = Counter(int(g) for g in d.group[keep])
            print("unlinked", int(keep.sum()), sorted(counts.items()),
                  "enough", sum(n >= 5 for n in counts.values()) >= 2)
            if keep.any():
                x = average(d, err, keep)
                print("unlinked true mirror gain", f"{x[3]:.7f} {x[4]:.7f} {gain(x):+.5f}")
        p, a = forecast(master, d, alt, 0, plant=True)
        b = ome.templates(d, alt, 0).mean(axis=1)
        for label, goal, index in (("earlier", a, 3), ("later", b, 4)):
            row = average(d, loss(p, goal), k)
            v = 100*(1-row[index]/row[7-index])
            print("plant", label, "true mirror matching_advantage",
                  f"{row[3]:.7f} {row[4]:.7f} {v:+.5f}", "pass", v >= 10)
    print("identical lag checks passed on all unmatched issues")


if __name__ == "__main__" and sys.argv[1] == "checks":
    challenges()
