"""HE-03. python -I pace_interference.py PATH_TO_1415_EXPERIMENTS"""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pace_persistence as pp
from pace_eligibility import he, bp, train


def extract(t, d):
    z = np.zeros(len(t))
    runs = he.ac.runs(np.column_stack((t, z, d, z)))
    lookup = defaultdict(list)
    starts = he.first(he.codas(he.runs(t, d), d))
    for r in runs:
        if len(r) >= 4:
            lookup[t[r[0]]].append(np.asarray(r))
    result = {}
    for a, b, med in starts:
        found = [r for r in lookup[a] if t[r[-1]] == b and np.median(d[r]) == med]
        assert len(found) == 1 and a not in result
        result[a] = found[0]
    return result


def measure(t, d, idx, moment, labels=None):
    B = train(t, d, idx)
    start = moment.t0+moment.duration+1.
    regular = int(np.isfinite(he.pace(B, start, start+15)))
    use = idx[np.r_[True, np.diff(t[idx]) > bp.REPEAT]]
    post = use[(t[use] >= start) & (t[use] <= start+15)]
    if labels is not None:
        post = labels[post]
        assert np.all(post >= 0)
    return regular, set(post)


def compare(moment, full, delete, add_t, add_d, cache):
    t, d, ids = full[moment.name]
    original = ids[moment.first]
    old, old_ids = measure(t, d, original, moment)
    key = moment.name, tuple(delete), tuple(add_t), tuple(add_d)
    if key not in cache:
        keep = np.ones(len(t), bool)
        keep[delete] = False
        assert np.all(t[delete] >= moment.t0)
        times = np.r_[add_t, t[keep]]
        delays = np.r_[add_d, d[keep]]
        raw = np.r_[-np.arange(1, len(add_t)+1), np.flatnonzero(keep)]
        order = np.argsort(times, kind="stable")
        u, v, labels = times[order], delays[order], raw[order]
        if not len(delete):  # Round trip with collisions disabled.
            assert np.array_equal(u[labels >= 0], t) and np.array_equal(v[labels >= 0], d)
        tracks = {labels[idx[0]]: idx for idx in bp.follow(u, v)}
        cache.clear()  # Only repeated suppression settings for this anchor are needed.
        cache[key] = u, v, labels, tracks
    u, v, labels, tracks = cache[key]
    idx = tracks[moment.first]
    assert np.array_equal(labels[idx[u[idx] < moment.t0]], original[t[original] < moment.t0])
    new, new_ids = measure(u, v, idx, moment, labels)
    return np.array([old, new, bool(old_ids), bool(new_ids),
                     len(old_ids-new_ids), len(new_ids-old_ids), len(delete),
                     np.sum(labels[idx] < 0), len(add_t), old_ids != new_ids], int)


def tally(label, rows):
    values = np.array([v for key, v in rows])
    counts = values.sum(axis=0)
    lost = (values[:, :4:2] > values[:, 1:4:2]).sum(axis=0)
    gained = (values[:, :4:2] < values[:, 1:4:2]).sum(axis=0)
    print(label, len(rows), "counts", *counts, "lost flags", *lost, "gained", *gained)
    by_target = defaultdict(list)
    for key, val in rows:
        by_target[key].append(val[:4])
    by_bout = pp.grouped([(key, np.mean(q, axis=0)) for key, q in by_target.items()])
    for name in ["pooled"] + sorted({key[0] for key in by_bout}):
        z = [v for key, v in by_bout.items() if name == "pooled" or key[0] == name]
        m = np.mean(z, axis=0)
        print(" ", name, len(z), "bouts", pp.show(m), "changes", pp.show(m[1::2]-m[::2]))

def main():
    full, design = pp.sample()
    windows = [(r, pp.matches(r, pool)) for r, pool in design]
    assert len(windows) == 17 and sum(len(q) for r, q in windows) == 71
    runs = {name: extract(t, d) for name, (t, d, ids) in full.items()}
    cache, removed, overlap = {}, [], []
    edits = {0: [], 6: [], 30: []}
    for r, neighbors in windows:
        t, d, ids = full[r.name]
        ix = runs[r.name][r.t0]
        assert t[ix[-1]]-r.t0 == r.duration
        result = compare(r, full, ix, np.array([]), np.array([]), cache)
        removed.append((r.key(), result))
        if neighbors:
            overlap.append((r.key(), result))
        for dist, m in neighbors:
            assert r.name == m.name and r.duration == m.duration
            added = m.t0+(t[ix]-r.t0)
            nearby = np.flatnonzero((t >= m.t0) & (t <= added[-1]+.031))
            lag = abs(t[nearby, None]-added).min(axis=1)
            for ms, rows in edits.items():
                deleted = nearby[lag <= ms/1000+1e-10] if ms else np.array([], int)
                result = compare(m, full, deleted, added, d[ix], cache)
                rows.append((r.key(), result))
    print("counts: regular before/after edit, any before/after, lost/gained post clicks,",
          "deleted, additions on B, total inserted, changed post sets")
    print("lost and gained flags: regular then any. Rates: regular old/new, any old/new")
    tally("remove-all", removed)
    tally("remove-matched", overlap)
    for ms, rows in edits.items():
        tally(f"insert-{ms}ms", rows)


if __name__ == "__main__":
    main()
