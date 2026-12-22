"""2df69018. python -I hawaii_flanks.py beat_pace.py DATA_DIR"""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hawaii_masking as m


def construct(reader, data, bp, day, pins):
    x, starts, ok, files = m.h.load(reader, data, day)
    ids = m.targets(bp, x, starts, ok, files)
    print("known regular targets", len(ids))
    exp = [m.exposures(x, ids, starts, ok, files, k) for k in m.OFFSETS]
    bins = np.full((len(ids), 4), -1)
    # Three strict losses, three loose losses, then B1 missed with both flanks
    # retained (last column also requires retention of the added click).
    values = np.zeros((len(ids), 4, 8), dtype=bool)
    for col, (sel, other, arm) in enumerate(exp):
        name = f"mix/{day}-{m.OFFSETS[col]}.npy"
        path = data/"S08K"/name
        assert sha256(path.read_bytes()).hexdigest() == pins[name]
        peaks = np.load(path, allow_pickle=False).astype(np.int64)
        bins[sel, col] = arm
        for j in (0, 1, 2):
            y = x[ids[sel, j]]
            values[sel, col, j] = ~m.survives(peaks, y)
            values[sel, col, j+3] = ~m.survives(peaks, y, 200)
        b0, b1, b2 = values[sel, col, :3].T
        values[sel, col, 6] = b1 & ~b0 & ~b2
        values[sel, col, 7] = values[sel, col, 6] & m.survives(peaks, other)
    m.summarize(bins, values[:, :, 1], values[:, :, 4], values[:, :, 7])
    return bins, values


def paired(bins, val, target, skip=None):
    cols = np.array([i != skip for i in range(4)])
    near = (bins == target) & cols
    far = (bins == 3) & cols
    use = near.any(1) & far.any(1)
    n = int(use.sum())
    if n == 0:
        return np.array([0]+[np.nan]*10)

    def average(mask):
        a = mask[use]
        return (a[:, :, None]*val[use]).sum(1)/a.sum(1)[:, None]

    left, right = average(near), average(far)
    d = (left-right).mean(0)
    strict = d[1]-(d[0]+d[2])/2
    loose = d[4]-(d[3]+d[5])/2
    return np.r_[n, d[:3], strict, loose, left[:, 6:].mean(0), right[:, 6:].mean(0), d[4]]


def run(reader, data):
    bp = m.h.source(reader)
    pin = reader.with_name("beat-pace-mix.sha256")
    assert sha256(pin.read_bytes()).hexdigest() == m.PINS
    pins = dict(line.split()[::-1] for line in pin.read_text().splitlines())
    prior = (HERE/"hawaii-masking-output.txt").read_text()
    with redirect_stdout(StringIO()) as earlier:
        days = [construct(reader, data, bp, day, pins) for day in bp.HELD_OUT]
    assert prior.startswith(earlier.getvalue())
    print("all date-level primary tables reproduced")
    for k in (1, 2):
        print("6-15 ms" if k == 1 else "15-30 ms")
        arr = np.stack([paired(*day, k) for day in days])
        print("date n B0 B1 B2 adjusted loose-adjusted isolated isolated+added ref-isolated ref-isolated+added loose-B1")
        for date, row in zip(bp.HELD_OUT, arr):
            print(date, int(row[0]), *np.round(row[1:], 8))
        print("mean", *np.round(arr[:, 1:].mean(0), 8))
        print("omitted min-n raw adjusted raw>=5pp")
        tests = []
        for i, label in enumerate((*m.OFFSETS, *bp.HELD_OUT)):
            if i < 4:
                a = np.stack([paired(*day, k, i) for day in days])
            else:
                a = np.delete(arr, i-4, axis=0)
            n = int(min(a[:, 0]))
            raw, adj = a[:, [2, 4]].mean(0)
            print(label, n, *np.round([raw, adj], 8), raw >= .05)
            tests.append(n >= 30 and adj > 0)
        checks = [np.all(arr[:, 4] > 0), arr[:, 4].mean() >= .03, arr[:, 5].mean() > 0, all(tests)]
        print("sign size loose deletion", *checks, "pass", all(checks))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
