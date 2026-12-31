"""FL256. Rebuild both clock grids and distinguish prospective from circular flags."""
from collections import Counter
from decimal import Decimal as D, getcontext
from hashlib import sha1, sha256
from itertools import pairwise
from pathlib import Path
import csv
import subprocess
import sys
from types import ModuleType
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

getcontext().prec = 60
SETUP = "120ce9b78e85e777c0417bff8ad4d4d3d0ca2fd7"
CASES = "1a28156cd6a5b1a9ccac7d61f1da27bb8401313f5cbd206f77fbe2cee381d5bb"
# Coordinates in 10 Hz ticks. Store an extra factor two for exact midpoints.
UNIT = 2*10**18
PARENT = {
    "2014-04-24": (
        (22, 12, 11, 1765),
        (.170660818, .171102741, .170244150, .169802228, .166616164, .176245269, .000883845),
        (-.001659136, -.003107357, -.004654452, .001522203, -.010456502, -.004329122),
        (.002345014, .005920998, .005842540, .006337261, .003135984, .004167289)),
    "2015-04-10": (
        (61, 25, 18, 12205),
        (.050409014, .054907192, .054955014, .050456836, .051175151, .058154034, .008963896),
        (-.004217514, -.004681347, -.005813657, -.004429207, -.007119385, -.012422362),
        (.005551005, .002339440, .005234184, .004495271,
         .003332337, .010987028)),
}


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


cfg = module(SETUP, "settings")
s06 = module(cfg.S06_READER, "s06")


class Call(NamedTuple):
    line: int
    start: D
    end: D

    def shorter(self, prev):
        return prev.end-prev.start-(self.end-self.start) > D(".004")


class Row(NamedTuple):
    tag: str
    recipient: str
    sign: int
    time: int
    current: Call
    previous: Call
    past: object


