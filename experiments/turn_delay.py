"""Independent reproduction and two extra checks on S19A. See turn-delay-plan.md."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import median

import numpy as np

SEED = 202612315
EXPECTED = [
    "P1 17 1118 8 -0.0602 0.2736 -0.1626 0.0389",
    "G1 15 442 8 -0.1426 0.1550 -0.3245 0.0335",
    "G2 17 813 8 -0.0663 0.2246 -0.1695 0.0305",
    "G3 13 370 9 0.0581 0.5145 -0.1200 0.2105",
    "G4 17 1011 9 -0.0611 0.2652 -0.1642 0.0396",
]


@dataclass
class Call:
    role: str
    t: float
    length: float
    focal: float
    count: int
    pulse: float

    @property
    def end(self):
        return self.t + self.length


@dataclass
class Turn:
    recording: str
    bout: str
    a: Call
    b: Call
    last: Call | None
    overlap: bool

    @property
    def gap(self):
        return self.b.t - self.a.end

    @property
    def direction(self):
        return self.recording, self.bout, self.a.role, self.b.role


def value(text):
    try:
        f = float(text)
        return f if math.isfinite(f) else math.nan
    except ValueError:
        return math.nan


def turns(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    with path.open(encoding="utf-8-sig", newline="") as f:
        data = [{k: v.strip() for k, v in r.items()} for r in csv.DictReader(f)]
    tags = defaultdict(Counter)
    for r in data:
        if r["Tag"] and r["Date"]:
            tags[r["Date"]][r["Tag"]] += 1
    chosen = {d: min(c, key=lambda t: (-c[t], t)) for d, c in tags.items()}
    sequences = defaultdict(list)
    for r in data:
        if chosen.get(r["Date"]) != r["Tag"] or not all(r[k] for k in ("REC", "Bout", "Whale")):
            continue
        t, length = value(r["TsTo"]), value(r["Duration"])
        if not math.isfinite(t) or not length > 0:
            continue
        ipi = [v for j in range(1, 41) if 2 <= (v := value(r[f"IPI{j}"])) <= 9]
        sequences[r["Date"], r["REC"], r["Bout"]].append(
            Call(r["Whale"], t, length, value(r["Focal"]), len(ipi), median(ipi) if ipi else math.nan))
    result = defaultdict(list)
    for (d, rec, bout), calls in sorted(sequences.items()):
        calls.sort(key=lambda c: c.t)
        last = {}
        furthest = -math.inf
        for a, b in zip(calls, calls[1:]):
            if a.role != b.role and a.count and 0 < b.t - a.end <= 5:
                result[d].append(Turn(rec, bout, a, b, last.get(b.role), furthest > b.t))
            last[a.role] = a
            furthest = max(furthest, a.end)
    return result


def ranks(a):
    _, inverse, size = np.unique(a, return_inverse=True, return_counts=True)
    return (np.cumsum(size) - .5 * (size-1))[inverse]


def rho(cases):
    return np.corrcoef(ranks([v.a.pulse for v in cases]), ranks([v.gap for v in cases]))[0, 1]


def select(data, keep):
    out = {}
    for d in sorted(data):
        picked = [t for t in data[d] if keep(t)]
        if len(picked) >= 6 and np.isfinite(rho(picked)):
            out[d] = picked
    return out


def anchor(data):
    print("spec dates turns positive mean tail lo95 hi95")
    filters = [lambda v: True, lambda v: v.gap <= 2, lambda v: v.recording != "sw061b00",
               lambda v: v.b.focal == 1, lambda v: v.a.count >= 4]
    for i, test in enumerate(filters):
        panel = select(data, test)
        stat = np.array([rho(group) for group in panel.values()])
        rows = sum(panel.values(), [])
        u = len(stat)
        rng = np.random.default_rng(SEED + 100*i)
        simulated = (rng.choice([-1., 1.], (10000, u)) * stat).mean(axis=1)
        p = (1 + (abs(simulated) >= abs(stat.mean())-1e-15).sum()) / 10001
        lo, hi = np.percentile(stat[rng.integers(u, size=(5000, u))].mean(1), [2.5, 97.5])
        label = "P1" if not i else f"G{i}"
        line = f"{label} {u} {len(rows)} {(stat>0).sum()} {stat.mean():.4f} {p:.4f} {lo:.4f} {hi:.4f}"
        print(line)
        assert line == EXPECTED[i], EXPECTED[i]
        print("  previous B", sum(r.last is not None for r in rows),
              "prior row still active", sum(r.overlap for r in rows))


def shuffle(panel, blocked, offset):
    movable = 0
    permutations = []
    for i, group in enumerate(panel.values()):
        x = np.array([t.a.pulse for t in group])
        by = defaultdict(list)
        for j, t in enumerate(group):
            by[t.direction if blocked else ()].append(j)
        sets = [np.array(by[key]) for key in sorted(by)]
        movable += sum(len(k) for k in sets if np.ptp(x[k]) > 0)
        rng = np.random.default_rng(SEED + offset + i)
        perm = np.tile(np.arange(len(x)), (200, 1))
        for row in perm:
            for k in sets:
                row[k] = rng.permutation(k)
        for k in sets:
            assert np.all(np.sort(perm[:, k], axis=1) == k)
        permutations.append(perm)
    return movable, permutations


def shuffles(panel):
    actual = np.mean([rho(g) for g in panel.values()])
    print("G4 rows", sum(map(len, panel.values())), "dates", len(panel), "rho", f"{actual:.6f}")
    for blocked in [False, True]:
        movable, indices = shuffle(panel, blocked, 999)
        rows = []
        for cases, ix in zip(panel.values(), indices):
            x = ranks([t.a.pulse for t in cases])
            y = ranks([t.gap for t in cases])
            x -= x.mean()
            y -= y.mean()
            rows.append((x[ix] @ y) / (np.linalg.norm(x) * np.linalg.norm(y)))
        null = np.mean(rows, axis=0)
        tail = (1 + (abs(null) >= abs(actual)-1e-15).sum()) / 201
        print("role" if blocked else "date", "movable", movable, "shuffle_mean lo95 hi95 tail",
              *(f"{v:.6f}" for v in (null.mean(), *np.percentile(null, [2.5, 97.5]), tail)))


def prediction(x, y, dates, check=True):
    out = np.zeros_like(y)
    counts = np.bincount(dates)
    for day in range(len(counts)):
        learn = dates != day
        weights = 1.0 / counts[dates[learn]]
        weights /= weights.sum()
        mu = weights @ x[learn]
        scale = np.sqrt(weights @ ((x[learn] - mu)**2))
        z = (x - mu) / np.where(scale > 1e-12, scale, np.inf)
        center = weights @ y[learn]
        lhs = z[learn].T * weights
        coef = np.linalg.solve(lhs @ z[learn] + .01 * np.eye(x.shape[1]), lhs @ (y[learn] - center))
        out[~learn] = center + z[~learn] @ coef
    if check:
        from tdh_verify import predict
        assert np.max(abs(out - predict(x, y, dates))) < 1e-10
    return out


def eligible(t):
    return (t.recording != "sw061b00" and t.a.count >= 4 and not t.overlap
            and t.last is not None and t.last.count > 0 and t.last.end < t.a.t
            and t.a.focal in (0, 1) and t.b.focal in (0, 1))


def forecast(data):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    candidates = {d: [t for t in data[d] if eligible(t)] for d in sorted(data)}
    sample = {d: rows for d, rows in candidates.items() if len(rows) >= 6}
    n = len(sample)
    print("eligible before date minimum", sum(map(len, candidates.values())),
          "retained", sum(map(len, sample.values())), "dates", n)
    if n < 6:
        print("insufficient")
        return
    rows = sum(sample.values(), [])
    dates = np.repeat(np.arange(n), list(map(len, sample.values())))
    y = np.log([t.gap for t in rows])
    z = np.array([t.a.pulse for t in rows])
    x = np.array([[math.log(t.a.end - t.last.end), math.log(t.last.length),
                   t.last.pulse, t.a.focal, t.b.focal, math.log(t.a.length)] for t in rows])
    def err(truth, pred):
        return np.bincount(dates, weights=(truth - pred)**2)/np.bincount(dates)

    def compare(base, full):
        return 100*(1 - full.sum(-1)/base.sum(-1))

    def losses(truth):
        return [err(truth, prediction(m, truth, dates)) for m in (x, np.column_stack([x, z]))]
    a, b = losses(y)
    result = compare(a, b)
    mask = np.random.default_rng(4114).integers(n, size=(4000, n))
    ci = np.percentile(compare(a[mask], b[mask]), [2.5, 97.5])
    deleted = 100*(1 - (b.sum()-b)/(a.sum()-a))
    print("equal-date MSE history and augmented", f"{a.mean():.8f}", f"{b.mean():.8f}")
    print("wins", int((a>b).sum()), "gain, paired95 and drop-one range",
          *(f"{v:+.6f}" for v in (result, *ci, min(deleted), max(deleted))))
    movable, ix = shuffle(sample, True, 41140)
    null = []
    for i in range(200):
        vals = np.concatenate([np.array([t.a.pulse for t in group])[perm[i]]
                               for perm, group in zip(ix, sample.values())])
        pred = prediction(np.column_stack([x, vals]), y, dates, check=False)
        null.append(compare(a, err(y, pred)))
    beats = int((np.asarray(null)<result).sum())
    print("movable", movable, "beats", beats, "of 200, shuffle 99th", f"{np.percentile(null, 99):+.6f}")
    assert max(v.max() for v in losses(np.ones_like(y))) < 1e-20
    plant = compare(*losses(y + .25*(z-z.mean())))
    print("constant check and independent fits passed, planted gain", f"{plant:+.6f}",
          "increase >= 2", bool(plant-result >= 2))
    print("passes", bool(result >= 2 and ci[0] > 0 and min(deleted) > 0 and beats > 198))


if __name__ == "__main__":
    mode, path = sys.argv[1:]
    data = turns(Path(path))
    if mode == "anchor":
        anchor(data)
    elif mode == "shuffle":
        shuffles(select(data, lambda t: t.a.count >= 4))
    elif mode == "forecast":
        forecast(data)
    else:
        raise SystemExit("expected anchor, shuffle or forecast")
