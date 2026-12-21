"""Exchange the preceding other-click templates within each file. No fixed point for the main rival."""
from collections import Counter
from itertools import permutations
from math import prod
from pathlib import Path
import hashlib
import runpy
import sys

import numpy as np


def module(name):
    return runpy.run_path(str(Path(__file__).with_name(name)))


a = module("continuation_sound.py")


def lag_score(target, ref):
    # Independent lag-by-lag comparison for the measured vectors.
    y = target[1][15:-15]
    y = y / np.linalg.norm(y)
    return max(abs(float(np.dot(y, ref[1][i:i+90]))) / np.linalg.norm(ref[1][i:i+90])
               for i in range(31))


def sample(sheet, chosen, data):
    targets, earlier, wearer, lines = [], [], [], []
    for cue, k, w in chosen:
        t = cue["times"][k+1]
        if any(abs(c - t) * 100 <= 1 for r in sheet["rows"] for j, c in enumerate(r["times"])
               if (r["line"], j) != (cue["line"], k+1)):
            continue
        for obj, time in zip([targets, earlier, wearer], [t, cue["times"][k], w["first"]]):
            meas = a["measure"](data, time)
            assert a["strong"](meas)
            obj.append(meas)
        lines.append(cue["line"])
    return targets, earlier, wearer, lines


def scores(name, targets, earlier, wearer, lines):
    n = len(lines)
    c = np.array([[a["corr"](t, r) for r in earlier] for t in targets])
    w = np.array([a["corr"](t, r) for t, r in zip(targets, wearer)])
    for j in range(n):
        assert abs(lag_score(targets[j], earlier[j]) - c[j, j]) < 1e-12
        assert abs(lag_score(targets[j], wearer[j]) - w[j]) < 1e-12
    ok = (c >= .60) & (c - w[:, None] >= .10)
    diag = np.diag(ok)
    comp = (w >= .60) & (w - np.diag(c) >= .10)
    actual = int(diag.sum())
    fixed = int((ok.min(1) == ok.max(1)).sum())
    all_counts, replaced = Counter(), Counter()
    for perm in permutations(range(n)):
        count = int(ok[np.arange(n), perm].sum())
        all_counts[count] += 1
        if all(j != v for j, v in enumerate(perm)):
            replaced[count] += 1
    alt = (int(ok.sum()) - actual)/(n-1)
    advantage = np.diag(c) - (c.sum(axis=1) - np.diag(c))/(n-1)
    assert abs(mean(all_counts) - ok.sum()/n) < 1e-10
    assert abs(mean(replaced) - alt) < 1e-10
    print("clip", name, "eligible", n, "other", actual, "wearer", comp.sum(),
          "unchanged", fixed, "mean swapped", round(alt, 5), "delta r", round(advantage.mean(), 6))
    print("lines failing threshold", [k for k, v in zip(lines, diag) if not v],
          "no advantage", [k for k, v in zip(lines, advantage) if v <= 0])
    return n, actual, fixed, float(advantage.sum()), all_counts, replaced


def mean(counts):
    return sum(v*f for v, f in counts.items())/sum(counts.values())


def combine(distributions):
    out = Counter({0: 1})
    for d in distributions:
        previous, out = out, Counter()
        for u, v in previous.items():
            for x, y in d.items():
                out[u+x] += v*y
    assert sum(out.values()) == prod(sum(d.values()) for d in distributions)
    return out


def show(label, entries):
    n, actual, fixed, diff, full, deranged = zip(*entries)
    counts = combine(deranged)
    print(label, "actual", sum(actual), "of", sum(n), "invariant", sum(fixed),
          "mean all, swapped", round(mean(combine(full)), 5), round(mean(counts), 5),
          "avg delta r", round(sum(diff)/sum(n), 6), "range", min(counts), max(counts),
          "at least actual", sum(f for v,f in counts.items() if v >= sum(actual)),
          "of", sum(counts.values()))


if __name__ == "__main__":
    source, root, manifest = map(Path, sys.argv[1:])
    assert hashlib.sha256(manifest.read_bytes()).hexdigest() == (
        "79b905ad4ea01a7eb9f2bc1d3777592b3ef12242848f2f08089458058c8f8a86")
    hashes = {s.split()[1]: s.split()[0] for s in manifest.read_text().splitlines() if s}
    info, cases = module("continuation_targets.py")["targets"](source, root)
    results = {}
    for name in sorted({event[0] for event in cases}):
        selected = [(r, k, w) for stem, r, k, w in cases if stem == name]
        results[name] = scores(name, *sample(info[name], selected, a["load"](root, name, hashes)))
    assert sum(v[0] for v in results.values()) == 20
    assert sum(v[1] for v in results.values()) == 17
    show("overall", list(results.values()))
    for day in ("sw140", "sw143"):
        d = {k:v for k,v in results.items() if k.startswith(day)}
        show(day, list(d.values()))
        for k in d:
            show("omit "+k, [v for stem, v in d.items() if stem != k])
