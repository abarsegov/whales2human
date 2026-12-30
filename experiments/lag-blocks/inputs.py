"""Verify the planting scheme and return five-lag blocks. No upstream code executed."""
import csv
from dataclasses import dataclass
import gzip
import hashlib
import io
from pathlib import Path
import subprocess

import numpy as np

HEAD = "1d91df5fae76206be68e67b46cc469add4c3dc39"
IDS = {"plants.py": "f31bd11eed701574ca5a7d97c394c0ee169ade70",
       "plants-near.csv.gz": "646af2ddb6977e669966161de010812c3fbe2809",
       "plants.csv.gz": "7116368bcb0fd754b51386079a5e92aa65fe03a9"}
FIELDS = "encounter lag earlier_found later_found told_apart split_guard spacing_apart".split()
PANELS = (("plants-near.csv.gz", 1000, 12, (1704, 3296, 181, 838)),
          ("plants.csv.gz", 1500, 20, (2514, 4986, 519, 1518)))


def blob(name):
    data = subprocess.check_output(["git", "show", HEAD + ":experiments/near-starts/" + name],
                                   cwd=Path(__file__).resolve().parent, timeout=60)
    key = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if key != IDS[name]:
        raise ValueError("unrecognized input " + name)
    return data


def protocol():
    p = blob("plants.py").decode()
    for part in ("voices.FS, 20261229", "rng, work, size = np.random.default_rng(SEED), [], 5",
                 "sorted(choice)[rng.integers(len(choice))]", "choice[e][rng.integers(len(choice[e]))]",
                 "rng.uniform(0, 3, size)", "pool.imap(plant_one, work", "x = x0.copy()",
                 'f"{lag:.4f}"', 'int(i is not None), int(j is not None), int(ok)'):
        assert part in p, part


@dataclass(frozen=True)
class Trial:
    group: int
    lag: float
    full: float
    first: int
    second: int
    pair: int


def load_panel(name, count, groups, ref):
    reader = csv.DictReader(io.StringIO(gzip.decompress(blob(name)).decode("utf-8-sig")))
    assert reader.fieldnames == FIELDS
    rows = list(reader)
    assert len(rows) == count * 5
    levels = sorted({int(r["encounter"]) for r in rows})
    assert len(levels) == groups
    rng = np.random.default_rng(20261229)
    blocks = []
    for idx in range(count):
        items = rows[5*idx:5*idx+5]
        group = levels[rng.integers(groups)]
        rng.integers(2)  # surrogate for the index draw, no claim to recover source ID
        full = rng.uniform(0, 3, 5)
        assert len({r["spacing_apart"] for r in items}) == 1
        block = []
        for r, true_lag in zip(items, full, strict=True):
            assert int(r["encounter"]) == group, (name, idx, "encounter")
            assert r["lag"] == f"{true_lag:.4f}", (name, idx, "lag")
            a, b, p, s = (int(r[f]) for f in FIELDS[2:6])
            assert {a,b,p,s} <= {0,1} and s <= p <= min(a,b)
            block.append(Trial(int(group), float(r["lag"]), float(true_lag), a, b, p))
        blocks.append(tuple(block))
    trials = [t for b in blocks for t in b]
    by_bin = [[t for t in trials if (t.lag < 1) == early] for early in (True, False)]
    assert tuple([len(z) for z in by_bin] + [sum(t.pair for t in z) for z in by_bin]) == ref
    return blocks


def verified():
    assert __debug__, "run with assertions enabled"
    protocol()
    return {p[0]: load_panel(*p) for p in PANELS}


if __name__ == "__main__":
    for key, panel in verified().items():
        all_t = [t for block in panel for t in block]
        print(key, "blocks, groups, verified lags", len(panel), len({t.group for t in all_t}), len(all_t))
        print("changed side at 1,2,3 after printing", *(sum((t.lag < h) != (t.full < h) for t in all_t)
                                                      for h in (1,2,3)))
