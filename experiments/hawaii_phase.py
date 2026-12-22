"""5a97df01. python -I hawaii_phase.py PATH_TO_UPSTREAM_EXPERIMENTS [--procs 2]"""
import argparse
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
import multiprocessing
from pathlib import Path
import sys

import numpy as np

PINS = {"beat_pace.py": "363c023e7faef3ca5395d737f7b236d013075a0435b137c66e42f0040afcb9a2",
        "beat_trains.py": "bc57998a463701a446fa34026fef8e008aa1c4bd04840184a82e770cb4322227",
        "beat-pace-trains.txt": "50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398"}
MOVES = tuple(j for j in range(-60, 61) if 12 <= abs(j))


def source(root):
    for name, digest in PINS.items():
        assert sha256((root/name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == digest
    sys.path.insert(0, str(root.resolve()))
    import beat_trains as bt
    import beat_pace as bp
    assert bp.LAGS == 6 and bp.BIN*bp.WINDOW == 60
    return bp, bt.read()


def centered(phase):
    q = np.column_stack((np.cos(phase), np.sin(phase)))
    return q-q.mean(axis=0)


def align(x1, e1, x2, e2, unit):
    v1, v2 = x1.T @ e1, x2.T @ e2
    g1, g2 = x1.T @ x1, x2.T @ x2
    return 2*(v1 @ v2)/unit**2, np.sum(g1*g2)/unit**4


def synthetic():
    p = np.arange(16)*2*np.pi/16
    a = centered(p)
    b = centered(p+.37)
    n, d = align(a, a[:, 0], b, b[:, 0], 2.)
    assert np.isclose(n/d, 4.)
    assert np.allclose(align(a, a[:, 0], b, -b[:, 0], 2.), (-n, d))
    assert np.allclose(align(centered(p+.9), a[:, 0], centered(p+.37+.9), b[:, 0], 2.), (n, d))
    assert np.isclose(align(a, a[:, 0], b, b[:, 1], 2.)[0], 0, atol=1e-12)


def whole(X, e, k, u, memory):
    p = X @ X.T
    lag = np.abs(k[:, None]-k[None, :])
    expected = np.sum(p*np.where(lag <= 6, memory[np.minimum(lag, 6)], 0.))
    return 2*(e@p@e-expected)/u**2, np.sum(p*p)/u**4


def unitize(bp, tracks, include_all=False):
    memory = bp.memory(tracks)
    bounds = {}
    for B in tracks:
        for w, k, e, u in B.windows:
            j = np.searchsorted(B.t, 60*w+30)
            bounds[B.name, w] = (j, B.t[k[:, None]+np.array([-1, 0, 1])])

    @lru_cache(maxsize=None)
    def echo(A, B):
        return bp.copy(A, B)

    def measure(move):
        score = []
        full = {}
        keys = []
        s = move*bp.BIN
        for A, B in bp.pairs(tracks, move):
            if not B.windows:
                continue
            for w, k, e, u in B.windows:
                j, times = bounds[B.name, w]
                if A.t[0]+s > times[-1, 1] or A.t[-1]+s < times[0, 1]:
                    continue
                if bp.gap(A, B, w*bp.WINDOW, bp.WINDOW, move) < bp.APART:
                    continue
                q = A.phase(times[:, 1]-s)
                valid = np.isfinite(q)
                if valid.sum() < bp.ENOUGH:
                    continue
                valid &= (A.nearest(times-s) > bp.COINCIDE).all(axis=1)
                if valid.sum() < bp.ENOUGH or echo(A, B):
                    continue
                ident = A.name, B.name, w
                if not move or include_all:
                    raw = whole(centered(q[valid]), e[valid], k[valid], u, memory)
                if not move:
                    full[ident] = (int(valid.sum()), *raw)
                left, right = valid & (k < j-3), valid & (k >= j+3)
                kept = left.sum() >= 6 and right.sum() >= 6
                if kept:
                    assert min(k[right])-max(k[left]) > 6
                    n, d = align(centered(q[left]), e[left], centered(q[right]), e[right], u)
                elif not include_all:
                    continue
                else:
                    n, d = 0., 0.
                if include_all:
                    ids = np.flatnonzero(valid)
                    half = len(ids)//2
                    a, b = ids[:half-3], ids[half+3:]
                    assert min(len(a), len(b)) >= 4 and k[b[0]]-k[a[-1]] > 6
                    z, r = align(centered(q[a]), e[a], centered(q[b]), e[b], u)
                    span = 0. if move else np.median(times[b, 1])-np.median(times[a, 1])
                    score.append((z, r, *raw, n, d, raw[0]*kept, raw[1]*kept, z*kept, r*kept, kept, span))
                else:
                    if move:
                        raw = whole(centered(q[valid]), e[valid], k[valid], u, memory)
                    score.append((n, d, *raw))
                if not move:
                    keys.append(ident)
        terms = np.array(score).reshape(-1, 12 if include_all else 4)
        if move:
            return terms.sum(0), len(terms)
        original = {}
        for A, B in bp.pairs(tracks, 0):
            for z in bp.beat_terms(A, B, memory, 0):
                if not echo(A, B):
                    original[A.name, B.name, z[-1]] = (z[3], 2*(z[0]-z[1]), z[2])
        assert original.keys() == full.keys()
        assert all(np.allclose(original[i], full[i], rtol=1e-9, atol=1e-10) for i in original)
        return terms, keys, np.array(list(full.values())).sum(0), len(full)
    return measure


def calculate(job):
    directory, tracks, date, *expanded = job
    # Import the verified code by path inside each spawned process on Windows.
    sys.path.insert(0, str(directory))
    import beat_pace as pace
    calculate_move = unitize(pace, tracks, *expanded)
    values = calculate_move(0)
    print("matched source rows", date, values[-1], flush=True)
    shifted = []
    for m in MOVES:
        shifted.append(calculate_move(m))
        if len(shifted) in (25, 50, 75, 98):
            print(date, "completed shifts", len(shifted), flush=True)
    return date, values, np.stack([v for v, _ in shifted]), [k for _, k in shifted]

def readout(names, real, controls, dates):
    actual = sum(real[i].sum(0) for i in dates)
    grid = np.zeros((1, 4))
    for i in dates:
        grid = (grid[:, None, :]+controls[i][None, :, :]).reshape(-1, 4)
    assert actual[1] > 0 and actual[3] > 0 and (grid[:, [1, 3]] > 0).all()
    measured = actual[0]/actual[1]
    moved = grid[:, 0]/grid[:, 1]
    diff = measured-moved.mean()
    tail = (moved >= measured).mean()
    within = actual[2]/actual[3]
    ref = (grid[:, 2]/grid[:, 3]).mean()
    print("+".join(names[i] for i in dates), len(moved),
          *np.round([measured, moved.mean(), moved.std(), diff, tail, within, ref, within-ref], 7))
    return measured, moved.mean(), diff, tail


def describe(name, terms):
    weights = terms[:, 1]
    print(name, len(terms), "positive, effective, largest weight",
          *np.round([(terms[:, 0] > 0).mean(), weights.sum()**2/(weights@weights),
                     max(weights)/weights.sum()], 6))


def run(root, procs):
    synthetic()
    bp, data = source(root)
    dates = list(bp.HELD_OUT)
    jobs = [(root.resolve(), data[date], date) for date in dates]
    print("synthetic checks passed, tracks", *map(len, data.values()), flush=True)
    if procs > 1:
        with multiprocessing.get_context("spawn").Pool(min(procs, len(dates))) as pool:
            result = pool.map(calculate, jobs)
    else:
        result = [calculate(job) for job in jobs]
    terms, labels, controls = [], [], []
    full = np.zeros(3)
    pairs = 0
    for day, (a, keys, parent, n), null, counts in result:
        print(day, "input pair-minutes, valid changes", n, int(parent[0]),
              "shifted retained range", min(counts), max(counts))
        full += parent
        pairs += n
        terms.append(a)
        controls.append(null)
        labels.extend((day, *key) for key in keys)
        if not len(a):
            print("no eligible rows", day)
            return
        describe(day, a)
    print("source reproduced", pairs, full[1]/full[2])
    assert pairs == 2189 and round(full[1]/full[2], 4) == 9.1166
    joined = np.concatenate(terms)
    describe("pooled", joined)
    print("date(s), combinations, observed control sd excess upper-fraction whole control whole-excess")
    group = list(range(3))
    measured, ref, gap, tail = readout(dates, terms, controls, group)
    single = [readout(dates, terms, controls, [i])[2] for i in group]
    omit = [readout(dates, terms, controls, d)[2] for d in combinations(group, 2)]
    top = np.argmax(joined[:, 0]-ref*joined[:, 1])
    keep = np.delete(joined, top, axis=0).sum(0)
    left = keep[0]/keep[1]-ref
    print("largest N-refD: date A B zero-based-minute, excess after deletion", *labels[top], round(left, 7))
    checks = [min(map(len, terms)) >= 50, measured > 0, sum(v > 0 for v in single) >= 2,
              tail <= .025, min(omit) > 0, left > 0]
    print("support positive dates upper omission influence", *checks, "pass", all(checks))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("--procs", type=int, default=1)
    args = p.parse_args()
    run(args.source, args.procs)
