"""Bounds for counting peaks after an already supplied onset."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import early_sound as e


def bounds(item, result, levels, annotations):
    key, marks, t = item
    _, peaks, times = result[key]
    x = levels[key]
    c = e.classify(item, result, annotations)
    if not c["visible"]:
        return None
    live = [k for k in peaks if marks[0]-500*e.MS <= k and times[k] <= t]
    target = [e.within(live, mark)[0] for mark in marks]
    assert sorted(target) == target and len(set(target)) == len(marks)
    extra = sorted(set(live)-set(target))
    post = [k for k in extra if k > target[0]]
    tail = [k for k in post if k-target[0] > 30*e.MS]
    has_other_mark = any(e.within(annotations[key], k) for k in post)
    weak = min(x[k] for k in target)
    high = max((x[k] for k in post), default=0)
    pre_high = max((x[k] for k in extra), default=0)
    for candidates, limit in ((live, pre_high), ([k for k in live if k >= target[0]], high)):
        assert ([k for k in candidates if x[k] >= weak] == target) == (weak > limit)
    return (len(post), len(tail), has_other_mark, high+1, weak, pre_high+1)


def counts(rows):
    z = [r for r in rows if r is not None]
    clean = sum(r[0] == 0 for r in z)
    near = sum(r[0] > 0 and r[1] == 0 for r in z)
    later = sum(r[1] > 0 for r in z)
    assert clean+near+later == len(z)
    return [len(rows), len(z), clean, near, later, sum(r[2] for r in z),
            sum(r[3] <= r[4] for r in z), sum(r[5] <= r[4] for r in z)]


def success(records, cut):
    return sum(r is not None and r[3] <= cut <= r[4] for r in records)


def threshold(train):
    diff = np.zeros(65537, dtype=int)
    for r in train:
        if r is not None and r[3] <= r[4]:
            diff[r[3]] += 1
            diff[r[4]+1] -= 1
    score = np.cumsum(diff)[1:65536]
    cut = 1+int(np.argmax(score))
    assert success(train, cut) == max(score)
    return cut


def run(info, phase):
    api, parent, may, paths, dates, annotations = info
    primary, compare = e.windows(parent, may)
    result, levels = {}, {}
    for key, path in paths.items():
        result[key] = e.grid(path, phase, api["detected"])
        x = e.sf.read(str(path), dtype="int32")[0]//65536
        levels[key] = {k: abs(int(x[k])-int(x[k-1])) for k in result[key][1]}
    peaks = sum(len(z[1]) for z in result.values())
    assert peaks == (23880 if phase == 0 else 23926)
    print("phase", phase//e.MS, "peaks", peaks)
    print("n visible clean nearonly later othermark post-bound full-bound")
    for name, cases, expected in [("cue", primary, 117), ("comparison", compare, 263)]:
        groups = defaultdict(list)
        rows = []
        for item in cases:
            row = bounds(item, result, levels, annotations)
            rows.append(row)
            groups[dates[item[0]]].append(row)
        assert counts(rows)[1] == expected
        print(name, "all", *counts(rows), "different sheet/onset keys",
              len({(k, marks[0]) for k, marks, _ in cases}))
        for day, test in sorted(groups.items()):
            print(name, day, *counts(test))
            if name == "cue":
                train = [r for date, values in groups.items() if day != date for r in values]
                cut = threshold(train)
                print("transfer to", day, "cut train_hits test_hits", cut,
                      success(train, cut), success(test, cut))


if __name__ == "__main__":
    score, manifest, script, *paths = map(Path, sys.argv[1:])
    root = paths[0] if len(paths) == 1 else e.ea.Source(*paths)
    info = e.inventory(script, root, score, manifest)
    for phase in (0, 5*e.MS):
        run(info, phase)
