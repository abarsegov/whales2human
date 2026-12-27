"""FP-01. Within-call fourth-click substitution for the fixed 2729 forecast."""
from contextlib import redirect_stdout
from fractions import Fraction
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import runpy
import sys

import numpy as np

import fourth_scalar

DRIVER = "4c8f5f4cd627ff572aefdc978c6567bb0d24403637b1f4493e17d0033f5c4fb7"
DAYS = ["078", "090", "091"]
TOL = 1e-10


class Inputs:
    def __init__(self, csv, mat):
        self.paths = {".csv": csv, ".mat": mat}

    def __truediv__(self, file):
        return self.paths[Path(file).suffix] / Path(file).name


def get_panel(source, parent, root):
    assert sha256(source.read_bytes()).hexdigest() == DRIVER
    runner = runpy.run_path(str(source))
    folder = parent / "experiments"
    for path, digest in list(runner["PINS"].items())[:7]:
        assert sha256((folder / path).read_bytes()).hexdigest() == digest
    model = runpy.run_path(str(folder / "paired_rowreset.py"))
    ctx = model["ctx"]
    marks = ctx["markers"](root)
    depths = {tag: ctx["sensors"](root, tag) for tag in marks}
    audit = StringIO()
    with redirect_stdout(audit):
        rows = model["cohort"](marks, depths, "main")
    cases = [r for r in map(json.loads, audit.getvalue().splitlines()) if r["kind"] == "case"]
    assert list(rows) == [r["key"] for r in cases]
    index = {f"{tag}:{m.line}": m for tag, seq in marks.items() for m in seq}
    records = []
    for case in cases:
        pair = []
        for k in ("key", "reference_key"):
            a, b = case[k].split("/")
            u, v = index[a], index[b]
            assert u.role == "A" and v.role == "B" and len(u.gaps) == len(v.gaps) == 4
            assert model["flags"](u.gaps) == model["flags"](v.gaps)
            assert ctx["same"](u, v)
            pair.append((u, v))
        assert all(0 <= now.start-then.end <= 60 for now, then in zip(*pair))
        assert case["t"] == ctx["tick"](pair[0][1])
        records.append(pair)
    # 078c has a clock discontinuity after 16,346 s. S19A and pressure
    # both skip the missing 091a interval. Do not straddle either jump.
    for tag, cut in (("078c", 16346), ("091a", 6432)):
        spans = []
        for case, pair in zip(cases, records):
            tags = [part.split(":")[0] for part in case["key"].split("/")]
            if tag in tags:
                i = tags.index(tag)
                first, last = ((case["s"]-99, case["s"]) if not i
                               else (case["t"]-199, case["t"]+50))
                spans.append((min(first/10, float(pair[1][i].start)),
                              max(last/10, float(pair[0][i].end))))
        print(tag, "windows before, across, after", sum(hi < cut for lo, hi in spans),
              sum(lo <= cut <= hi for lo, hi in spans), sum(lo > cut for lo, hi in spans))
        assert not any(lo <= cut <= hi for lo, hi in spans)
        if tag == "078c":
            assert all(hi < cut for lo, hi in spans)
    speeds, data = runner["recover"](model, root)
    for a, b in zip(model["inputs"](rows), data):
        np.testing.assert_array_equal(a, b)
    dates = data[1]
    groups = model["groups"](dates)
    assert list(groups) == DAYS and list(map(len, groups.values())) == [3, 41, 24]
    return runner, model, speeds, data, records


def reapply(runner, model, speeds, data):
    dates, x, j, y = data[1], data[2], data[6], data[8]
    variants, donors = runner["donors"](dates, speeds, x)
    sel = np.array([r["near_index"] for r in donors]).reshape(len(x), 2)
    current = data[9]
    left, right = [x - current + current[sel[:, k]] for k in range(2)]
    variants = {"left": left, "right": right, "F": (left+right)/2}
    fc, unsupported = runner["forecast"](model, data, 2, variants)
    assert not unsupported[728]
    true = y[:, 8]
    losses = {k: abs(v[:, 728]-true)*1000 for k, v in fc.items()}
    losses["L"] = (losses["left"]+losses["right"])/2
    losses["speed"] = abs(j[:, 8]-true)*1000
    ref = losses["authentic"]
    def avg(a, omit=False):
        sel = np.arange(len(a)) != (2 if omit else -1)
        return np.mean([a[(dates == d) & sel].mean() for d in DAYS])
    checks = [avg(ref), avg(losses["speed"]-ref)]
    checks.extend(avg(losses[k]-ref, omit) for omit in (False, True) for k in ("F", "L"))
    print("parent mm actual error, speed gain, F L gains full and omitted", fmt(checks))
    assert [round(v, 2) for v in checks[:2]] == [60.49, 20.24]
    np.testing.assert_allclose(checks[2:], [26.994, 31.565, -1.241, 5.178], atol=.001, rtol=0)
    return fc["authentic"][:, 728]


def move(gaps, reference, mode):
    a, b, c, d = map(Fraction, gaps)
    u, v = map(Fraction, reference[-2:])
    share = u/(u+v) if mode == "previous" else Fraction(1, 2)
    new = (a, b, (c+d)*share, (c+d)*(1-share))
    assert sum(new) == a+b+c+d and min(new) > 0 and new[:2] == (a, b)
    return new


def fmt(a):
    return " ".join(f"{x:+.6f}" for x in a)


