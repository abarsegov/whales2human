"""FL234. How many supported comparisons can earlier still windows cover?"""

from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from hashlib import sha1, sha256
from math import ceil, floor
from pathlib import Path
import re
import subprocess
import sys
from types import ModuleType

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp

# Other / wearer eligible ends by two-sided tag from #5300.
POOL = {"119a": (3, 2), "119b": (7, 1), "061b": (35, 9),
        "078a": (19, 15), "085a": (99, 56), "090a": (14, 13)}
DEPLOY = "ae798904cb481f66eba65af4ebf4f6c482e9cdde"  # checked below
PINS = "70ffbdbc64bbee0e57800266a254928fd87d0ce7"
RESULT = "4c3134c996f664b20a9927012f2a42c2c13178e8"
SCORE = "a3a5e3c48b201a66faebdedc64f5e958050d3dc1"
SENSOR = "0a6fc0e2dd61b680d58764960fd4912506855804"


def blob(key):
    buf = subprocess.check_output(["git", "cat-file", "blob", key])
    assert sha1(b"blob %d\0" % len(buf)+buf).hexdigest() == key
    return buf.decode("utf-8-sig")


def module(key, name):
    inst = ModuleType(name)
    inst.__file__ = str(Path(__file__).resolve().parent/(name+".py"))
    sys.modules[name] = inst
    exec(compile(blob(key), inst.__file__, "exec"), vars(inst))
    return inst


def archive(csv, folders):
    import csv as reader
    module(SENSOR, "s06")
    parent = module(SCORE, "still_parent")
    deploy = {r["tag"]: r for r in reader.DictReader(blob(DEPLOY).splitlines())}
    pins = dict(re.findall(r"`(?:S06/)?([^`/\s]+\.(?:csv|mat))` \| `([a-f0-9]{64})`", blob(PINS)))
    assert len(pins) == 23
    path = Path(csv)
    assert sha256(path.read_bytes()).hexdigest() == pins["dswp-2014-2016-retagged-maor-2025.csv"]
    raw = {i: r for i, r in enumerate(parent.table(path), 2)}
    assert len(raw) == 3933
    manifest = blob(RESULT).splitlines()
    line, = [s for s in manifest if s.startswith("all pairs ")]
    pairs = [tuple(map(int, v.split("/"))) for v in line.split()[2:]]
    assert len(pairs) == 15
    for tag in POOL:
        name, = [n for n in pins if n.endswith(tag+"prh10.mat")]
        file = next(p for folder in folders if (p := Path(folder)/name).is_file()
                    and sha256(p.read_bytes()).hexdigest() == pins[name])
        track = parent.Track(file, deploy[parent.s06.tag_of(file)])
        assert track.fs == 10
        subset = [p for p in pairs if raw[p[0]]["Tag"] == "sw"+tag]
        marks = {i: row for i, row in raw.items() if row["Tag"] == "sw"+tag}
        yield tag, track, marks, subset


@dataclass(frozen=True)
class Call:
    line: int
    role: int
    t: float
    z: float
    trend: float


def roster(track, marks):
    spans, pool = [], []
    for i, r in marks.items():
        a = float(r["TsTo"])
        t = a+float(r["Duration"])
        spans.append((a, t))
        if not r["Focal"] or float(r["nClicks"]) < 3:
            continue
        if track.history(t) != "still" or not track.covered(t, t+30):
            continue
        z = track.at(t)
        role = float(r["Focal"])
        assert role in (0, 1)
        pool.append(Call(i, int(role), t, z, z-track.at(t-30)))
    return sorted(spans), sorted(pool, key=lambda a: (a.t, a.line))


