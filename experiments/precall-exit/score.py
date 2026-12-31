"""FL236. Pressure before the first listed click versus timing at the last."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha1, sha256
from itertools import combinations
from math import ceil, floor, isfinite
from pathlib import Path
import re
import subprocess
import sys
from types import ModuleType

import numpy as np

FLAGS = "7138223b62b4a8869ad4e5764afc3c8036bdc17a"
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
    cases = [s.split() for s in blob(RESULT).splitlines()
             if s.startswith("case sw") and s.split()[3] == "0"]
    tags = sorted({s[1] for s in cases})
    assert len(cases) == 38 and len(tags) == 10
    flags = {int(r["line"]) for r in reader.DictReader(blob(FLAGS).splitlines())}
    for tag in tags:
        name, = [n for n in pins if n.endswith(tag[2:]+"prh10.mat")]
        file = next(p for folder in folders if (p := Path(folder)/name).is_file()
                    and sha256(p.read_bytes()).hexdigest() == pins[name])
        tr = parent.Track(file, deploy[parent.s06.tag_of(file)])
        assert tr.fs == 10
        for r in cases:
            if r[1] != tag:
                continue
            line = int(r[2])
            row = raw[line]
            n = int(float(row["nClicks"]))
            assert n >= 3 and row["Tag"] == tag and float(row["Focal"]) == 0
            d = float(row["Duration"] or "nan")
            gaps = [float(row[f"ICI{k}"] or "nan") for k in range(1, n)]
            if line in flags or not all(isfinite(x) and x > 0 for x in gaps+[d]):
                continue
            a = float(row["TsTo"])
            t = a + d
            assert tr.history(t) == "still" and tr.covered(t-30, t+30)
            assert abs(tr.at(t)-tr.at(t-30)-float(r[6])) < 1e-6
            assert abs(tr.at(t+30)-tr.at(t)-float(r[7])) < 1e-6
            yield tr, r, n, a, t, (n-1)/d, gaps[0]/gaps[-1]


def wait(z):
    assert len(z) == 301 and np.isfinite(z).all()
    up = down = 0
    out = 301
    for k, v in enumerate(z[1:], 1):
        up = up + 1 if v-z[0] <= -2 else 0
        down = down + 1 if v-z[0] >= 2 else 0
        if max(up, down) == 10:
            out = k-9
            break
    y = z[1:] - z[0]
    witness = next((i+1 for i in range(291)
                    if min(y[i:i+10]) >= 2 or max(y[i:i+10]) <= -2), 301)
    assert witness == out
    return out


def selftest():
    assert wait(np.r_[0., np.full(10, -2.), np.zeros(290)]) == 1
    assert wait(np.r_[0., np.tile([2., -2.], 150)]) == 301
    assert wait(np.r_[np.zeros(291), np.full(10, 2.)]) == 291
    assert wait(np.r_[np.zeros(292), np.full(9, 2.)]) == 301
    assert ceil(10*8.0)-1 == 79 and ceil(10*8.05)-1 == 80


def travel(z):
    assert len(z) == 31
    return sum(abs(float(x)-float(y)) for x, y in zip(z, z[1:]))


def pre(z):
    assert len(z) == 301 and np.isfinite(z).all()
    return abs(z[50]-z[0]), abs(z[300]-z[250]), travel(z[::10])


@dataclass
class Event:
    tag: str
    n: int
    clear: bool
    still: bool
    wait: int
    scores: np.ndarray


def read(args):
    for tr, r, n, a, t, rate, c in archive(args[0], args[1:]):
        i, j = floor(10*t), ceil(10*a)-1
        assert j/10 < a <= (j+1)/10 and j <= i
        h = travel([tr.at(t-k) for k in range(30, -1, -1)])
        e, v, p = (pre(tr.z[j-300:j+1]) if tr.covered((j-300)/10, j/10)
                   else (np.nan,)*3)
        scores = np.array([e, v, p, h, rate, v*rate, p*rate, h*rate, h*rate*c])
        yield Event(tr.tag, n, r[4] == "1", r[5] == "1",
                    wait(tr.z[i:i+301]), scores)


def pairs(cases):
    for a, b in combinations(cases, 2):
        if a.tag != b.tag or a.n != b.n:
            continue
        if a.wait == b.wait:
            yield a.tag, None
        else:
            x, y = (a, b) if a.wait < b.wait else (b, a)
            yield a.tag, (1+np.sign(x.scores-y.scores))/2


def ranks(rows):
    by_tag, by_day = defaultdict(list), defaultdict(list)
    for tag, v in rows:
        if v is not None:
            by_tag[tag].append(v)
    for tag, vals in by_tag.items():
        by_day[tag[:-1]].append(np.mean(vals, axis=0))
    return {k: np.mean(v, axis=0) for k, v in sorted(by_day.items())}


def fmt(v):
    return " ".join("%.6f" % a for a in v)


def panel(name, cases):
    rows = list(pairs(cases))
    daily = ranks(rows)
    ok = [v for _, v in rows if v is not None]
    print(name, "cases ranked dates", len(cases), len(ok), len(daily))
    if not daily:
        return
    mean = np.mean(list(daily.values()), axis=0)
    print(name, fmt(mean))
    if name != "all":
        return
    for key, vals in daily.items():
        print(key, sum(k[:-1] == key and v is not None for k, v in rows), fmt(vals))
    for label, i, j in [("VR-V", 5, 1), ("PR-P", 6, 2), ("V-E", 1, 0),
                        ("HR-V", 7, 1), ("H-P", 3, 2), ("HR-H", 7, 3)]:
        dif = [v[i]-v[j] for v in daily.values()]
        omit = [np.mean(dif[:k]+dif[k+1:]) for k in range(len(dif))] if len(dif)>1 else [np.nan]
        changes = Counter(float(v[i]-v[j]) for v in ok)
        print(label, "gain omit_min omit_max", fmt([mean[i]-mean[j], min(omit), max(omit)]),
              "delta[-1,-.5,0,.5,1]", *(changes[d] for d in (-1, -.5, 0, .5, 1)))


def main(args):
    selftest()
    cases = list(read(args))
    rows = list(pairs(cases))
    days = ranks(rows)
    counts = (len(cases), sum(a.wait <= 291 for a in cases), len(rows),
              sum(v is None for _, v in rows), len(days))
    parent = np.mean(list(days.values()), axis=0)[[3, 7, 8]]
    print("parent events crossed pairs tied dates", *counts, "H HR HRC", fmt(parent))
    assert counts == (38, 20, 102, 32, 5)
    assert np.all(np.abs(parent-[.674, .690, .678]) <= .0005)
    eligible = [a for a in cases if np.isfinite(a.scores).all()]
    print("pre-pressure drops", len(cases)-len(eligible))
    print("order E V P H R VR PR HR HRC")
    panel("all", eligible)
    panel("clear", [a for a in eligible if a.clear])
    panel("still", [a for a in eligible if a.still])


if __name__ == "__main__":
    main(sys.argv[1:])