def read(argv):
    csv_path, folder = map(Path, argv)
    assert sha256(csv_path.read_bytes()).hexdigest() == cfg.S19A
    calls, depths = {k: [] for k in cfg.WEAR}, {}
    with csv_path.open(encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            tag = cfg.csv_tag.get(row["Tag"])
            if tag is None or row["Focal"] != "1.0" or D(row["nClicks"]) != 5:
                continue
            assert i not in cfg.FLAGS
            start = D(row["TsTo"])
            spaces = tuple(D(row[f"ICI{j}"]) for j in range(1, 5))
            assert min(spaces) > 0
            calls[tag].append((Call(i, start, start+sum(spaces)), spaces))
    assert sum(map(len, calls.values())) == 136
    for tag, digest in cfg.DIGESTS.items():
        file = folder/(tag+"prh10.mat")
        assert sha256(file.read_bytes()).hexdigest() == digest
        mat = loadmat(file, variable_names=["p", "fs"])
        assert mat["fs"].item() == 10
        depths[tag] = np.ravel(mat["p"]).astype(float)
    return calls, depths


def usable(tag, p, lo, hi):
    a, b = cfg.WEAR[tag]
    return (10*a <= lo <= hi < min(len(p), 10*b) and np.isfinite(p[lo:hi+1]).all()
            and not any(hi >= round(x*10)-10 and lo <= round(y*10)+10
                        for x, y in s06.FAULTS.get(tag, [])))


def select(pair, calls, depths):
    date, a, b, delay, radius = pair
    rows, exclusions = [], Counter()
    for c, r, sign in ((a, b, -1), (b, a, 1)):
        valid = []
        on, off = cfg.WEAR[c]
        for event, gaps in calls[c]:
            assert all(max(abs(u-v) for u, v in zip(gaps, other)) > D(".002")
                       for _, other in calls[r])
            if on <= event.start < event.end < off:
                valid.append(event)
            else:
                exclusions["wear"] += 1
        ordered = sorted(valid, key=lambda e: (e.end, e.line))
        prior = {e: next((q for q in reversed(ordered) if 0 <= e.start-q.end <= 60), None)
                 for e in valid}
        for event in valid:
            previous = prior[event]
            if previous is None:
                exclusions["no_prior"] += 1
                continue
            t = 10*(event.end+sign*D(delay)+1)
            assert int(t*UNIT/2) == t*UNIT/2
            j = int(t*UNIT)//UNIT
            i, edge = int(10*event.end), int(radius*10)
            if not usable(c, depths[c], i-104, i):
                exclusions["caller"] += 1
            elif not usable(r, depths[r], j-edge-104, j+edge):
                exclusions["history"] += 1
            elif not usable(r, depths[r], j+edge+1, j+edge+50):
                exclusions["followup"] += 1
            else:
                rows.append(Row(c, r, sign, int(t*UNIT), event, previous, prior[previous]))
    return sorted(rows, key=lambda row: (row.recipient, row.time, row.current.line)), exclusions


def flags(rows):
    current, prior, common, rotated, lag, origins = [], [], [], [], [], []
    for i, r in enumerate(rows):
        same = [j for j, z in enumerate(rows) if z.tag == r.tag]
        previous = same[same.index(i)-1]
        circ = rows[previous]
        current.append(r.current.shorter(r.previous))
        common.append(r.past is not None)
        prior.append(False if r.past is None else r.previous.shorter(r.past))
        rotated.append(circ.current.shorter(circ.previous))
        lag.append(False if previous >= i else rotated[-1])
        if previous >= i:
            origins.append("wrap")
        elif circ.current == r.previous:
            assert r.past == circ.previous and prior[-1] == lag[-1]
            origins.append("same")
        else:
            origins.append("other")
    return tuple(np.array(x) for x in (current, prior, common, rotated, lag, origins))


def probes(rows, radius):
    limit = int(radius*10)*UNIT
    cuts = {-limit, limit, 0}
    for row in rows:
        phase = (-row.sign*row.time) % UNIT
        cuts.update(k for k in range(-limit+phase, limit+1, UNIT))
    grid = sorted(cuts | {(a+b)//2 for a, b in pairwise(sorted(cuts))})
    ticks = np.array([[(r.time+r.sign*q)//UNIT for r in rows] for q in grid])
    return grid, ticks


def velocity(p, t):
    def depth(j):
        return np.sort(p[np.asarray(j)[..., None]-np.arange(5)], axis=-1)[..., 2]
    return (depth(t)-depth(t-50))/5


def arrays(rows, depths, ticks):
    caller = []
    b, y = [], []
    for k, r in enumerate(rows):
        i = int(r.current.end*10)
        a = depths[r.tag]
        caller.append((velocity(a, i)-velocity(a, i-50))/4)
        js, ix = np.unique(ticks[:, k], return_inverse=True)
        before, now, after = (velocity(depths[r.recipient], js+s) for s in (-50, 0, 50))
        b.append(((now-before)/4)[ix])
        y.append((after-now)[ix])
    b, y = np.array(b).T, np.array(y).T
    return y-b, np.array(caller)-b, y


def weights(tags, ticks):
    first = np.ones_like(ticks, dtype=bool)
    first[:, 1:] = (np.diff(ticks, axis=1) >= 50) | (tags[1:] != tags[:-1])
    k = np.arange(ticks.shape[1])[None, :]
    left = np.maximum.accumulate(np.where(first, k, 0), axis=1)
    final = np.column_stack((first[:, 1:], np.ones(len(first), bool)))
    right = np.minimum.accumulate(np.where(final, k+1, ticks.shape[1])[:, ::-1], axis=1)[:, ::-1]
    sizes = right-left
    n = first.sum(axis=1, keepdims=True)
    w = 1./(sizes*n)
    assert np.allclose(w.sum(axis=1), 1)
    return w, first/n, sizes, n[:, 0]


def fmt(v):
    return " ".join("%.9f" % x for x in v)


def analyze(day, rows, depths, radius, cases):
    (count, short, bursts, probes_expected), nom, low, high = PARENT[day]
    current, prior, common, rotated, lag, origin = flags(rows)
    grid, ticks = probes(rows, radius)
    j = grid.index(0)
    residual, delta, y = arrays(rows, depths, ticks)
    tags = np.array([r.recipient for r in rows])
    w, first, sizes, n = weights(tags, ticks)
    assert (len(rows), current.sum(), n[j], len(grid)) == (count, short, bursts, probes_expected)
    base = abs(residual)
    unit = abs(residual-delta/2)-base
    err = lambda bit: base+unit*bit
    slope = np.where(residual == 0, abs(delta), -np.sign(residual)*delta)
    parent = np.column_stack([(w*cost).sum(axis=1) for cost in
                              (base, err(current), err(True), err(~current),
                               err(rotated), abs(y), slope*current)])
    contrast = np.column_stack((parent[:, 1:2]-parent[:, [0, 2, 3, 4, 5]], parent[:, 6]))
    assert np.max(abs(np.array([parent[j], contrast.min(0), contrast.max(0)])-
                      np.array([nom, low, high]))) < .00000000051
    for i, r in enumerate(rows):
        cases.append(f"case {r.tag} {r.previous.line} {r.current.line} {int(current[i])} "+
                     fmt([base[j, i], err(current)[j, i]]))
    result = []
    print(day, "origins wrap same other")
    for kind in ("wrap", "same", "other"):
        take = origin == kind
        gap = (w[:, take]*(err(current)-err(rotated))[:, take]).sum(axis=1)
        print(kind, take.sum(), "current minus rotated", fmt([gap[j], gap.min(), gap.max()]))
    print("rotated disagrees with prior", sum(rotated != prior))
    for name, take in (("all", np.ones(count, bool)), ("triple", common)):
        assert any(take)
        weight, early, _, totals = weights(tags[take], ticks[:, take])
        indices = (np.cumsum(early > 0, axis=1)-1)
        diff = (current != prior) & take
        active = [len(set(row[diff[take]])) for row in indices]
        print(day, name, "N current-only prior-only", take.sum(),
              sum(current & diff), sum(prior & diff), "bursts nominal range", totals[j],
              min(totals), max(totals), "discordant bursts", active[j], min(active), max(active))
        averages = []
        for wt in (weight, early):
            scores = np.column_stack([(wt*cost[:, take]).sum(axis=1) for cost in
                                      (base, err(current), err(prior), err(True), err(rotated), err(lag))])
            gain = scores[:, [0, 1, 3]]-scores[:, 2:3]
            print("all" if wt is weight else "first", "MAE", fmt(scores[j]))
            print("gain low", fmt(gain.min(0)), "high", fmt(gain.max(0)))
            averages.append((scores[j], gain.min(0), gain.max(0)))
        result.append(averages[0])
    return result


def main(args):
    calls, depths = read(args)
    cases, both, losses = [], [], Counter()
    print("MAE own current prior always rotated lag")
    print("prior gains vs own current always")
    for pair in cfg.PAIRS:
        rows, excluded = select(pair, calls, depths)
        print(pair[0], sorted(excluded.items()))
        losses.update(excluded)
        if rows:
            both.append(analyze(pair[0], rows, depths, pair[-1], cases))
    assert losses == Counter(wear=15, no_prior=14, history=24)
    assert len(cases) == 83 and sha256("\n".join(sorted(cases)).encode()).hexdigest() == CASES
    for name, parts in zip(("all", "triple"), zip(*both)):
        mean, lo, hi = [np.mean(s, axis=0) for s in zip(*parts)]
        print("mean", name, fmt(mean))
        print("mean low", fmt(lo), "high", fmt(hi))
    print("parent exclusions, case hashes and clock envelopes verified")


if __name__ == "__main__":
    main(sys.argv[1:])
