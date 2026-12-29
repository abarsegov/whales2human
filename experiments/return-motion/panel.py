from pathlib import Path
from collections import Counter
import hashlib
import math
import sys
import numpy as np

PARENT = Path(__file__).resolve().parents[1] / "return-latency-turn"
FILES = {"cases.py": "d3a77756f6666713e3bb042ec36e73f2049946e8",
         "read_inputs.py": "584269ec22df0ffeab1896945b5527c1cbb2c027",
         "score.py": "a3158062e7db9b948773402e962e5daf5082a633",
         "audit.py": "98370860ef03a9552a8e8f9d1ef4bd1492180480"}
for name, expected in FILES.items():
    data = (PARENT/name).read_bytes().replace(b"\r\n", b"\n")
    blob = b"blob %d\0" % len(data) + data
    assert hashlib.sha1(blob).hexdigest() == expected, name
sys.path.insert(0, str(PARENT))
import cases
import read_inputs
import score
import audit


def key(q):
    return q.a, q.b, q.t, q.u, q.e, q.r, q.early


def cases_at(db, delay=15000):
    panel, issued, counts = cases.enumerate_cases(db, buffer=delay)
    core = [item for item in panel if item.issue.group != "241"]
    assert len({key(v.issue) for v in core}) == len(core)
    return core, [q for q in issued if q.group != "241"], counts


def measures(rows, t):
    a, b = rows[t-60000], rows[t]
    assert a.wear and b.wear
    if not (a.odba > 0 and b.odba > 0):
        return None
    y = (b.depth-a.depth, b.pitch-a.pitch, math.log(b.odba/a.odba), abs(cases.turn(b, a)))
    return y if all(map(math.isfinite, y)) else None


def arrays(db, panel, pre=False):
    index = {k: {m.start: m for m in v.minutes} for k, v in db.items()}
    out, lost = [], Counter()
    for item in panel:
        q = item.issue
        y = measures(index[q.b], q.t - (180000 if pre else 0))
        if y is None:
            lost[q.early] += 1
            continue
        assert y[-1] == (q.y0 if pre else item.y)
        out.append((q.pre if pre else q.x, y, q.early, q.group, q.a, q.t, q.copies))
    return tuple(map(np.asarray, zip(*out))), dict(sorted(lost.items()))


def reference(db):
    core, issued, counts = cases_at(db)
    assert len(issued) == len(core) == 263
    assert sum(v["boundaries"] for a, v in counts.items() if a != "241b") == 12227
    losses = score.losses(score.forecast(core))
    assert np.array_equal(np.round(losses[3:5], 3), [2054.489, 2122.321])
    assert sum(v.issue.early for v in core) == 117
    print("Parent 12227 decisions, 263 issued and observed, 117 early, MSE", *[f"{x:.3f}" for x in losses])
    for k in sorted(counts):
        if k == "241b":
            continue
        row = counts[k]
        items = [v for v in core if v.issue.a == k]
        print(k, "boundaries early later", row["boundaries"], row["issued early"], row["issued later"],
              "copy status", sorted(Counter(v.issue.copies for v in items).items()))
    print("first reasons", sorted(sum((c for k, c in counts.items() if k != "241b"), Counter()).items()))
    assert Counter(v.issue.copies for v in core) == {"clear": 206, "match": 39, "missing": 18}
    assert all(len(v.issue.x) == 46 and v.issue.u <= v.issue.t - 15000 and
               v.issue.r + 3000 <= v.issue.e + 20000 <= v.issue.t - 15000 for v in core)
    return core


if __name__ == "__main__":
    source = read_inputs.read(*sys.argv[1:])
    reference(source)
