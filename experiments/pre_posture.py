"""PP-01. Predict posture using an earlier state match. Aggregate results only."""
from contextlib import redirect_stdout
from collections import Counter
from statistics import mean
from typing import NamedTuple
import math
import hashlib
from io import StringIO
from itertools import product
from pathlib import Path
import runpy
import sys

import pre_scalar
import numpy as np
from scipy.io import loadmat

STEP = 0.024


class Inputs:
    def __init__(self, data, more):
        self.data = data
        self.more = more

    def __truediv__(self, name):
        p = self.data / name
        return p if p.is_file() else self.more / Path(name).name


def source(ref):
    p = ref / "experiments/posture-once/replay.py"
    h = hashlib.sha256(p.read_text(encoding="utf8").strip().encode()).hexdigest()
    assert h == "a4b8afe405f792b6ea46289d14f41ff4e765563e4e6815d66452c7795b55d0cf"
    mod = runpy.run_path(str(p))
    mod["test"]()
    return mod


class Obs(NamedTuple):
    mark: object
    q: int
    a: int
    b: int
    r: int
    key: tuple
    later: tuple
    lead: float
    after: float


def replay(reader, root):
    assert pre_scalar.selfcheck()
    with redirect_stdout(StringIO()):
        panel = reader["reconstruct"](root)[0]
    assert sum(map(len, panel.values())) == 31
    means = [reader["average"](s) for s in panel.values()]
    errors = [round(mean(col), 8) for col in zip(*means)][:2]
    assert errors == [.18632034, .17687397]
    n = math.prod(len(reader["largest"](s, "measured")) for s in panel.values())
    assert n == 18
    print("parent 31 pairs, 18 selections", *errors)


def own_at(events, s):
    return {m.line for m in events if m.own and s - 5 <= m.e < s}


def prepare(reader, root):
    files = reader["inputs"](root)
    rows = dict(enumerate(reader["read"](files["csv"]), 2))
    owners = {i for i, r in rows.items() if reader["number"](r["Focal"]) == 1}
    disputed = {i for i, links in reader["coda_pairs"].other("S19A").items() if links & owners}
    bounds = {r["tag"]: (10 * int(r["on_whale_s"]), 10 * int(r["off_whale_s"]))
              for r in reader["read"](reader["EXP"] / "behaviour-labels/deployments.csv")}
    screens = {}
    for tag in reader["TAGS"]:
        raw = loadmat(files[tag], variable_names=["pitch", "roll", "fs"], squeeze_me=True)
        assert raw["fs"] == 10
        events = list(reader["marks"](rows, tag))
        kept, _ = reader["cohort"](events, raw, *bounds[tag])
        screens[tag] = events, kept
    assert sum(len(k) for _, k in screens.values()) == 118
    return files, screens, bounds, disputed


def view(x, p, i, j, own):
    assert i + 50 <= j and j + 50 <= min(len(x), len(p))
    u, e, prev = x[i-300:i].mean(), x[i:i+50].mean(), x[j:j+50].mean()
    return (bool(own), p[j:j+50].mean() < 2, prev > e, u > prev), (u+prev)/2 if own else prev


def collect(reader, root):
    files, screens, bounds, disputed = prepare(reader, root)
    s06 = reader["s06"]
    panels = {shift: {} for shift in (0, -1, 1)}
    for tag, (events, keep) in screens.items():
        d = s06.loadmat(files[tag], repair=s06.ALL + ("posture",), blame="acc", squeeze_me=True)
        x = np.cos(d["pitch"]) * np.cos(d["roll"])
        p = d["p"]
        for lag, panel in panels.items():
            observations, samples = {}, {}
            for mark in keep:
                a, b, r = reader["windows"](mark, lag)
                k = r - b
                q = a - k
                lo, hi = q - 300, r + 50
                if (lo < bounds[tag][0] or hi > bounds[tag][1] or
                    any(lo < j*10 < hi for j in s06.jumps(tag)) or
                    any(len(d[key]) < hi or not np.isfinite(d[key][lo:hi]).all()
                        for key in ("head", "roll", "pitch", "M", "p"))):
                    continue
                s0 = mark.s - k/10
                assert s0 < b/10 and a+50 <= b and b+50 <= r
                own0, own1 = (own_at(events, s) for s in (s0, mark.s))
                if (own0 | own1) & disputed:
                    continue
                key, earlier = view(x[:b], p[:b], q, a, own0)
                assert (key, earlier) == view(x, p, q, a, own0)
                assert own0 == own_at([e for e in events if e.e < b/10], s0)
                late, pred = view(x[:r], p[:r], a, b, own1)
                observations[mark.line] = Obs(mark, q, a, b, r, key, late,
                                              x[b:b+50].mean()-earlier, x[r:hi].mean()-pred)
                samples[mark.line] = (d["pitch"][lo:hi], d["roll"][lo:hi], p[lo:hi], lo)
            second = pre_scalar.verify(events, samples, lag)
            assert second.keys() == observations.keys()
            for i, (key, late, lead, after) in second.items():
                obs = observations[i]
                assert obs.key == key and obs.later == late
                assert max(abs(lead-obs.lead), abs(after-obs.after)) < 1e-10
            panel[tag] = observations
        del samples, x, p, d
    return panels


