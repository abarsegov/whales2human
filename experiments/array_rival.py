"""74494b68. python -I array_rival.py vertical_line.py vertical_line_updated.py data"""
from collections import Counter, defaultdict
from hashlib import sha256
import importlib.util
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import array_witness as aw
from witness_update import UPDATE


def inputs(code, updated, data):
    assert sha256(updated.read_bytes()).hexdigest() == UPDATE
    spec = importlib.util.spec_from_file_location("revised_vertical", updated)
    v = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    _, rows = aw.extract(code, data, False)
    assert len(rows) == 28790 and v.LATE == 1080
    rows = rows[rows[:, v.T] < v.LATE]
    assert len(rows) == 17437 and np.all(np.diff(rows[:, v.T]) > 0)
    return v, rows


def replay(v, rows):
    # IDs are insertion ordered. Append decisions before updating the fitted delays.
    paths = defaultdict(list)
    states = {}
    records = []
    for i, row in enumerate(rows):
        if min(abs(row[v.R4]), abs(row[v.R5])) < .7 or max(abs(row[v.D4]), abs(row[v.D5])) >= 18:
            continue
        x = row[[v.D5, v.D4]]
        choices = []
        for key, loc in list(states.items()):
            prev = paths[key][-1]
            wait = row[v.T]-rows[prev, v.T]
            if wait > 25:
                del states[key]
                continue
            error = max(abs(x-loc))
            if hasattr(v, "SAME"):
                if error < v.SAME:
                    choices.append((-rows[prev, v.T], key, prev))
            elif error/(.35+.03*wait) < 1:
                choices.append((error/(.35+.03*wait), key, prev))
        choices.sort()
        if choices:
            _, key, prev = choices[0]
            if len(choices) >= 2:
                _, other, rival = choices[1]
                records.append((i, prev, rival, key, other))
            states[key] = .6*states[key]+.4*x
        else:
            key = len(paths)
            states[key] = x
        paths[key].append(i)
    return dict(paths), records


def select(v, rows):
    paths, options = replay(v, rows)
    ref = v.sources(rows)
    actual = {tuple(rows[q, v.T]) for q in paths.values() if len(q) >= 25}
    assert len(actual) == len(ref) and actual == {tuple(c[:, v.T]) for c in ref}
    kept = {k for k, q in paths.items() if len(q) >= 25 and np.median(rows[q, v.D5]) > -10}
    assert len(kept) == (38 if hasattr(v, 'SAME') else 63)
    alt = rows.copy()
    alt[:, [v.D1, v.R1]] = rows[np.random.default_rng(1).permutation(len(rows))][:, [v.D1, v.R1]]
    assert replay(v, alt) == (paths, options)
    counts = Counter(all_assignments=sum(len(p)-1 for p in paths.values()), two_or_more=len(options),
                     kept_assignments=sum(len(paths[k])-1 for k in kept))
    ids = []
    for y, a, b, k, j in options:
        if k not in kept:
            continue
        counts["chosen_retained"] += 1
        if not rows[y, v.FILE] == rows[a, v.FILE] == rows[b, v.FILE]:
            continue
        counts["in_file"] += 1
        dt = [round((rows[y, v.T]-rows[x, v.T])*48000) for x in (a, b)]
        if not all(19200 <= t <= 240000 for t in dt):
            continue
        counts["in_range"] += 1
        ids.append((y, a, b, int(j in kept)))
    print("source membership and scramble verified", dict(counts))
    return np.array(ids, dtype=int).reshape(-1, 4)


def summarize(v, rows, idx, label, detail=False):
    y, a, b = idx[:, :3].T
    t = np.rint(rows[:, v.D1]*48).astype(int)
    err = np.column_stack((abs(t[y]-t[a]), abs(t[y]-t[b])))
    hit = err <= 48
    result = hit[:, 0].astype(int)-hit[:, 1]
    wins, losses = (result == 1).sum(), (result == -1).sum()
    minutes = rows[y, v.FILE].astype(int)
    by = [sum(result[minutes == f]) for f in sorted(set(minutes[result != 0]))]
    print(label, "n hits chosen rival decisive W L minutes", len(y), *hit.sum(0), wins, losses, len(by))
    if len(y):
        print("median errors ms", *np.round(np.median(err, axis=0)/48, 5),
              "chosen most recent", sum(a > b), "both neither", sum(hit.all(1)), sum(~hit.any(1)))
    if detail:
        for f in sorted(set(minutes)):
            m = minutes == f
            print("minute n W L", f, sum(m), sum(result[m] == 1), sum(result[m] == -1))
    lead = int(wins-losses)
    minimum = min((lead-x for x in by), default=0)
    print("lead minimum after omitting a decisive minute", minimum)
    return [len(y) >= 30, wins+losses >= 15, len(by) >= 5,
            wins+losses > 0 and wins >= .7*(wins+losses), minimum > 0], lead


def main(code, updated, data):
    v, rows = inputs(code, updated, data)
    evaluate(v, rows, select(v, rows))


def evaluate(v, rows, ix):
    quality = abs(rows[ix[:, :3], v.R1])
    print("pass .70 target, chosen, rival separately", *(quality >= .70).sum(0))
    used = ix[(quality >= .70).all(1)]
    ok, _ = summarize(v, rows, used, "primary", True)
    diff = np.rint(abs(rows[used[:, 1], v.D1]-rows[used[:, 2], v.D1])*48)
    _, lead = summarize(v, rows, used[diff > 96], "over 2 ms")
    _, retained = summarize(v, rows, used[used[:, 3] == 1], "both retained")
    summarize(v, rows, ix[(quality >= .85).all(1)], "strict")
    checks = ok+[lead > 0, retained > 0]
    print("n decisive minutes share drop separated retained", *checks, "pass", all(checks))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
