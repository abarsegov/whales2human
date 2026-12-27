"""Review of #4135 and a conditional forecast. Frozen in turn-tempo-plan.md."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np

SEED = 202612355
EXPECTED = [
    "P1 17 1149 15 0.3680 0.0007 0.2168 0.5058",
    "G1 15 462 13 0.3961 0.0012 0.2211 0.5579",
    "G2 17 834 14 0.3519 0.0012 0.1924 0.4996",
    "G3 13 382 11 0.3065 0.0297 0.0739 0.5198",
    "G4 17 1149 6 -0.0570 0.2517 -0.1499 0.0289",
]


@dataclass(frozen=True)
class Call:
    t: float
    length: float
    role: str
    n: int
    focal: bool

    @property
    def end(self):
        return self.t + self.length

    @property
    def interval(self):
        return self.length / (self.n - 1)


@dataclass
class Turn:
    rec: str
    bout: str
    a: Call
    b: Call
    past: tuple

    @property
    def direction(self):
        return self.rec, self.bout, self.a.role, self.b.role


def turns(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = [{k: v.strip() for k, v in r.items()} for r in csv.DictReader(f)]
    counts = defaultdict(Counter)
    for r in rows:
        if r["Date"] and r["Tag"]:
            counts[r["Date"]][r["Tag"]] += 1
    tags = {d: min(c, key=lambda a: (-c[a], a)) for d, c in counts.items()}
    seq = defaultdict(list)
    for r in rows:
        d, rec, bout, role = (r[k] for k in ("Date", "REC", "Bout", "Whale"))
        if r["Tag"] != tags.get(d) or not (rec and bout and role):
            continue
        try:
            t, length = float(r["TsTo"]), float(r["Duration"])
        except ValueError:
            continue
        if math.isfinite(t) and math.isfinite(length) and length > 0:
            seq[d, rec, bout].append(
                Call(t, length, role, round(float(r["nClicks"])), r["Focal"] in ("1", "1.0")))
    out = defaultdict(list)
    for (d, rec, bout), calls in sorted(seq.items()):
        calls.sort(key=lambda c: c.t)
        for i, (a, b) in enumerate(zip(calls, calls[1:])):
            if a.role != b.role and min(a.n, b.n) >= 3 and 0 < b.t - a.end <= 5:
                prior = tuple(c for c in calls[:i] if c.n >= 3 and c.end <= a.t)
                out[d].append(Turn(rec, bout, a, b, prior))
    return out


def ranks(v):
    _, index, size = np.unique(v, return_inverse=True, return_counts=True)
    z = (np.cumsum(size) - (size - 1) / 2)[index]
    return z - np.mean(z)


def inputs(group):
    return [t.a.interval for t in group], [t.b.interval for t in group]


def vectors(group):
    x, y = map(ranks, inputs(group))
    return x, y, np.linalg.norm(x) * np.linalg.norm(y)


def select(data, rule=lambda r: True):
    for i, d in enumerate(sorted(data)):
        rows = [t for t in data[d] if rule(t)]
        if len(rows) >= 6 and vectors(rows)[2] > 0:
            yield i, d, rows


def groups(keys):
    ids = defaultdict(list)
    for j, k in enumerate(keys):
        ids[k].append(j)
    return [np.array(ids[k]) for k in sorted(ids)]


def rec_means(i, rows):
    x, y, norm = vectors(rows)
    blocks = groups([t.rec for t in rows])
    rng = np.random.default_rng(SEED + 999 + i)
    samples = np.empty((200, len(x)))
    for z in samples:
        for ids in blocks:
            z[ids] = rng.permutation(x[ids])
    return samples @ y / norm


def anchor(data):
    print("spec dates turns positive mean tail lo95 hi95 as_printed")
    rules = [lambda t: True, lambda t: t.b.t - t.a.end <= 2, lambda t: t.rec != "sw061b00",
             lambda t: t.b.focal, lambda t: True]
    for j, keep in enumerate(rules):
        vals, n = [], 0
        for i, _, rows in select(data, keep):
            x, y, norm = vectors(rows)
            vals.append(x @ y / norm - (rec_means(i, rows).mean() if j == 4 else 0))
            n += len(rows)
        a = np.array(vals)
        u = len(a)
        rng = np.random.default_rng(SEED + 100 * j)
        sim = (rng.choice([-1., 1.], (10000, u)) * a).mean(1)
        tail = (1 + (abs(sim) >= abs(a.mean()) - 1e-15).sum()) / 10001
        lo, hi = np.percentile(a[rng.integers(u, size=(5000, u))].mean(1), [2.5, 97.5])
        label = "P1" if j == 0 else f"G{j}"
        line = f"{label} {u} {n} {(a>0).sum()} {a.mean():.4f} {tail:.4f} {lo:.4f} {hi:.4f}"
        print(line, line == EXPECTED[j])
    print("date_index rows REC bouts_by_REC movable_A unique_calls")
    for i, _, rows in select(data):
        by = groups([t.rec for t in rows])
        x = vectors(rows)[0]
        counts = sorted(len({rows[j].bout for j in idx}) for idx in by)
        print(i, len(rows), len(by), dict(Counter(counts)),
              sum(len(idx) for idx in by if np.ptp(x[idx]) > 0),
              len({id(c) for t in rows for c in (t.a, t.b)}))


def checker():
    from importlib.util import spec_from_file_location, module_from_spec
    spec = spec_from_file_location("independent", Path(__file__).with_name("ttp_verify.py"))
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def blocked_moments(rows, keys):
    x, y, norm = vectors(rows)
    xp = np.empty_like(x)
    v, mobile = 0., 0
    for ids in groups(keys):
        n = len(ids)
        a, b = x[ids], y[ids]
        xp[ids] = a.mean()
        if n > 1:
            v += (a @ a - a.sum()**2/n) * (b @ b - b.sum()**2/n) / (n - 1)
            mobile += n if np.ptp(a) > 0 else 0
    return np.array([x @ y / norm, xp @ y / norm, v / norm**2]), mobile


def decompose(data):
    verify = checker()
    for kind in ("REC", "direction"):
        parts, count = [], 0
        random_mean = []
        print(kind, "date_index observed expected residual sd movable")
        for i, _, rows in select(data):
            keys = [r.rec if kind == "REC" else r.direction for r in rows]
            res, n = blocked_moments(rows, keys)
            assert np.allclose(res, verify.moments(*inputs(rows), keys), rtol=0, atol=1e-12)
            a, b, v = res
            print(i, f"{a:.6f} {b:.6f} {a-b:.6f} {math.sqrt(v):.6f}", n)
            parts.append(res)
            count += n
            if kind == "REC":
                random_mean.append(rec_means(i, rows).mean())
        a, b, v = np.array(parts).T
        d = a - b
        m = len(d)
        minus = (d.sum() - d) / (m - 1)
        signs = np.zeros(1)
        for value in d:
            signs = np.r_[signs + value, signs - value]
        p = np.mean(abs(signs) >= abs(d.sum()) - 1e-12)
        print(kind, "movable", count, "positive", sum(d > 0), "of", m,
              f"observed={a.mean():.8f} expected={b.mean():.8f} adjusted={d.mean():.8f}",
              f"sd_shuffle={math.sqrt(v.sum())/m:.8f} exact_sign_tail={p:.8f}")
        print("leave_one_out", " ".join(f"{t:.6f}" for t in minus))
        if random_mean:
            print(f"seeded_mean={np.mean(random_mean):.8f} mc_se={math.sqrt(v.sum()/200)/m:.8f}")
    print("Independent blocked moments agree on both partitions of each day.")


def history(t):
    a = next((c for c in reversed(t.past) if c.role == t.a.role), None)
    b = next((c for c in reversed(t.past) if c.role == t.b.role), None)
    if a is None or b is None:
        return None
    values = []
    for c in (a, b):
        values.extend([math.log(c.interval), math.log(c.n), math.log1p(t.a.t - c.end)])
    values.extend([np.mean([math.log(c.interval) for c in t.past[-4:]]), math.log(t.a.n)])
    return values


def design(data):
    X, y, z, days, block = [], [], [], [], []
    print("date_index after_REC_screen with_history included")
    for i, _, rows in select(data):
        eligible = [t for t in rows if t.rec != "sw061b00"]
        pairs = [(t, history(t)) for t in eligible]
        used = [(t, h) for t, h in pairs if h is not None]
        print(i, len(eligible), len(used), int(len(used) >= 6))
        if len(used) < 6:
            continue
        for t, h in used:
            X.append(h)
            z.append(math.log(t.a.interval))
            y.append(math.log(t.b.interval))
            days.append(i)
            block.append((i,) + t.direction + (t.a.n,))
    return np.array(X), np.array(y), np.array(z), np.array(days), groups(block)


def fit(X, y, dates, verify=None):
    pred = np.empty_like(y)
    losses = []
    for d in np.unique(dates):
        mask = dates == d
        train, target = X[~mask], y[~mask]
        center, scale = train.mean(0), train.std(0)
        scale[scale == 0] = 1
        z = (train - center) / scale
        coef = np.linalg.solve(z.T @ z + 10 * np.eye(z.shape[1]), z.T @ (target - target.mean()))
        pred[mask] = target.mean() + ((X[mask] - center) / scale) @ coef
        losses.append(np.mean((pred[mask] - y[mask])**2))
    if verify is not None:
        check = verify.held(X, y, dates)
        assert np.max(abs(pred - check)) < 1e-10
    return np.array(losses)


def gain(a, b):
    return 100 * (1 - b/a)


def forecast(data):
    X, y, z, dates, blocks = design(data)
    m = len(np.unique(dates))
    print("turns", len(dates), "dates", m, "blocks", len(blocks),
          "movable", sum(len(idx) for idx in blocks if np.ptp(z[idx]) > 0))
    if m < 6:
        print("Insufficient dates")
        return
    verify = checker()
    full = np.column_stack([X, z])
    base, new = [fit(f, y, dates, verify) for f in (X, full)]
    constant = fit(np.column_stack([X, np.ones(len(y))]), y, dates, verify)
    assert np.allclose(base, constant, rtol=0, atol=1e-12)
    score = gain(base.mean(), new.mean())
    minus = gain(base.sum() - base, new.sum() - new)
    sample = np.random.default_rng(4135).integers(m, size=(4000, m))
    low, high = np.percentile(gain(base[sample].mean(1), new[sample].mean(1)), [2.5, 97.5])
    print(f"loss {base.mean():.9f} {new.mean():.9f} gain_pct={score:.6f}",
          f"boot95=[{low:.6f},{high:.6f}] days_won={(new<base).sum()}/{m}")
    print("date_index baseline augmented pct_after_deletion")
    for i, a, b, c in zip(np.unique(dates), base, new, minus):
        print(i, f"{a:.9f} {b:.9f} {c:.6f}")
    rng = np.random.default_rng(41350)
    controls = []
    for _ in range(200):
        fake = z.copy()
        for idx in blocks:
            fake[idx] = rng.permutation(z[idx])
        controls.append(gain(base.mean(), fit(np.column_stack([X, fake]), y, dates).mean()))
    wins = sum(score > a for a in controls)
    print("beat", wins, "of 200", "shuffle p2.5 p50 p97.5",
          " ".join(f"{v:.6f}" for v in np.percentile(controls, [2.5, 50, 97.5])))
    a, b = [fit(f, y + .5 * z, dates, verify).mean() for f in (X, full)]
    print(f"plant_gain_pct={gain(a,b):.6f} above_two={gain(a,b)>2}")
    print("Independent predictions and constant control pass.")
    print("clears_all_gates", bool(score >= 2 and min(minus) > 0 and low > 0 and wins > 198))


def split(data):
    verify = checker()
    pieces = []
    signs = Counter()
    print("date_index bout pair direction total two_way_blocks")
    for i, _, rows in select(data):
        x, y, den = vectors(rows)
        rec = [t.rec for t in rows]
        bout = [t.direction[:2] for t in rows]
        pair = [(t.rec, t.bout, *sorted((t.a.role, t.b.role))) for t in rows]
        direct = [t.direction for t in rows]
        levels = [rec, bout, pair, direct]
        expect = [verify.moments(*inputs(rows), keys)[1] for keys in levels]
        change = []
        count = 0
        for parent, child in zip(levels, levels[1:]):
            delta = 0.
            for idx in groups(parent):
                parts = [idx[k] for k in groups([child[j] for j in idx])]
                u, v = x[idx].mean(), y[idx].mean()
                q = sum(len(k) * (x[k].mean()-u) * (y[k].mean()-v) for k in parts)
                if child is direct and len(parts) > 1:
                    a, b = parts
                    dx = x[a].mean() - x[b].mean()
                    dy = y[a].mean() - y[b].mean()
                    assert abs((q-len(a)*len(b)/len(idx)*dx*dy)/den) < 1e-12
                    signs[int(np.sign(dx*dy))] += 1
                    count += 1
                delta += q / den
            change.append(delta)
        assert np.allclose(change, np.diff(expect), rtol=0, atol=1e-12)
        pieces.append(change + [sum(change)])
        print(i, " ".join(f"{v:.7f}" for v in pieces[-1]), count)
    a = np.array(pieces)
    print("two_way", sum(signs.values()), "negative", signs[-1], "zero", signs[0], "positive", signs[1])
    print("component equal_day minimum_after_deletion maximum_after_deletion")
    for title, c in zip(("bout", "pair", "direction", "total"), a.T):
        minus = (c.sum() - c) / (len(c) - 1)
        print(title, f"{c.mean():.8f} {minus.min():.8f} {minus.max():.8f}")
    print(f"direction_share_of_net_change={a[:,2].mean()/a[:,3].mean():.6f}")
    print("Independent expectation differences and two-way products agree.")


if __name__ == "__main__":
    mode, path = sys.argv[1:]
    data = turns(Path(path))
    if mode == "anchor":
        anchor(data)
    elif mode == "moments":
        decompose(data)
    elif mode == "forecast":
        forecast(data)
    elif mode == "split":
        split(data)
    else:
        raise SystemExit("expected anchor, moments, forecast or split")