def pairs(obs):
    return [(i, j) for i, t in obs.items() if t.mark.target
            for j, c in obs.items() if not c.mark.target and c.mark.cell == t.mark.cell]


def selections(reader, obs, edges, mode):
    def case(i):
        o = obs[i]
        return reader["Case"](i, o.q, o.r + 50, o.key, o.after, o.lead)
    candidates = [(case(i), case(j)) for i, j in edges]
    sets = reader["largest"](candidates, mode)
    primary = {tuple(sorted((t.line, c.line) for t, c in s)) for s in sets}
    pad = 300 if mode == "full" else 0
    control = pre_scalar.maximum([(i, j, obs[i].q-pad, obs[i].r+50, obs[j].q-pad,
                                   obs[j].r+50) for i, j in edges])
    assert primary == control
    return sorted(primary)


def score(t, c):
    def gain(d):
        g = abs(d)-abs(d-STEP)
        bounded = 2*max(0., min(STEP, d))-STEP
        assert abs(g-bounded) < 1e-10
        return bounded
    g = gain(t.after-c.after)
    lead = gain(t.lead-c.lead)
    return g, lead, g-lead


def avg(rows):
    return tuple(mean(c) for c in zip(*rows))


def bounds(values):
    return tuple(v for a in zip(*values) for v in (min(a), max(a)))


def show(key, values):
    print(key, *(f"{v:+.9f}" for v in values))


def evaluate(reader, panel, verbose=True):
    results = {}
    totals = Counter()
    for tag, obs in panel.items():
        possible = pairs(obs)
        early = [(i, j) for i, j in possible if obs[i].key == obs[j].key]
        late = {(i, j) for i, j in possible if obs[i].later == obs[j].later}
        counts = (len(obs), len(possible), len(early), len(late), len(set(early) & late))
        totals.update(dict(zip(("marks", "possible", "early", "late", "both"), counts)))
        if verbose:
            print(tag, *counts)
        for mode in ("full", "measured"):
            choices = selections(reader, obs, early, mode)
            if not choices:
                continue
            stats = [avg([score(obs[i], obs[j]) for i, j in s]) for s in choices]
            info = (len(choices[0]), len(choices), bounds(stats))
            results.setdefault(mode, {})[tag] = info
            if verbose:
                show(f"{mode} {tag} {info[0]} {info[1]}", info[2])
    print("coverage", *totals.values())
    return results


def combine(label, rows):
    if not rows:
        print(label, "no support")
        return False
    ranges = avg([row[2] for row in rows.values()])
    show(f"{label} dates {len(rows)} size {sum(v[0] for v in rows.values())} choices "
         f"{math.prod(v[1] for v in rows.values())}", ranges)
    return min(ranges[0], ranges[4]) > 1e-10


def main(ref, data, more):
    if not __debug__:
        raise ValueError("Enable assertions")
    reader = source(ref)
    inputs = Inputs(data, more)
    replay(reader, inputs)
    panels = collect(reader, inputs)
    print("marks possible early late both. Bounds: G then L then G-L")
    good = True
    for lag, panel in panels.items():
        print("clock", lag)
        results = evaluate(reader, panel, lag == 0)
        full = results.get("full", {})
        n = len({"repeated" if k in reader["FORK"] else k for k in full})
        good &= combine("full", full) and n >= 2
        combine("measured", results.get("measured", {}))
        good &= combine("full omit repeated", {k: v for k, v in full.items()
                                               if k not in reader["FORK"]})
    print("timing screen", "passes" if good else "not met")
    print("Prefix-only, scalar, overlap and synthetic checks passed.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
