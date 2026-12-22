"""9ab71e64. python -I hawaii_forward.py UPSTREAM_EXPERIMENTS DATA_DIR"""
from datetime import datetime
import hashlib
import importlib.util
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hawaii_clock as model

TICK = 100000
MINUTE = 60*TICK
PINS = {"beat_pace.py": "363c023e7faef3ca5395d737f7b236d013075a0435b137c66e42f0040afcb9a2",
        "beat-clicks.md5": "dc3f61c22729caebf280d5829c0ba186f3821a83dcff2c9241c792a294ce489c",
        "beat-pace.sha256": "a13697503e9a7f132166916511cc71c2eee1e57a9374e9ca9dbf08e7e03f9e2d"}


def source(reader):
    for name, digest in PINS.items():
        assert hashlib.sha256(reader.with_name(name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == digest
    spec = importlib.util.spec_from_file_location("pinned_pace", reader)
    bp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bp)
    return bp


def load(reader, root, date):
    pins = dict(line.split()[::-1] for line in reader.with_name("beat-pace.sha256").read_text().splitlines())
    path = root/"S08K"/f"{date}.npy"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == pins[path.name]
    x = np.load(path, allow_pickle=False).astype(np.int64)
    assert x.shape[1] == 2 and np.all(np.diff(x[:, 0]) >= 0)
    stamps = []
    for line in reader.with_name("beat-clicks.md5").read_text().splitlines():
        _, name, day = line.split()
        if day == date:
            stamps.append(datetime.strptime("".join(Path(name).stem.split("_")[1:3]), "%Y%m%d%H%M%S"))
    starts = np.array([int((s-stamps[0]).total_seconds())*TICK for s in stamps])
    assert np.all(np.diff(starts) > 0)
    bad = np.flatnonzero(np.diff(starts) != MINUTE)
    ok = np.ones(len(starts), bool)
    ok[bad] = ok[bad+1] = False
    file = np.searchsorted(starts, x[:, 0], side="right")-1
    assert np.all(file >= 0) and np.all(x[:, 0] < starts[file]+MINUTE)
    print(date, "marks minutes dropped files (1-based)",
          len(x), len(starts), (np.flatnonzero(~ok)+1).tolist(), flush=True)
    return x, starts, ok, file


def forecast(bp, x, starts, ok):
    assert bp.LEAST == 18
    tracks = []
    for path in bp.follow(*(x/(1e5, 1e4)).T):
        keep = path[np.r_[True, np.diff(x[path, 0]) > 3000]]
        if len(keep) < 18:
            continue
        assert np.all(np.diff(x[keep, 0]) > 3000)
        a = model.Track(x[keep], starts, ok)
        a.name = int(path[0])
        tracks.append(a)
    early = np.array([a.t[17] for a in tracks])
    late = np.array([a.t[-1]+150000 for a in tracks])
    groups = []
    eligible = 0
    for b in tracks:
        if not len(b.b):
            continue
        # Even the most recent A will be too old beyond 1.5 s.
        overlap = (early < b.t[b.b[-1]]) & (late >= b.t[b.b[0]])
        for j in np.flatnonzero(overlap):
            a = tracks[j]
            if a is b:
                continue
            count, rows = model.predict(a, b)
            eligible += count
            if len(rows):
                key = np.tile([a.name, b.name], (len(rows), 1))
                groups.append(np.column_stack((key, rows)))
    v = np.concatenate(groups) if groups else np.empty((0, 9))
    return eligible, v[np.lexsort((v[:, 3], v[:, 1], v[:, 0]))]


def prefix_check(bp, x, starts, ok, full):
    checks = []
    for third in [1, 2]:
        cutoff = starts[0]+third*(starts[-1]+MINUTE-starts[0])//3
        _, early = forecast(bp, x[:np.searchsorted(x[:, 0], cutoff, side="right")], starts, ok)
        expected = full[full[:, 2] <= cutoff]
        np.testing.assert_array_equal(expected[:, :5], early[:, :5])
        np.testing.assert_allclose(expected[:, 5:8], early[:, 5:8], atol=1e-9, rtol=0)
        done = early[:, 4] <= cutoff
        np.testing.assert_array_equal(expected[done, 8], early[done, 8])
        checks.append((len(early), int(done.sum())))
    print("prefix checks (predictions, resolved)", checks, flush=True)


def summary(count, full):
    if not len(full):
        print("eligible", count, "no forecasts")
        return np.zeros((3, 5))
    ab, counts = np.unique(full[:, :2], axis=0, return_counts=True)
    largest = ab[np.argmax(counts)]
    rows = full[:, 2:]
    drop = rows[np.any(full[:, :2] != largest, axis=1)]
    _, group, n = np.unique(full[:, [1, 3]], axis=0, return_inverse=True, return_counts=True)
    mean = np.zeros((len(n), 7))
    np.add.at(mean, group, rows)
    mean /= n[:, None]
    np.testing.assert_allclose(mean[group, 6], rows[:, 6], atol=1e-9, rtol=0)
    print("eligible rows pairs events maxMultiplicity largestShare clippedFraction",
          count, len(rows), len(counts), len(n), n.max(), round(counts.max()/len(rows), 6),
          round(np.mean(abs(rows[:, 6]) >= 50), 6))
    return np.stack([model.total(a) for a in (rows, mean, drop)])


def run(reader, root):
    bp = source(reader)
    data = []
    for date in ("2017-07-16", "2017-09-18", "2017-10-28"):
        x, starts, ok, files = load(reader, root, date)
        count, full = forecast(bp, x, starts, ok)
        prefix_check(bp, x, starts, ok, full)
        data.append(summary(count, full))
    days = np.array(data)
    print("primary supported, pass", model.assess(days[:, 0]))
    for label, totals in zip(("primary", "event", "drop"), days.transpose(1, 0, 2)):
        if min(totals[:, 0]) <= 0:
            print(label, "empty date", totals[:, 0])
            continue
        mse = totals[:, 1:]/totals[:, :1]
        gain = mse[:, 0]-mse[:, 1]
        print(label, "n history phase unrelated period saved")
        for n, row, g in zip(totals[:, 0], mse, gain):
            print(int(n), *np.round(np.r_[row, g], 6))
        print("equal-day", *np.round(mse.mean(axis=0), 6), round(gain.mean(), 6),
              "omit gains", *np.round((gain.sum()-gain)/2, 6))


if __name__ == "__main__":
    run(Path(sys.argv[1])/"beat_pace.py", Path(sys.argv[2]))
