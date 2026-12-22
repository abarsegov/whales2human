"""273dc727. python -I array_four.py vertical_line.py vertical_line_updated.py vertical_line_fixed.py data"""
from collections import Counter
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, resample_poly, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import array_weak as weak
from array_weak import FS, rev


def detect(raw):
    # Three inputs in order 4, 1, 5. Deliberately pass no waveform from channel 3.
    assert raw.shape[1] == 3
    low = np.stack([resample_poly(c.astype(np.float32), 1, 6) for c in raw.T])
    filt = butter(4, [2000, 20000], fs=FS, btype="bandpass", output="sos")
    y = sosfiltfilt(filt, low, axis=-1).astype(np.float32)
    power = uniform_filter1d(y[0]**2, 14)
    blocks = len(power)//24000
    medians = np.median(power[:blocks*24000].reshape(blocks, -1), axis=-1)
    floor = np.interp(np.arange(len(power)), (np.arange(blocks)+.5)*24000, medians)
    idx = weak.peaks(power/floor, 20)
    marks = {int(t): weak.measure(y, t, (1, 2)) for t in idx}
    return marks


def compare_source(v, raw, marks):
    # The pinned function reshapes its output for four channels. Duplicate 5 and ignore that last copy.
    saved = v.USED
    try:
        v.USED = (0, 1, 2, 2)
        ref = v.clicks(raw)
    finally:
        v.USED = saved
    assert np.array_equal(np.rint(ref[:, 0]*FS).astype(int), list(marks))
    for p, row in zip(marks, ref):
        for c in (1, 2):
            lag, r = marks[p][c]
            assert round(row[2*c]*48) == lag and abs(row[2*c+1]-r) < 1e-10
    print("file 5 independent reference replay", len(marks))


def anchor(v, row, p):
    f = int(row[v.FILE])
    d1, d4, d5 = np.rint(row[[v.D1, v.D4, v.D5]]*48).astype(int)
    known1 = abs(row[v.R1]) >= .7
    t4 = int(round(row[v.T]*FS)-(f-1)*60*FS+d4)
    return f, t4, int(p), int(d5-d4), int(d1-d4) if known1 else None


def locate(marks, times, info):
    f, t4, p, five, one = info
    dt = 10*(times-t4)
    record = {"f": f, "known1": one is not None}
    assert t4+1.2*p < 60*FS-weak.REACH-weak.WINDOW
    for name, mask in (("anchor", abs(dt) <= 480), ("early", (3*p <= dt) & (dt <= 7*p)),
                       ("expected", (8*p <= dt) & (dt <= 12*p))):
        found = {}
        for t in times[mask]:
            d5, q5 = marks[t][2]
            if abs(q5) < .7 or 10*abs(d5-five) > 288:
                continue
            d1, q1 = marks[t][1]
            if one is None or abs(q1) < .7:
                label = "missing"
            else:
                label = "agree" if abs(d1-one) <= 48 else "disagree"
            found[(f, int(t))] = label
        record[name] = found
    return record


def count(rows, band, support=False):
    return sum("agree" in r[band].values() if support else bool(r[band]) for r in rows)


def total(rows):
    print("anchor coverage, all, additional support, usable on 1", count(rows, "anchor"), len(rows),
          count(rows, "anchor", True), sum(r["known1"] for r in rows))
    unique, strong = {}, {}
    for name in ("anchor", "expected", "early"):
        ids = Counter(k for r in rows for k in r[name])
        flags = Counter(t for r in rows for t in r[name].values())
        unique[name] = len(ids)
        strong[name] = len({k for r in rows for k, t in r[name].items() if t == "agree"})
        print(name, "histories, unique, reused, extra uses", count(rows, name), len(ids),
              sum(n > 1 for n in ids.values()), sum(ids.values())-len(ids))
        print("on 1 agree disagree missing, agreeing histories, unique supported",
              *(flags[k] for k in ("agree", "disagree", "missing")), count(rows, name, True), strong[name])
    pairs = Counter((bool(r["expected"]), bool(r["early"])) for r in rows)
    print("expected only, early only, both, neither",
          *(pairs[k] for k in ((True, False), (False, True), (True, True), (False, False))))
    for label in (0, 1):
        z = [r for r in rows if r["label"] == label]
        print("prior label n, expected early, with 1", label, len(z),
              *(count(z, name, require) for require in (False, True) for name in ("expected", "early")))
    delta = count(rows, "expected")-count(rows, "early")
    benefits = []
    for f in range(5, 19):
        z = [r for r in rows if r["f"] == f]
        benefits.append(count(z, "expected")-count(z, "early"))
    assert sum(benefits) == delta
    positive = sum(d > 0 for d in benefits)
    print("difference, unique difference, positive minutes, omission range", delta,
          unique["expected"]-unique["early"], positive, delta-max(benefits), delta-min(benefits))
    checks = [delta >= 10, positive >= 5, delta > max(benefits), strong["expected"] >= 5,
              count(rows, "expected", True) > count(rows, "early", True), unique["expected"]-unique["early"] >= 10]
    print("excess minutes omission confirmed contrast unique", *checks, "pass", all(checks))
    print("recover >=50%", 2*count(rows, "anchor") >= len(rows))


def main(orig, changed, fixed, data):
    old, x = rev.ar.inputs(orig, changed, data)
    v = rev.corrected(fixed, old)
    time = np.rint(x[:, v.T]*FS).astype(np.int64)
    cases, scores, audit = rev.score(v, x, time, rev.latest(v, x), False)
    assert (scores+audit).strip() in Path(__file__).with_name("array-revision-output.txt").read_text()
    files = [data/"S06V"/s.split()[1] for s in orig.with_name("vertical.sha256").read_text().splitlines() if s]
    rows = []
    print("file peaks n anchors expected early expected+1 early+1")
    for f in range(5, 19):
        raw = v.read(files[f-1])[:, [3, 0, 4]]
        marks = detect(raw)
        if f == 5:
            compare_source(v, raw, marks)
        del raw
        times = np.array(list(marks))
        group = []
        for (j, t), case in sorted(cases.items()):
            if j == f:
                i = case["prior"][-1]
                assert t == time[i] and x[i, v.FILE] == f
                record = locate(marks, times, anchor(v, x[i], case["p"]))
                record["label"] = case["hit"]
                group.append(record)
        print(f, len(times), len(group), count(group, "anchor"),
              *(count(group, name, support) for support in (False, True) for name in ("expected", "early")), flush=True)
        rows.extend(group)
    assert len(rows) == 218 and sum(r["label"] for r in rows) == 131
    total(rows)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
