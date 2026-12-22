"""Forecast steep descent from level on the fifth mark of a companion coda."""
import argparse
from collections import Counter, namedtuple
import csv
from decimal import Decimal, ROUND_CEILING
from hashlib import file_digest
from pathlib import Path
import runpy

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter
from scipy.special import expit

PIN = "d4dd5a9899f484df29181ff63cf709601c229a7f4567f204458dff20c8148d02"
MANIFEST = "22931c77bcf00976247151a5b4a101c7d02e194cbf605ec43a787d245cac0645"
FLAGS = {"061b": 26830, "078a": 35600, "085a": 34260,
         "090b": 32485, "119a": 33470, "119b": 31620}
Case = namedtuple("Case", "day tag row t x cue past known y")


def verify(path, digest):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(path.name)


def sources(args):
    script = args.code/"w02_companions.py"
    manifest = args.code/"w02-companions.sha256"
    verify(script, PIN)
    verify(manifest, MANIFEST)
    m = runpy.run_path(str(script))
    files = {}
    for line in manifest.read_text(encoding="utf8").splitlines():
        digest, entry = line.split()
        filename = Path(entry).name
        if entry.startswith("S01/"):
            verify(args.dialogues, digest)
        else:
            path = next(d/filename for d in args.sensors if (d/filename).is_file())
            verify(path, digest)
            files[filename.removesuffix("prh10.mat")] = path
    assert len(files) == 20 and set(files) == set(m["TAGS"])
    with args.dialogues.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    # Map exact names to local paths while keeping the original audit intact.
    depth_series = m["depth_series"]
    code = m["wearer_calls"].__globals__
    code["depth_series"] = lambda path: depth_series(files[path.name.removesuffix("prh10.mat")])
    wear = m["wearer_calls"](rows, Path("."))
    sample = m["companion_rows"](rows, wear)
    counts = [m["share"](sample, k) for k in ("desc", "level")]
    early = sum(o["before"] for o in sample)
    print("H8", *counts, early, m["diff"](sample))
    assert (counts, early) == ([(332, 136), (645, 70)], 499)
    return m, rows, files


def grid(t):
    return int((10*t).to_integral_value(rounding=ROUND_CEILING))


def calls(m, rows, tag):
    for line, r in enumerate(rows, 2):
        if r["REC"][:6] != "sw"+tag or r["Whale"] == "1" or int(r["nClicks"]) < 5:
            continue
        gaps = [Decimal(r[f"ICI{k}"]) for k in range(1, 5)]
        if not all(x.is_finite() and x > 0 for x in gaps):
            continue
        onset = Decimal(r["TsTo"])
        if not onset.is_finite():
            continue
        elapsed = sum(gaps)
        yield grid(onset+elapsed), line, grid(onset), np.log(float(elapsed)), int(m["is_regular"](r))


def motion(path):
    d = loadmat(path, squeeze_me=True, variable_names=["p", "pitch", "fs"])
    assert d["fs"] == 10
    raw = np.asarray(d["p"], float)
    raw[0] = raw[1]
    depth = np.roll(median_filter(raw, 5, mode="nearest"), 2)
    depth[:4] = np.nan
    pitch = np.degrees(np.asarray(d["pitch"], float))
    assert len(depth) == len(pitch)
    return depth, pitch


def observe(m, rows, name, path):
    tag = name[-4:]
    depth, pitch = motion(path)
    end = len(depth)
    if tag in FLAGS:
        end = min(end, 10*(FLAGS[tag]-30))
    if tag == "078c":
        end = min(end, 163463)

    def covered(a, b):
        return (4 <= a <= b < end and
                not (tag == "091a" and a <= 64470 and b >= 64170) and
                np.isfinite(depth[a:b+1]).all() and np.isfinite(pitch[a:b+1]).all())

    def features(i):
        return (depth[i-10]-depth[i-60])/5, pitch[i-50:i].mean()

    def state(i):
        return m["state"](*features(i))

    def sustained(t, start, stop):
        streak = 0
        for k in range(start, stop+1):
            streak = streak+1 if state(t+10*k) == "desc" else 0
            if streak >= 3:
                return True
        return False

    modes = {"primary": 300, "spaced": 600, "onset": 300, "no-prior": 300}
    last = {k: -10**10 for k in modes}
    for i, line, onset, pace, regular in sorted(calls(m, rows, tag)):
        if not covered(i-400, i) or state(i) != "level":
            continue
        past = sustained(i, -30, -7)
        x = (depth[i], *features(i), depth[i]-depth[i-300], *features(i-100), pace)
        for mode, duration in modes.items():
            if i-last[mode] < duration or (mode == "no-prior" and past):
                continue
            if mode == "onset" and (not covered(onset-60, onset) or state(onset) != "level"):
                continue
            last[mode] = i
            ok = covered(i, i+300)
            y = int(sustained(i, 7, 30)) if ok else -1
            yield mode, Case(name[:-1], tag, line, i, x, regular, int(past), ok, y)