def references(tr, spans, pool):
    # Prefix arrays include native samples at both interval endpoints.
    z = tr.z
    bad = ~np.isfinite(z)
    for a, b in tr.bad:
        bad[max(0, a):b+1] = True
    count = np.r_[0, np.cumsum(bad)]
    shallow = np.r_[0, np.cumsum(z < 10)]
    stop = min(ceil(tr.off), len(z)//10)-30
    u = np.arange(ceil(tr.on+120), stop)
    live = count[10*(u+30)+1] == count[10*(u-120)]
    candidate = u[live]
    values = z[10*(candidate[:, None]+np.arange(-30, 1))]
    still = (values.min(1) >= 10) & (values.max(1) <= 400) & (np.ptp(values, axis=1) <= 2)
    candidate = candidate[still]
    keep = np.ones(len(candidate), dtype=bool)
    for a, b in spans:
        keep &= (candidate < a) | (candidate-30 > b)
    u = candidate[keep]
    # Cross-check using time-ordered merged exclusions and scalar pressure tests.
    starts = [v[0] for v in spans]
    ends = np.maximum.accumulate([v[1] for v in spans])

    def free(k):
        i = bisect_right(starts, k)
        return i == 0 or ends[i-1] < k-30

    scalar = [int(k) for k in candidate if free(k)]
    assert u.tolist() == scalar
    assert all(tr.covered(k-120, k+30) and tr.history(k) == "still" for k in scalar)
    # Recompute the whole covered set with independent rolling minima and maxima.
    whole = np.arange(ceil(tr.on+120), stop)
    windows = np.lib.stride_tricks.sliding_window_view(z[::10], 31)
    low, high = windows.min(axis=1), windows.max(axis=1)
    ix = whole-30
    maybe = whole[(low[ix] >= 10) & (high[ix] <= 400) & (high[ix]-low[ix] <= 2)]
    other = [int(k) for k in maybe if free(k) and tr.covered(int(k)-120, int(k)+30)]
    assert other == scalar
    depth = z[10*u]
    trend = depth-z[10*(u-30)]
    early = shallow[10*u+1] > shallow[10*(u-120)]
    out = {}
    for mark in pool:
        t = mark.t
        prior = floor(10*(t-120))
        end = floor(10*t)+1
        if not tr.covered(t-120, t+30):
            out[mark.line] = ((), ())
            continue
        phase = shallow[end] > shallow[prior]
        yes = ((u < t-60) & (np.abs(depth-mark.z) <= 20)
               & (np.abs(trend-mark.trend) <= 1) & (early == phase))
        same = yes & (shallow[end] == shallow[10*u]) & (count[end] == count[10*u])
        normal, dive = (tuple(map(int, u[mask])) for mask in (yes, same))
        # Verify against an independent scan of prior candidate windows.
        assert phase == bool(np.min(z[prior:end]) < 10)
        hits = [k for k in scalar[:bisect_right(scalar, t-60)]
                if k < t-60 and abs(tr.at(k)-mark.z) <= 20
                and abs(tr.at(k)-tr.at(k-30)-mark.trend) <= 1
                and bool(np.min(z[10*(k-120):10*k+1]) < 10) == phase]
        assert list(normal) == hits
        barrier = np.flatnonzero((z[:end] < 10) | bad[:end])
        last = int(barrier[-1]) if len(barrier) else -1
        assert list(dive) == [k for k in hits if k*10 > last]
        out[mark.line] = normal, dive
    return out


def edges(pool):
    return [(x, y) for x in pool if x.role == 0 for y in pool if y.role == 1
            and abs(x.t-y.t) >= 60 and abs(x.z-y.z) <= 20]


def packing(pool):
    graph = edges(pool)
    if not graph:
        return 0, 0, 0
    # Every conflicting pair lies in a common [t, t+60) window.
    # Use differences rather than rounding either event time to a grid.
    rows = []
    for t in sorted({x.t for e in graph for x in e}):
        rows.append([int(any(0 <= x.t-t < 60 for x in e)) for e in graph])
    A = np.unique(np.array(rows, dtype=np.int64), axis=0)
    c = -np.ones(len(graph))
    result = milp(c, integrality=1, bounds=Bounds(0, 1), constraints=LinearConstraint(A, 0, 1),
                  options={"mip_rel_gap": 0.0, "time_limit": 60.})
    assert result.success, result.message
    chosen = [e for e, b in zip(graph, result.x) if b > 0.5]
    times = sorted(a.t for e in chosen for a in e)
    assert all(b-a >= 60 for a, b in zip(times, times[1:]))
    assert abs(len(chosen)+result.fun) < 1e-6
    relaxed = linprog(c, A_ub=A, b_ub=np.ones(len(A)), method="highs")
    assert relaxed.success
    # An integer covering certificate. Each chosen pair absorbs at least one
    # unit of weighted capacity and every window is charged at most once.
    w = np.ceil(np.maximum(0., -relaxed.ineqlin.marginals)*1000000).astype(np.int64)
    floor_weight = min(w@A)
    assert floor_weight > 0
    upper = int(sum(w)//floor_weight)
    assert upper >= len(chosen)
    return len(graph), len(chosen), upper


def main():
    all_rows = []
    for tag, track, marks, pairs in archive(sys.argv[1], sys.argv[2:]):
        spans, pool = roster(track, marks)
        n = Counter(x.role for x in pool)
        assert (n[0], n[1]) == POOL[tag]
        names = {(x.line, y.line) for x, y in edges(pool)}
        assert set(pairs) <= names
        refs = references(track, spans, pool)
        all_rows.append((tag, pairs, pool, refs))
    assert sum(len(p) for _, _, p, _ in all_rows) == 273
    for mode, title in enumerate(("primary", "same-dive")):
        print(title, "tag original-N singles pairs supported-0/1 edges max certificate cap")
        total = Counter()
        dates, old = set(), set()
        for tag, pairs, pool, refs in all_rows:
            singles = sum(bool(refs[i][mode]) for p in pairs for i in p)
            n = sum(all(refs[i][mode] for i in p) for p in pairs)
            supported = [x for x in pool if refs[x.line][mode]]
            counts = Counter(x.role for x in supported)
            m, size, upper = packing(supported)
            assert size >= n
            cap = min(size, len(pairs))
            if n:
                old.add(tag[:3])
            if size:
                dates.add(tag[:3])
            print(tag, len(pairs), singles, n, (counts[0], counts[1]), m, size, upper, cap)
            total.update(singles=singles, pairs=n, edges=m, size=size, upper=upper, cap=cap)
        assert (total["singles"], total["pairs"], len(old)) == ((16, 6, 3), (4, 0, 0))[mode]
        print("fixed pairs dates", total["pairs"], len(old), "maximum dates", len(dates))
        print("edges max upper capped", total["edges"], total["size"], total["upper"], total["cap"])
        print("8/4 possible uncapped, capped", len(dates) >= 4 and total["size"] >= 8,
              len(dates) >= 4 and total["cap"] >= 8)
    print("hashes, pools, fixed pairs, two reference scans, packing witnesses checked")


if __name__ == "__main__":
    main()
