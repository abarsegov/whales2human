"""HE-02. python -I pace_persistence.py PATH_TO_1415_EXPERIMENTS"""
from collections import defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pace_eligibility as audit
from pace_eligibility import bp, he


@dataclass
class Moment:
    name: str
    t0: float
    first: int
    duration: float
    last_d: float
    features: np.ndarray

    def key(self):
        return self.name, round(self.t0, 5), self.first


def available(name, t, d, ids, t0, duration, way):
    # The direction filter assigns clicks sequentially. Checking the 18th
    # pulse first skips tracks which cannot yet meet the floor.
    for ix in ids.values():
        if len(ix) < bp.LEAST or t[ix[bp.LEAST-1]] >= t0 or t[ix[-1]] < t0-15:
            continue
        prefix = ix[t[ix] < t0]
        if t[prefix[-1]] < t0-15:
            continue
        B = audit.train(t, d, prefix)
        near = audit.location(B, t0, way)
        if near is None or near[0] < he.APART:
            continue
        before = he.pace(B, t0-15, t0)
        if not np.isfinite(before):
            continue
        z = B.z[B.t >= t0-15]
        left = B.z[(B.t >= t0-15) & (B.t < t0-7.5)]
        right = B.z[B.t >= t0-7.5]
        missing = not (len(left) and len(right))
        drift = 0 if missing else np.median(right)-np.median(left)
        features = np.array([near[1], audit.count(B, t0-15), before, np.log(len(prefix)),
                             np.median(z), drift, float(missing)])
        yield Moment(name, t0, int(ix[0]), duration, B.z[-1], features)


def matches(target, candidates, earlier=False, maximum=6.):
    ranked = []
    for c in candidates:
        if earlier and c.t0 >= target.t0:
            continue
        diff = abs(target.features-c.features)
        dist = float(np.sum(diff/[1., 4., .2, .7, 3., .25, 1.]))
        if diff[0] <= 2 and diff[2] <= .35 and dist <= maximum:
            ranked.append((dist, abs(c.t0-target.t0), c.t0, c.first, c))
    chosen = []
    for dist, _, _, _, c in sorted(ranked):
        if all(abs(c.t0-q.t0) >= 30-1e-8 for _, q in chosen):
            chosen.append((dist, c))
        if len(chosen) == 5:
            break
    return chosen


def sample():
    out = HERE/"pace-eligibility-output.txt"
    assert sha256(out.read_bytes()).hexdigest() == "dfa8c53c16a8b40dfc690d248bbecfa8a16803504b508c3d6a58d310156b85c7"
    wanted = {(q[1], float(q[2]), int(q[3])) for q in map(str.split, out.read_text().splitlines())
              if q[:1] == ["eligible"] and q[1].startswith("2017")}
    assert len(wanted) == 17
    full, design = {}, []
    for name, (row, t, d) in audit.unpack().items():
        all_calls = he.codas(he.runs(t, d), d)
        starts = np.array([a for a, b, z in all_calls])
        ids = {ix[0]: ix for ix in audit.follow_all(t, d)}
        found = False
        for t0, t1, way in he.first(all_calls):
            duration = t1-t0
            real = list(available(name, t, d, ids, t0, duration, way))
            if not real:
                continue
            found = True
            pool = []
            for h in range(-600, 601, 5):
                if abs(h) < 60:
                    continue
                u, v = t0+h, t1+h+16
                if u < 15 or v > 60*int(row["minutes"]) or np.any((starts >= u-30) & (starts <= v)):
                    continue
                pool.extend(available(name, t, d, ids, u, duration, way))
            design.extend((r, pool) for r in real)
        if found:
            full[name] = t, d, ids
    assert {r.key() for r, pool in design} == wanted
    return full, design


def outcome(moment, full):
    t, d, ids = full[moment.name]
    C = audit.train(t, d, ids[moment.first])
    a = moment.t0
    b = a+moment.duration+1
    pace = np.isfinite(he.pace(C, b, b+15))
    any_click = np.any((C.t >= b) & (C.t <= b+15))
    raw = np.any((t >= a) & (t < a+3) & (abs(d-moment.last_d) <= .3))
    return np.array([pace, any_click, raw], float)


def show(x):
    return "/".join(f"{z:.3f}" for z in x)


def grouped(items):
    by_bout = defaultdict(list)
    for key, value in items:
        by_bout[key[:2]].append(value)
    return {b: np.mean(vals, axis=0) for b, vals in by_bout.items()}

def report(design, full, label, **kw):
    sets = [(r, matches(r, pool, **kw)) for r, pool in design]
    used = [q.key() for r, near in sets for dist, q in near]
    tracks = {(name, first) for name, t0, first in used}
    print(label, "control assignments", len(used), "unique track-times", len(set(used)),
          "unique control tracks", len(tracks))
    real, control, delta, high, low = [], [], [], [], []
    for r, near in sets:
        a, key = outcome(r, full), r.key()
        if near:
            vals = np.array([outcome(q, full) for dist, q in near])
            b = np.mean(vals, axis=0)
            real.append((key, a))
            control.append((key, b))
            delta.append((key, a-b))
            high.append((key, a-b))
            low.append((key, a-b))
        else:
            low.append((key, a-1))
            high.append((key, a))
        if label == "primary":
            print(*key, "case", *(a.astype(int)), "controls", len(near),
                  *(vals.sum(axis=0).astype(int) if near else ["-"]*3),
                  "distances", "/".join("%.2f" % dist for dist, q in near) or "-")
    for title, rows in [("cases", real), ("controls", control), ("difference", delta),
                        ("all low", low), ("all high", high)]:
        by = grouped(rows)
        if not by:
            print(title, "none")
            continue
        print(title, len(rows), "tracks", len(by), "bouts", show(np.mean(list(by.values()), axis=0)))
        if title != "difference":
            continue
        for name in sorted(full):
            sub = [v for (n, t), v in by.items() if name == n]
            print(name, len(sub), "bouts", show(np.mean(sub, axis=0)) if sub else "no support")
        if len(by) > 1:
            left = np.array([np.mean([v for k, v in by.items() if k != fail], axis=0) for fail in by])
            print("drop one bout, min/max", show(left.min(axis=0)), show(left.max(axis=0)))


if __name__ == "__main__":
    recordings, pairs = sample()
    print("order: eight regular intervals / any post click / nearby raw click in 3s")
    report(pairs, recordings, "primary")
    report(pairs, recordings, "earlier", earlier=True)
    report(pairs, recordings, "closer", maximum=4.)