def fit(x, y):
    reg = np.ones(x.shape[1])
    reg[0] = .01
    b = np.zeros(x.shape[1])

    def objective(v):
        z = x@v
        return (np.logaddexp(0, z)-y*z).sum()+.5*(reg*v)@v

    for _ in range(100):
        p = expit(x@b)
        g = x.T@(p-y)+reg*b
        if max(abs(g)) < 1e-8:
            return b
        h = (x.T*(p*(1-p)))@x+np.diag(reg)
        step = np.linalg.solve(h, g)
        scale = 1.
        while objective(b-scale*step) > objective(b)-1e-4*scale*(g@step)+1e-12:
            scale *= .5
            if scale < 1e-12:
                raise ArithmeticError("step")
        b -= scale*step
    raise ArithmeticError("fit")


def score(mode, accepted):
    rows = [r for r in accepted if r.known]
    print("counts", mode, len(accepted), len(rows),
          sorted(Counter((r.cue, r.y) for r in accepted).items()))
    if not rows:
        return
    x = np.array([r.x for r in rows])
    y = np.array([r.y for r in rows])
    cue = np.array([r.cue for r in rows])
    day = np.array([r.day for r in rows])
    past = np.array([r.past for r in rows])
    print("observed", mode, "regular positives/total, previous steep",
          *(int(n) for marker in (1, 0) for n in
            (y[cue == marker].sum(), (cue == marker).sum(), past[cue == marker].sum())))
    if len(set(day)) < 2:
        return
    losses, slopes, mixed, support = [], [], [], 0
    for held in sorted(set(day)):
        use = day == held
        std = x[~use].std(axis=0)
        std[std < 1e-10] = 1.
        z = np.column_stack([np.ones(len(rows)), (x-x[~use].mean(axis=0))/std, cue])
        loss = []
        for k in (7, 8, 9):
            b = fit(z[~use, :k], y[~use])
            loss.append(((y[use]-expit(z[use, :k]@b))**2).mean())
        losses.append(loss)
        slopes.append(b[-1])
        mixed.append(len(set(cue[use])) == 2)
        support += int(mixed[-1] and y[use].sum() > 0)
        if mode == "primary":
            print("date", held, int(use.sum()), int(cue[use].sum()), int(y[use].sum()),
                  int(y[use]@cue[use]), *(round(float(v), 8) for v in [*loss, b[-1]]))
    means = np.mean(losses, axis=0)
    diff = np.array(losses)[:, 1]-np.array(losses)[:, 2]
    omit = (diff.sum()-diff)/(len(diff)-1)
    wins = int(((diff > 0) & np.array(mixed)).sum())
    positive = int((np.array(slopes) > 0).sum())
    enough = sum(y) >= 20 and min(sum(y[cue == k]) for k in (0, 1)) >= 5 and support >= 4
    ok = (positive*2 > len(slopes) and means[2] <= .99*min(means[:2])
          and 2*wins > sum(mixed) and min(omit) > 0)
    print("result", mode, len(diff), support, positive, sum(mixed), wins,
          *(round(float(v), 9) for v in [*means, diff.mean(), min(omit), max(omit)]),
          "pass" if enough and ok else "fail" if enough else "inconclusive")


def main(args):
    m, rows, files = sources(args)
    by_rule = {k: [] for k in ("primary", "spaced", "onset", "no-prior")}
    for name, path in sorted(files.items()):
        for mode, row in observe(m, rows, name, path):
            by_rule[mode].append(row)
    for mode, decisions in by_rule.items():
        score(mode, decisions)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("code", type=Path)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("sensors", type=Path, nargs="+")
    main(parser.parse_args())