def fit(runner, model, dates, j, y, train, test):
    raw = np.empty_like(j)
    unsupported = []
    for day in DAYS:
        training, held = dates != day, dates == day
        z = train[training]
        w = np.array([.5 / np.count_nonzero(dates == d) for d in dates[training]])
        denom = (w*z) @ z
        if denom <= 1e-12:
            unsupported.append(day)
            beta = np.zeros(j.shape[1])
        else:
            beta = .8*((w*z) @ (y[training]-j[training])) / denom
        raw[held] = j[held]+test[held, None]*beta
    raw[:, :15] = np.maximum(raw[:, :15], 0)
    return runner["project"](raw)[:, 8], unsupported

def gains(dates, loss, mask):
    return np.array([loss[(dates == d) & mask].mean() if np.any((dates == d) & mask)
                     else np.nan for d in DAYS])


def report(dates, error, keep):
    full = np.ones(len(dates), bool)
    omitted = np.arange(len(dates)) != 2
    actual = error["actual"]
    print("errors actual mm by date", fmt(gains(dates, actual, full)))
    print("gains mm by date, equal, third 078 score excluded, individual third 078,",
          "omit each date, flag-preserving dates and mean")
    passed = True
    for name, values in error.items():
        if name == "actual":
            continue
        delta = values-actual
        daily = gains(dates, delta, full)
        rest = gains(dates, delta, omitted).mean()
        omit = [(daily.sum()-v)/2 for v in daily]
        sensitivity = gains(dates, delta, keep)
        print(name, fmt([*daily, daily.mean(), rest, delta[2], *omit,
                         *sensitivity, sensitivity.mean()]))
        passed &= daily.mean() >= 5 and min(*daily, rest, *omit) > TOL*1000
    return passed


def main(source, parent, csv, mat):
    if not __debug__:
        raise ValueError("Enable assertions")
    assert move((1, 3, 2, 6), (1, 2, 1, 3), "previous") == (1, 3, 2, 6)
    assert move((1, 3, 2, 6), (1, 2, 1, 3), "middle") == (1, 3, 4, 4)
    runner, model, speeds, data, records = get_panel(source, parent, Inputs(csv, mat))
    actual = reapply(runner, model, speeds, data)
    _, dates, x, m, signs, _, j, _, y, current, previous, *_ = data
    now = [pair[0][1].gaps for pair in records]
    ref = [pair[1][1].gaps for pair in records]
    moved = [move(g, h, "previous") for g, h in zip(now, ref)]
    flags = model["flags"]
    keep = np.array([flags(g) == flags(r) for g, r in zip(now, moved)])
    print("preserve B timing flags", *(int(sum(keep[dates == d])) for d in DAYS),
          "of 3 41 24, changes", int(sum(~keep)), "third 078 preserved", bool(keep[2]))
    value = lambda rows: np.array([np.log(float(r[3])/float(r[2])) for r in rows])
    w = .5**(data[16]/5)
    motion = signs[1]*m[:, 6]
    np.testing.assert_allclose(motion, np.sign(speeds[:, 1])*np.abs(speeds[:, 1]-speeds[:, 3]))
    np.testing.assert_allclose(value(now), current[:, 3], atol=TOL, rtol=0)
    np.testing.assert_allclose(value(ref), previous[:, 3], atol=TOL, rtol=0)
    np.testing.assert_allclose(value(moved), value(ref), atol=TOL, rtol=0)
    controls = {"actual": value(now), "previous": value(moved),
                "middle": value([move(g, h, "middle") for g, h in zip(now, ref)])}
    z = {k: (v-w*value(ref))*motion for k, v in controls.items()}
    np.testing.assert_allclose(z["actual"], x[:, 3]*motion, atol=TOL, rtol=0)
    error = {"speed": abs(j[:, 8]-y[:, 8])*1000}
    scalar = [dates.tolist(), [list(map(float, g)) for g in now],
              [list(map(float, g)) for g in ref], w.tolist(), motion.tolist(),
              j.tolist(), y.tolist()]
    supported = True
    worst = 0.
    for mode in controls:
        support = model["sign_support"](dates, signs[1])[1]
        for day in DAYS:
            select = dates != day
            wt = np.array([.5/np.count_nonzero(dates == tag) for tag in dates[select]])
            u = (controls[mode]-w*value(ref))[select]
            support &= (wt @ (u-wt@u)**2) > 1e-12
        for refit in ([False] if mode == "actual" else [False, True]):
            train = z[mode if refit else "actual"]
            path, missing = fit(runner, model, dates, j, y, train, z[mode])
            if refit and (not support or missing):
                supported = False
            assert not missing or refit
            for day in DAYS:
                fake = y.copy()
                fake[dates == day] += 11
                audit = fit(runner, model, dates, j, fake, train, z[mode])[0]
                np.testing.assert_array_equal(path[dates == day], audit[dates == day])
            if mode == "actual":
                np.testing.assert_allclose(path, actual, atol=TOL, rtol=0)
            cross = fourth_scalar.predict(*scalar, mode, refit)
            worst = max(worst, np.max(abs(path-cross)))
            assert worst < TOL
            key = mode + ("-refit" if refit else "")
            error[key] = abs(path-y[:, 8])*1000
            print(key, "supported", bool(support and not missing), "denominator failures", missing,
                  "ties vs actual", int(sum(abs(actual-path) <= TOL)))
    print("independent checks", 5*len(dates), "within 1e-7 mm", bool(worst*1000 < 1e-7))
    passed = report(dates, error, keep)
    print("support and gain criteria", bool(supported and passed))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
