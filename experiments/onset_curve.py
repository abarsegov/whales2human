"""OPC-01. Does depth curve less after a marked onset than before?"""
import contextlib
import hashlib
import importlib.util
import io
import json
import math
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch

import numpy as np
import opc_pressure_check as onset_check

PINS = {
    "experiments/magnetic-twist/score.py": "a074d5885d7d87420e61e25520d211391dee6a706e51c7818cd4dd20e5a21b63",
    "tools/s06.py": "092ecc707559ce7471744e7e39e3f0cae945d99e6a143a38789cec0ae9a5b225",
}


class Sources:
    def __init__(self, root):
        self.path = Path(root)
        self.lookup = json.loads(self.path.read_text()) if self.path.is_file() else None

    def __truediv__(self, name):
        return Path(self.lookup[name]) if self.lookup is not None else self.path / name


def parent(folder):
    for f, digest in PINS.items():
        assert hashlib.sha256((Path(folder)/f).read_bytes()).hexdigest() == digest
    spec = importlib.util.spec_from_file_location("original", Path(folder)/next(iter(PINS)))
    module = importlib.util.module_from_spec(spec)
    sys.modules["original"] = module
    spec.loader.exec_module(module)
    assert Path(module.s06.__file__).resolve() == (Path(folder)/"tools/s06.py").resolve()
    return module


WINDOWS = ((-4, -2), (-2, 0), (2, 4), (1.5, 3.5), (2.5, 4.5))
LABELS = ("early", "late", "future", "minus_half", "plus_half")
NAMES = ("061", "078", "091", "100", "103", "106")


def curve(values, fs):
    t = (np.arange(len(values)) - (len(values)-1)*.5)/float(fs)
    design = np.column_stack((np.ones(len(t)), t, t*t/2))
    v, a = np.linalg.lstsq(design, values-values.mean(), rcond=None)[0][1:]
    other = onset_check.curve(values, float(fs))
    assert max(abs(v-other[0]), abs(a-other[1])) < 1e-9
    return values[-1], v, a, math.log1p(abs(a)/.01)


def block(p, fs, u):
    def at(offset):
        return math.floor((u+Fraction(offset))*fs)

    left, right = at(-4), at(5)
    assert 0 <= left < right < len(p)
    segment = p[left:right+1]
    assert np.isfinite(segment).all()
    bounds = [(at(a)-left, at(b)-left) for a, b in WINDOWS]
    assert all(0 <= a < b < len(segment) for a, b in bounds)
    assert bounds[0][1] == bounds[1][0] and bounds[1][1] < min(a for a, _ in bounds[2:])

    def past(s):
        change = s[bounds[1][1]]-s[0]
        return [curve(s[a:b+1], fs) for a, b in bounds[:2]], int(change > 1.2)-int(change < -1.2)

    early, cls = past(segment)
    planted = segment.copy()
    planted[bounds[1][1]+1:] = np.nan
    assert past(planted) == (early, cls)
    return early + [curve(segment[a:b+1], fs) for a, b in bounds[2:]], cls, (left, right)


def load(base, sources):
    src = parent(base)
    days, runs, tags, keys, windows, direction = [], [], [], [], [], []
    stats = Counter()
    for tag, path, limits, marks, day, group in src.read(Sources(sources)):
        reader = src.s06.loadmat
        retained = []

        def keep(*args, **kw):
            rec = reader(*args, **kw)
            retained.append((rec["p"].ravel().astype(float), Fraction(str(rec["fs"].item()))))
            return rec

        with patch.object(src.s06, "loadmat", side_effect=keep), contextlib.redirect_stdout(io.StringIO()):
            pairs = src.sample(tag, path, limits, marks, stats)
        (p, fs), = retained
        starts = {line: u for u, line, role, n in marks if role == "0.0" and n >= 3}
        spans = []
        for line, offset, *_ in pairs:
            a, x, first = block(p, fs, starts[line])
            b, y, second = block(p, fs, starts[line]+offset)
            assert x == y
            spans.extend((first, second))
            days.append(day)
            runs.append(group)
            tags.append(tag)
            keys.append((line, offset))
            windows.append([a, b])
            direction.append([x, y])
        spans.sort()
        assert all(a[1] < b[0] for a, b in zip(spans, spans[1:]))
    assert (len(keys), len(set(days)), tuple(sorted(set(runs)))) == (456, 13, NAMES)
    assert tuple(np.sum(keys, axis=0)) == (871337, 5352) and len(set(keys)) == len(keys)
    return tuple(map(np.array, (days, runs, tags, windows, direction)))


def weights(days, groups, mask):
    w = np.zeros(len(days))
    runs = np.unique(groups[mask])
    for run in runs:
        use = mask & (groups == run)
        dates = np.unique(days[use])
        for day in dates:
            loc = use & (days == day)
            w[loc] = 1/(len(runs)*len(dates)*loc.sum())
    assert abs(w.sum()-1) < 1e-12 and np.all(w[~mask] == 0)
    return w


def compare(data):
    days, groups, tags, windows, _ = data
    all_rows = np.ones(len(days), dtype=bool)
    w = weights(days, groups, all_rows)
    a, z = abs(windows[:, :, :, 2]), windows[:, :, :, 3]
    diff = z[:, 1] - z[:, 0]
    print("pairs groups dates tags", len(days), len(set(groups)), len(set(days)), len(set(tags)))
    print("window mean_abs_a_call mean_abs_a_control mean_z_call mean_z_control control-call wins")
    for j, label in enumerate(LABELS):
        win = (diff[:, j] > 1e-10) + .5*(abs(diff[:, j]) <= 1e-10)
        line = [*list(w@a[:, :, j]), *list(w@z[:, :, j]), w@diff[:, j], w@win]
        print(label, *(f"{x:.8f}" for x in line))
    delta = diff[:, 2] - diff[:, 0]
    primary = w@delta
    print("D, exp(D)-1, L-E, F-L, lag D(-.5,+.5)",
          *(f"{x:.8f}" for x in (primary, math.expm1(primary), w@(diff[:, 1]-diff[:, 0]),
                                w@(diff[:, 2]-diff[:, 1]), w@(diff[:, 3]-diff[:, 0]),
                                w@(diff[:, 4]-diff[:, 0]))))
    print("group n E L F D omit_D")
    per, omit = [], []
    for name in NAMES:
        use = groups == name
        v = weights(days, groups, use)
        per.append(v@delta)
        omit.append(weights(days, groups, ~use)@delta)
        print(name, use.sum(), *(f"{x:+.8f}" for x in [*(v@diff[:, :3]), per[-1], omit[-1]]))
    assert abs(np.mean(per)-primary) < 1e-12
    print(f"equal pair D {delta.mean():+.8f}")
    singles = [d for d in set(days) if len(set(tags[days == d])) == 1]
    for name, use in (("drop_061_078_091", ~np.isin(days, ["061", "078", "091"])),
                      ("one_tag_per_date", np.isin(days, singles))):
        print(name, use.sum(), f"{weights(days, groups, use)@delta:+.8f}")
    gate = (primary >= math.log(1.10) and w@diff[:, 2] > 0 and min(per) > 0 and
            min(omit) > 0 and min(w@(diff[:, j]-diff[:, 0]) for j in (3, 4)) > 0)
    print("OPC-01 gate", bool(gate))
    print("PASS pinned roster, disjoint blocks, E/L shared endpoint, history masking and independent fits")


if __name__ == "__main__":
    assert __debug__
    compare(load(*sys.argv[1:]))
