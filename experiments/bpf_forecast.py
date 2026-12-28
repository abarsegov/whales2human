"""BPF-02. Freeze the forecasts before loading the offline track references."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from bpf_audio import FS, GRID, load, roster, save
from bpf_verify import links
from drc_verify import calculate

predict = run_path(str(ROOT/"depth-refresh/score.py"))["predict"]
MODELS = ("F", "projected", "H", "M")


def overlaps(first, second, limit):
    left = {s for s in first if s < limit}
    right = {s for s in second if s < limit}
    return len(left & right), max(len(left), len(right))


def match(a, b, limit):
    candidates = []
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            n, m = overlaps(x, y, limit)
            if n >= 30 and 5*n >= 3*m:
                candidates.append((i, j))
    first, second = Counter(i for i, _ in candidates), Counter(j for _, j in candidates)
    selected = {i: j for i, j in candidates if first[i] == second[j] == 1}
    assert selected == links(a, b, limit)
    assert len(set(selected.values())) == len(selected)
    return selected, {i for i, j in candidates if i not in selected}


def edges(snapshot):
    group = [[] for _ in snapshot["tracks"]]
    for a, b in snapshot["graph"]:
        assert a > b
        if "v" in snapshot["tracks"][a]:
            group[b].append(a)
        if "v" in snapshot["tracks"][b]:
            group[a].append(b)
    return [sorted(g) for g in group]


def row(track, neighbours, subset):
    a = [neighbours[j] for j in subset]
    w = np.mean([x["v"] for x in a])
    z = np.mean([x["depth"] for x in a])
    return dict(last_rate=f"{track['v']:.4f}", depth_m=f"{500*(track['depth']/500):.1f}",
                neighbours_rate=f"{w:.4f}", neighbours_depth_m=f"{500*(z/500):.1f}")


def models(now, past):
    p = predict(now, past, 120)
    assert (p["F"], p["projected"]) == calculate(now, past)
    return [str(p[k]) for k in MODELS]


def opportunities(folder):
    stages = Counter()
    forecasts = []
    for name in roster():
        snapshots = {t: load(folder, name, t) for t in GRID}
        for t in GRID[2:]:
            previous, current = snapshots[t-120], snapshots[t]
            a, b = previous["tracks"], current["tracks"]
            mapping, ambiguous = match([x["ids"] for x in a], [x["ids"] for x in b], (t-126)*FS)
            prior, fresh = edges(previous), edges(current)
            stages["slots"] += 1
            stages["previous tracks"] += len(a)
            stages["current tracks"] += len(b)
            stages["ambiguous older"] += len(ambiguous)
            stages["linked"] += len(mapping)
            emitted = 0
            for i, j in sorted(mapping.items()):
                if "v" not in a[i] or "v" not in b[j]:
                    continue
                stages["both last rates"] += 1
                if "previous" not in b[j]:
                    continue
                stages["preceding rate"] += 1
                if not prior[i]:
                    continue
                stages["older neighbour"] += 1
                if not fresh[j]:
                    continue
                stages["both neighbour sets"] += 1
                same = len(prior[i]) == len(fresh[j]) == 1 and mapping.get(prior[i][0]) == fresh[j][0]
                stages["one same neighbour"] += int(same)
                old = row(a[i], a, prior[i])
                now = dict(row(b[j], b, fresh[j]), rate_before=f"{b[j]['previous']:.4f}")
                forecasts.append(dict(name=name, second=t, earlier=i, focal=j, single=same,
                                      old_set=prior[i], new_set=fresh[j], prior=old, current=now,
                                      range_m=b[j]["distance"], predictions=models(now, old)))
                emitted += 1
            stages["slots with forecasts"] += int(emitted > 0)
    keys = [(r["name"], r["second"], r["focal"]) for r in forecasts]
    assert len(set(keys)) == len(keys) == stages["both neighbour sets"]
    assert stages["slots"] == 153
    return stages, forecasts


def seal(folder, path):
    stages, forecasts = opportunities(folder)
    for label, n in stages.items():
        print(label, n)
    print("Files and dates", len({r["name"] for r in forecasts}),
          len({r["name"].split(".")[1][:8] for r in forecasts}))
    print("By nominal time", sorted(Counter(r["second"] for r in forecasts).items()))
    save(path, forecasts)
    assert json.loads(path.read_bytes()) == forecasts
    print("Sealed forecast SHA256", sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    seal(sys.argv[1], Path(sys.argv[2]))
