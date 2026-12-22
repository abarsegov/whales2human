"""26d5b4ac. python -I hawaii_masking.py beat_pace.py DATA_DIR"""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hawaii_overdue as h

OFFSETS = (13, 17, 21, 25)
PINS = "3164db640e199b0efc908dc7a91e7d00cf40be5edc0081be700e0ebbc72fb89a"


def targets(bp, x, starts, ok, files):
    paths, lookup, _ = h.tracker(bp, x, verify=True)
    t = x[:, 0]
    examples = []
    for i, (k, z) in lookup.items():
        chain = paths[k]
        f = files[i]
        if not ok[f] or z+2 >= len(chain) or files[chain[z-5]] != f:
            continue
        g = np.diff(t[chain[z-5:z+1]])
        p = int(sorted(g)[2])
        if min(g) < 25000 or max(g) > 150000 or 5*max(abs(g-p)) > p:
            continue
        if 10*(starts[f]+h.MINUTE-t[i]) < 22*p+h.TICK:
            continue
        a, b = chain[z+1:z+3]
        if 8*p <= 10*(t[a]-t[i]) <= 12*p and 18*p <= 10*(t[b]-t[i]) <= 22*p:
            assert f == files[a] == files[b]
            examples.append((i, a, b))
    ids = np.array(sorted(examples), dtype=int).reshape(-1, 3)
    assert len(np.unique(ids[:, 1])) == len(ids)
    return ids


def exposures(x, ids, starts, ok, files, offset):
    file = files[ids[:, 1]]
    valid = np.zeros(len(ok), bool)
    valid[:-offset] = ok[:-offset] & ok[offset:] & np.all(
        np.lib.stride_tricks.sliding_window_view(np.diff(starts) == h.MINUTE, offset), axis=1)
    take = np.flatnonzero(valid[file])
    b = x[ids[take, 1]]
    shifted = b[:, 0]+h.MINUTE*offset
    right = np.searchsorted(x[:, 0], shifted, side="left")
    left = np.clip(right-1, 0, len(x)-1)
    right = np.clip(right, 0, len(x)-1)
    idx = np.where(abs(x[left, 0]-shifted) <= abs(x[right, 0]-shifted), left, right)
    delta = abs(x[idx, 0]-shifted)
    assert np.all((delta >= 4500) | (files[idx] == file[take]+offset))
    timed = delta < 4500
    use = timed & (abs(x[idx, 1]-b[:, 1]) >= 5000)
    add = x[idx[use]].copy()
    add[:, 0] -= offset*h.MINUTE
    bins = np.searchsorted([600, 1500, 3000], delta[use], side="right")
    print("offset eligible near separated", offset, len(take), sum(timed), sum(use))
    return take[use], add, bins


def survives(peaks, candidates, tol=100):
    # 10 us ticks in time, 0.1 us ticks in delay. Inclusive time and strict delay.
    time, delay = candidates.T
    left = np.searchsorted(peaks[:, 0], time-tol)
    right = np.searchsorted(peaks[:, 0], time+tol, side="right")
    found = np.zeros(len(time), dtype=bool)
    for k in range(int(max(right-left, default=0))):
        at = np.flatnonzero(left+k < right)
        found[at] |= abs(peaks[left[at]+k, 1]-delay[at]) < 10*tol
    return found


def summarize(bin_id, lost, loose, flanks):
    print("bin n lost lost-loose lost-with-flanks-and-added")
    for j in range(4):
        mask = bin_id == j
        print(j, int(mask.sum()), int(lost[mask].sum()), int(loose[mask].sum()), int(flanks[mask].sum()))
    print("paired bin, targets, loss ref difference positive negative, loose difference")
    rows = []
    for j in range(3):
        a, b = bin_id == j, bin_id == 3
        shared = a.any(1) & b.any(1)
        n = int(shared.sum())
        if n == 0:
            print(j, "no shared targets")
            rows.append((0, np.nan, np.nan))
            continue

        def avg(m, values):
            return (m & values).sum(1)[shared]/m.sum(1)[shared]

        x, y = avg(a, lost), avg(b, lost)
        strict = np.mean(x-y)
        alt = np.mean(avg(a, loose)-avg(b, loose))
        print(j, n, *np.round([x.mean(), y.mean(), strict, np.mean(x > y), np.mean(x < y), alt], 7))
        rows.append((n, strict, alt))
    return np.array(rows)


def study(reader, data):
    bp = h.source(reader)
    pin = reader.with_name("beat-pace-mix.sha256")
    assert sha256(pin.read_bytes()).hexdigest() == PINS
    pins = dict(line.split()[::-1] for line in pin.read_text().splitlines())
    summary = []
    for date in bp.HELD_OUT:
        x, starts, ok, files = h.load(reader, data, date)
        ids = targets(bp, x, starts, ok, files)
        print("known regular targets", len(ids))
        frozen = [exposures(x, ids, starts, ok, files, step) for step in OFFSETS]
        bins = np.full((len(ids), 4), -1)
        lost = np.zeros_like(bins, dtype=bool)
        loose, flanks = lost.copy(), lost.copy()
        for col, (which, other, levels) in enumerate(frozen):
            name = f"mix/{date}-{OFFSETS[col]}.npy"
            table = data/"S08K"/name
            assert sha256(table.read_bytes()).hexdigest() == pins[name]
            peaks = np.load(table, allow_pickle=False).astype(np.int64)
            assert peaks.shape[1] == 2 and np.all(np.diff(peaks[:, 0]) >= 0)
            bins[which, col] = levels
            before, target, after = (x[ids[which, j]] for j in range(3))
            absent = ~survives(peaks, target)
            lost[which, col] = absent
            loose[which, col] = ~survives(peaks, target, 200)
            flanks[which, col] = absent & survives(peaks, before) & survives(peaks, after) & survives(peaks, other)
        assert not np.any(loose & ~lost)
        summary.append(summarize(bins, lost, loose, flanks))
    out = np.stack(summary)
    control = np.all(out[:, 0, 0] >= 50) and np.all(out[:, 0, 1] >= .1)
    print("positive control", control)
    for j, name in ((1, "primary"), (2, "residual")):
        n, delta, alt = out[:, j, :].T
        checks = [control, min(n) >= 50, np.all(delta > 0), delta.mean() >= .05, alt.mean() > 0]
        print(name, "equal-date strict loose", *np.round([delta.mean(), alt.mean()], 8))
        print("control coverage sign size loose", *checks, "pass", all(checks))


if __name__ == "__main__":
    study(*map(Path, sys.argv[1:]))
