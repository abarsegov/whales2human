"""7a361c45. python -I array_cross.py vertical_line.py vertical_line_updated.py vertical_line_fixed.py data"""
from collections import Counter
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, resample_poly, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import array_four as four
from array_four import FS, rev, weak

BANDS = ("anchor", "expected", "early")


def reverse(raw):
    filt = butter(4, (2000, 20000), fs=FS, btype="bandpass", output="sos")
    # Channel 4 clips are compared against 3 for the first time *after* fixing the candidates.
    sig = np.stack([resample_poly(raw[:, c].astype(np.float32), 1, 6) for c in (3, 2)])
    return sosfiltfilt(filt, sig, axis=1).astype(np.float32)


def classify(v, x, time, info, i, f, t, signal):
    _, keys, pose = info
    d4 = round(x[i, v.D4]*48)
    lag, r = weak.measure(signal, t, (1,))[1]
    verdict = "missing" if abs(r) < .7 else "agree" if 10*abs(lag+d4) <= 288 else "conflict"
    pred = (f-1)*60*FS+t-d4
    idx = np.arange(np.searchsorted(time, pred-48), np.searchsorted(time, pred+48, side="right"))
    assert len(idx) <= 1
    if not len(idx):
        return verdict, "no peak", None, None, None
    j = idx[0]
    assert x[j, v.FILE] == f
    fail = []
    if abs(x[j, v.R4]) < .7:
        fail.append("weak4")
    if abs(x[j, v.R5]) < .7:
        fail.append("weak5")
    if max(abs(x[j, v.D4]), abs(x[j, v.D5])) >= 18:
        fail.append("lag")
    assert bool(fail) == (j not in keys)
    if fail:
        return verdict, "+".join(fail), None, None, None
    back = bool(abs(time[j]+round(x[j, v.D4]*48)-((f-1)*60*FS+t)) <= 48)
    fits = bool(np.max(np.abs(x[j, [v.D5, v.D4]]-pose[i])) < v.SAME)
    return verdict, "accepted", bool(keys[i] == keys[j]), back, fits


def recompute(v, x, cases, f, wav, saved):
    raw = v.read(wav)
    marks = four.detect(raw[:, [3, 0, 4]])
    times = np.array(list(marks))
    group = {}
    for (j, _), case in sorted(cases.items()):
        if f != j:
            continue
        i = case["prior"][-1]
        group[i] = four.locate(marks, times, four.anchor(v, x[i], case["p"]))
    obs = list(group.values())
    check = [f, len(marks), len(obs), four.count(obs, "anchor")]
    check.extend(four.count(obs, band, supported) for supported in (False, True) for band in BANDS[1:])
    assert check == saved[f]
    return group, reverse(raw)


def analyze(rows):
    for name in BANDS:
        events = [event for record in rows for event in record[name]]
        assert len(events) == {"anchor": 194, "expected": 82, "early": 6}[name]
        print(name, "arrivals", len(events), "reverse on 3", dict(Counter(a for a, *_ in events)))
        print("among agreements on 1", dict(Counter(a for a, *_, one in events if one == "agree")))
        print("reverse result and original peak class")
        for item, n in sorted(Counter((a, b) for a, b, *_ in events).items()):
            print(*item, n)
        if name != "anchor":
            print("accepted by original: same path, reciprocal, fit B, count")
            for item, n in sorted(Counter((p, back, fits) for _, b, p, back, fits, _ in events
                                          if b == "accepted").items()):
                print(*item, n)

    def count(group, name, strict=False):
        return sum(any(a == "agree" and (not strict or b != "accepted") for a, b, *_ in row[name]) for row in group)

    def joint(name):
        return sum(a == "agree" and one == "agree" for row in rows for a, *_, one in row[name])

    controls = count(rows, "anchor")
    print("known anchors agreeing on 3", controls, "/ 194")
    print("distinct supported on both, expected early", joint("expected"), joint("early"))
    by = []
    print("file expected early difference (histories with agreement on 3)")
    for f in range(5, 19):
        group = [r for r in rows if r["f"] == f]
        a, b = count(group, "expected"), count(group, "early")
        print(f, a, b, a-b)
        by.append(a-b)
    d = sum(by)
    print("expected early excess, positive minutes, omit range", count(rows, "expected"), count(rows, "early"),
          d, sum(k > 0 for k in by), d-max(by), d-min(by))
    print("excluding accepted peaks expected early", count(rows, "expected", True), count(rows, "early", True))
    gate = [d >= 10, sum(k > 0 for k in by) >= 5, d-max(by) > 0, joint("expected") >= 5,
            joint("expected") > joint("early"), 5*controls >= 4*194]
    print("excess files omission joint contrast controls", *gate, "pass", all(gate))

def main(orig, updated, fixed, data):
    old, x = rev.ar.inputs(orig, updated, data)
    v = rev.corrected(fixed, old)
    time = np.rint(x[:, v.T]*FS).astype(np.int64)
    paths = rev.latest(v, x)
    cases, scores, audit = rev.score(v, x, time, paths, False)
    here = Path(__file__).resolve().parent
    assert (scores+audit).strip() in (here/"array-revision-output.txt").read_text()
    saved = {int(s.split()[0]): list(map(int, s.split()))
             for s in (here/"array-four-output.txt").read_text().splitlines() if s and s[0].isdigit()}
    assert len(saved) == 14
    info = rev.ab.context(v, x, paths)
    files = [data/"S06V"/s.split()[1] for s in orig.with_name("vertical.sha256").read_text().splitlines() if s]
    rows = []
    seen = {band: set() for band in BANDS}
    for f in range(5, 19):
        group, signal = recompute(v, x, cases, f, files[f-1], saved)
        for i, record in group.items():
            row = {"f": f}
            for band in BANDS:
                row[band] = []
                for key, one in record[band].items():
                    assert key not in seen[band] and key[0] == f
                    seen[band].add(key)
                    z = classify(v, x, time, info, i, f, key[1], signal)
                    row[band].append((*z, one))
            rows.append(row)
        del signal
    assert len(rows) == 218
    print("verified per-file counts and uniqueness within each window")
    analyze(rows)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
