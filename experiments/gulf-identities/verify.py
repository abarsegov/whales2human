"""Validate the published partitions without using the search or its loss tables."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import json
import math
import runpy
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
p = runpy.run_path(str(HERE / "joint.py"))["parent"](sys.argv[1])
data = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8-sig"))
tracks, files, runs, graph, _ = p.load()
rows = [r for r in p.moments(tracks, files, runs)
        if any(y in graph[x] for x, y in combinations(r.earlier, 2))]
assert len(rows) == 257
# Refit by normal equations on the parent's rows, without its regression routine.
counts = Counter(r.b for r in rows)
design = []
for r in rows:
    old = list(r.earlier.values())
    old.pop(min(range(len(old)), key=lambda j: abs(old[j] - r.x[2])))
    design.append(r.x + [sum(old) / len(old)])
X = np.array(design)
y = np.array([r.y for r in rows])
W = np.array([1 / counts[r.b] for r in rows])
coefs = {}
for day in set(r.group for r in rows):
    train = [r.group != day for r in rows]
    def fit(A):
        xtw = A[train].T * W[train]
        return np.linalg.solve(xtw @ A[train], xtw @ y[train])
    coefs[day] = fit(X[:, :-1]), fit(X)
assert len(coefs) == 5
assert set(data) == {"all", "long"}
for label, panel in sorted(data.items()):
    seen, forecasts, joined, nclasses, maximum = set(), set(), 0, 0, 0
    maxdiff = 0.0
    for result in panel:
        site = result["site"]
        selected = {i: r for i, r in enumerate(rows)
                    if r.b[0] == site and tracks[r.b].file == result["file"]
                    and (label == "all" or r.long_gap)}
        assert selected and forecasts.isdisjoint(selected)
        forecasts.update(selected)
        ids = set()
        for r in selected.values():
            assert p.date(r.group) == result["run"]
            ids.add(r.b)
            ids.update(r.earlier)
        assert len(ids) == result["nodes"]
        assert sum(b in graph[a] for a,b in combinations(ids,2)) == result["edges"]
        owner = {}
        for group in result["classes"]:
            assert len(group) >= 2
            nclasses += 1
            maximum = max(maximum, len(group))
            for index in group:
                k = site, index
                assert k in ids and k not in owner
                owner[k] = (site, group[0])
        for k in ids:
            owner.setdefault(k, k)
        for a,b in combinations(ids,2):
            assert owner[a] != owner[b] or b not in graph[a]
        loss = defaultdict(list)
        for r in selected.values():
            cue = [v for a,v in r.earlier.items() if owner[a] != owner[r.b]]
            assert cue
            joined += int(len(cue) < len(r.earlier))
            base, extra = coefs[r.group]
            err0 = (r.y - np.dot(base,r.x)) ** 2
            err1 = (r.y - np.dot(extra,r.x + [sum(cue) / len(cue)])) ** 2
            loss[r.b].append([err0,err1])
        assert seen.isdisjoint(loss) and len(loss) == result["targets"]
        seen.update(loss)
        values = np.sum([np.mean(t, axis=0) for t in loss.values()], axis=0)
        for value, key in zip(values, ("base","joint")):
            maxdiff = max(maxdiff, abs(value - result[key]))
            assert math.isclose(value, result[key], rel_tol=0, abs_tol=1e-10)
        assert result["joint"] <= result["upper"] <= result["separate"] + 1e-10
    assert forecasts == {i for i, r in enumerate(rows) if label == "all" or r.long_gap}
    print(label, "verified", len(forecasts), "forecasts,", len(seen), "targets,",
          nclasses, "linked groups, max size", maximum, "changed cues at", joined,
          "moments, maximum file loss discrepancy below 1e-10")
