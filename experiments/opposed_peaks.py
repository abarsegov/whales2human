"""d0ce57b1. Use opposed.py arguments in the same order."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import combinations, pairwise
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import opposed as op


def picks(x, t, expected):
    u, good, rail = expected
    if not good:
        return (t, t, t), False, rail
    dif = np.abs(np.diff(x[t-121:t+121].astype(int)))
    noise = np.abs(np.diff(x[t-4501:t-1500].astype(int)))
    floor = 12*max(1, np.median(noise))
    assert u == dif.argmax()-120 and dif.max() >= floor
    early = int(np.flatnonzero(dif >= max(floor, dif.max()/2))[0])-120
    assert -120 <= early <= u <= 120
    return (t, t+u, t+early), True, rail


def measure(views, peak):
    data, info = {}, {}
    count = Counter()
    for name, (file, calls) in sorted(views.items()):
        raw, sr = sf.read(file, dtype="int16")
        assert sr == 60000 and raw.ndim == 1
        rows = []
        for c in calls:
            marks = [picks(raw, t, peak(raw, t)) for t in c.times]
            info[name, c.row] = marks
            rows.append((c, tuple(zip(*(v[0] for v in marks)))))
            count["trains"] += 1
            count["marks"] += len(marks)
            count["rail"] += sum(int(t[2]) for t in marks)
            count["fallback"] += sum(int(not t[1]) for t in marks)
        data[name] = rows
    print("input", dict(count))
    return data, info


def select(src, data, mode):
    out, flow, audit = {}, Counter(), Counter()
    for name, rows in data.items():
        date = "2018-05-20" if name.startswith("sw140") else "2018-05-23"
        rec = []
        for c, picks_by_mode in rows:
            t = picks_by_mode[mode]
            assert len(t) == len(c.times) and all(a < b for a, b in pairwise(t))
            rec.append(src["Row"](c.row, c.role, F(t[0], 60000), len(t),
                                  tuple(F(b-a, 60000) for a, b in pairwise(t))))
        for (a, ta), (b, tb) in combinations(rows, 2):
            audit["onset order changed or tied"] += int(
                (ta[0][0]-tb[0][0])*(ta[mode][0]-tb[mode][0]) <= 0)
            if a.role != b.role:
                audit["cross-role mark pairs within 2 ms"] += sum(
                    abs(u-v) <= 120 for u in ta[mode] for v in tb[mode])
        rec.sort(key=lambda v: (v.t, v.line))
        index = {v.line: v for v in rec}
        for event in src["evaluate"](rec, "main"):
            if isinstance(event, str):
                flow[event] += 1
                continue
            tag, lines, errors = event
            flow[tag+"Scored"] += 1
            assert (name, lines) not in out
            out[name, lines] = op.Event(date, name, tuple(index[i] for i in lines), errors)
    print("flow", dict(sorted(flow.items())), dict(audit))
    assert sum(flow.values()) == sum(len(rows) for rows in data.values())
    return out


def assess(nominal, now, info):
    main = {k for k, v in nominal.items() if v.conflict}
    new = {k for k, v in now.items() if v.conflict}
    print("all tuples lost gained", len(nominal.keys()-now.keys()), len(now.keys()-nominal.keys()))
    for date in ("2018-05-20", "2018-05-23"):
        today = {k for k, v in (nominal | now).items() if v.date == date}
        print(date, "all opposed lost gained", len(today & now.keys()), len(today & new),
              len(today & (main-new)), len(today & (new-main)))
    counts = Counter()
    for key in sorted(now.keys() | nominal.keys()):
        rec, lines = key
        marks = [v for i in lines for v in info[rec, i]]
        counts["cases with fallback"] += int(any(not v[1] for v in marks))
        counts["cases with rail"] += int(any(v[2] for v in marks))
        if key in main and key in now:
            counts["nominal opposition with fallback"] += int(any(not v[1] for v in marks))
            counts["nominal opposition with rail"] += int(any(v[2] for v in marks))
        if key in now and key in nominal:
            for role, r, s in zip("PW", nominal[key].rows, now[key].rows):
                if np.sign(float(op.contrast(r))) == np.sign(float(op.contrast(s))):
                    continue
                changed = info[rec, r.line][:3]
                counts[role+" changed opening"] += 1
                counts["changed opening rail"] += int(any(v[2] for v in changed))
                counts["changed opening fallback"] += int(any(not v[1] for v in changed))
    print("complete trains and changed openings", dict(counts))
    op.show("all", list(now.values()))
    op.show("opposed", [e for e in now.values() if e.conflict], True)
    return main-new, new-main, main <= now.keys()


def main(parent, roles, audio, pin, root):
    src, wave = op.inputs(parent, roles, audio)
    with redirect_stdout(StringIO()):
        panels, views = op.collect(src, wave, pin, root)
    for panel, group in panels.items():
        for d in (F(1, 2000), F(1, 500)):
            op.show(f"{panel} stable {float(1000*d)} ms",
                    [e for e in group if op.stable(e, d)], True)
    data, info = measure(views, wave["peak"])
    results = []
    for i, name in enumerate(("nominal", "peak", "edge")):
        print("method", name)
        current = select(src, data, i)
        if not i:
            ref = current
            assert set(ref.values()) == set(panels["May"])
            assert len(ref) == 16 and sum(v.conflict for v in ref.values()) == 4
        v = assess(ref, current, info)
        if i:
            results.append(v)
    (loss, gain, kept), (other, added, present) = results
    print("two exclusions stable", loss == other and len(loss) == 2 and not (gain or added)
          and kept and present)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
