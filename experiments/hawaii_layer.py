"""b1c7957e. python -I hawaii_layer.py beat_pace.py DATA_DIR"""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hawaii_masking as m
from hawaii_overdue import MINUTE, TICK


def prepare(bp, x, files, ids):
    # Recover the historical indices separately from the upstream tracker.
    slots = {idx: n for n, idx in enumerate(ids[:, 0])}
    history = np.full((len(ids), 8), -1, dtype=int)
    pool = []
    for path in bp.follow(*(x/(1e5, 1e4)).T):
        chain = path[np.r_[True, np.diff(x[path, 0]) > 3000]]
        for j in range(17, len(chain)):
            k = chain[j]
            if k in slots:
                history[slots[k]] = chain[j-5:j+3]
            last = chain[j-1]
            if files[k] == files[last] and x[k, 0]-x[last, 0] <= 5*TICK:
                pool.append(k)
    assert np.all(history >= 0) and np.array_equal(history[:, 5:], ids)
    period = np.sort(np.diff(x[history[:, :6], 0], axis=1), axis=1)[:, 2]
    return history, period, x[sorted(pool)]


def classify(x, starts, ok, files, ids, pool, period, offset):
    valid = np.zeros(len(ok), bool)
    valid[:-offset] = ok[:-offset] & ok[offset:] & ((starts[offset:]-starts[:-offset]) == offset*MINUTE)
    # Exclude any internal seam, even if deviations were to cancel.
    for f in np.flatnonzero(np.diff(starts) != MINUTE):
        valid[max(f-offset+1, 0):f+1] = False
    enrolled = np.flatnonzero(valid[files[ids[:, 0]]])
    cases, cues = [], []
    categories = [0]*4
    for row in enrolled:
        anchor = ids[row, 0]
        projected_origin = x[anchor, 0]+offset*MINUTE
        p = period[row]
        lo, hi = np.searchsorted(pool[:, 0], [projected_origin+(3*p+9)//10, projected_origin+12*p//10+1])
        marks = pool[lo:hi]
        marks = marks[abs(marks[:, 1]-x[anchor, 1]) >= 5000]
        delta = 10*(marks[:, 0]-projected_origin)
        early = marks[(delta >= 3*p) & (delta <= 7*p)]
        expected = marks[(delta >= 8*p) & (delta <= 12*p)]
        tag = int(bool(len(early)))+2*int(bool(len(expected)))
        categories[tag] += 1
        if tag not in (1, 2):
            continue
        chosen = (early if tag == 1 else expected).copy()
        chosen[:, 0] -= offset*MINUTE
        assert np.all(10*(chosen[:, 0]-x[anchor, 0]) <= 16*p-TICK)
        # The two flags are for later sensitivity analyses only.
        pred = np.any(abs(chosen[:, 0]-(x[anchor, 0]+p)) <= 1500)
        actual = np.any(abs(chosen[:, 0]-x[ids[row, 1], 0]) <= 1500)
        cases.append((row, tag, pred, actual, len(chosen)))
        cues.append(chosen)
    print("offset neither early-only expected-only both", offset, *categories)
    return np.array(cases, int), np.vstack(cues)


def match(peaks, table, cues, original, tol):
    survival = m.survives(peaks, original.reshape(-1, 2), tol).reshape(-1, 8)
    heard = np.logical_or.reduceat(m.survives(peaks, cues, tol), np.r_[0, np.cumsum(table[:-1, 4])])
    missing = ~survival[:, 6]
    inside = missing & survival[:, 5] & survival[:, 7]
    intact = inside & survival[:, :5].all(axis=1)
    return np.column_stack((missing, inside, intact, intact & heard))


def compare(arms, values, excluded):
    early = (arms == 1) & ~excluded
    expected = (arms == 2) & ~excluded
    use = early.any(1) & expected.any(1)
    n = int(use.sum())
    if not n:
        return np.r_[0, np.full(9, np.nan)]

    def rate(flag):
        return (values[use]*flag[use, :, None]).sum(axis=1)/flag[use].sum(1)[:, None]

    a, b = rate(expected), rate(early)
    diff = a-b
    return np.r_[n, a[:, 3].mean(), b[:, 3].mean(), diff.mean(0),
                 (diff[:, 3] > 0).mean(), (diff[:, 3] < 0).mean()]


def one(bp, reader, data, date, pins):
    with redirect_stdout(StringIO()):
        x, starts, ok, files = m.h.load(reader, data, date)
        ids = m.targets(bp, x, starts, ok, files)
    assert len(ids) == dict(zip(bp.HELD_OUT, (4895, 4462, 6498)))[date]
    h, p, pool = prepare(bp, x, files, ids)
    print(date, "targets", len(ids), flush=True)
    locked = [classify(x, starts, ok, files, ids, pool, p, step) for step in m.OFFSETS]
    arms = np.zeros((len(ids), 4), dtype=int)
    pred = np.zeros_like(arms, dtype=bool)
    actual = pred.copy()
    values = np.zeros((len(ids), 4, 5), dtype=bool)
    for j, (table, cues) in enumerate(locked):
        name = f"mix/{date}-{m.OFFSETS[j]}.npy"
        path = data/"S08K"/name
        assert sha256(path.read_bytes()).hexdigest() == pins[name]
        peaks = np.load(path, allow_pickle=False).astype(np.int64)
        row = table[:, 0]
        assert len(np.unique(row)) == len(row)
        arms[row, j], pred[row, j], actual[row, j] = table[:, 1:4].T
        raw = x[h[row]]
        values[row, j, :4] = match(peaks, table, cues, raw, 100)
        values[row, j, 4] = match(peaks, table, cues, raw, 200)[:, 3]
    ignore = np.zeros_like(pred)
    masks = [ignore, pred, actual]+[np.broadcast_to(np.arange(4) == j, arms.shape) for j in range(4)]
    return np.array([compare(arms, values, mask) for mask in masks])


def run(reader, data):
    bp = m.h.source(reader)
    pin = reader.with_name("beat-pace-mix.sha256")
    assert sha256(pin.read_bytes()).hexdigest() == m.PINS
    pins = dict(x.split()[::-1] for x in pin.read_text().splitlines())
    results = np.array([one(bp, reader, data, day, pins) for day in bp.HELD_OUT])
    print("date paired expected earlier diff: miss flanks intact full loose positive negative")
    for day, row in zip(bp.HELD_OUT, results[:, 0, :]):
        print(day, int(row[0]), *np.round(row[1:], 8))
    print("equal date", *np.round(results[:, 0, 1:].mean(0), 8))
    print("remove: paired n by date, full difference by date and mean")
    for tag, block in zip(("near-projected", "near-actual", *m.OFFSETS), results.transpose(1, 0, 2)[1:]):
        print(tag, *block[:, 0].astype(int), *np.round(block[:, 6], 8), round(block[:, 6].mean(), 8))
    ok = [np.all(results[:, 0, 0] >= 100), np.all(results[:, 0, 6] > 0),
          results[:, 0, 6].mean() >= .01, results[:, 0, 3].mean() > 0, np.all(results[:, 3:, 0] >= 30),
          np.all(results[:, 3:, 6].mean(0) > 0)]
    print("coverage sign size loss deletion-n deletion-sign", *ok, "pass", all(ok))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
