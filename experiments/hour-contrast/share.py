"""REF29-03. Keep every forecast. Change one date's mass and verify influence."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from collections import Counter
import numpy as np

import cases
from cases import F
from crossed import from_cases, results
from joint import Design
from omit import Table, DEV

FEB = "bleAMAR38420190208"
JUN = "bleAMAR38420190616"


def swap(dev, test, kind):
    days, x = from_cases(dev)
    _, y = from_cases(test)
    j = list(days).index(FEB)
    n = len(days)
    r = len({c.rec for c in dev if c.day == FEB})
    nr = len({c.rec for c in dev})
    assert (n, nr) == (18, 96)
    print(kind, f"shares original R {r}/{nr}, original D 1/{n}")
    sums = x.sum(axis=0)
    flags = []
    for u, label, new_share in ((0, "R", 1/n), (1, "D", r/nr)):
        old = r/nr if u == 0 else 1/n
        factor = new_share * (1 - old) / ((1 - new_share) * old)
        tr = np.stack([sums[u], sums[u] + (factor - 1) * x[j, u]])
        gains, coeffs = results(tr[None], y.sum(0, keepdims=True))
        g = gains[0].reshape(2, 2)
        flags.append(np.all(g[0] * g[1] < 0))
        # Independent enumeration. Each recording or day initially counts once.
        fit = Design(dev, ("rec", "day")[u])
        hit = np.array([c.day == FEB for c in dev])[fit.g]
        a = fit.weight.copy()
        a[hit] *= new_share / a[hit].sum()
        a[~hit] *= (1 - new_share) / a[~hit].sum()
        np.testing.assert_allclose(a[hit].sum(), new_share)
        fit.weight = a
        b = [fit.solve(list(range(width)), fit.y[fit.g]) for width in (3, 4)]
        np.testing.assert_allclose(coeffs[0, 1], b[1][-1], atol=1e-10)
        for k, field in enumerate(("rec", "day")):
            e = Design(test, field)
            mse = [e.loss(list(range(len(beta))), beta).sum() for beta in b]
            np.testing.assert_allclose(100 * (1 - mse[1] / mse[0]), g[1, k], rtol=0, atol=1e-7)
        for t, what in enumerate(("original", "changed")):
            print(f"  rest {label} {what:8s} beta {coeffs[0,t]:+.7f} score R {g[t,0]:+.6f} D {g[t,1]:+.6f}")
    print("  both directions reverse at both scoring weights", all(flags))


def influence(dev):
    model = Design(dev, "day")
    hit = np.array([c.day == FEB for c in dev])
    take = hit[model.g]
    full = model.fit([0, 1, 2, 3])
    other = Design([c for c in dev if c.day != FEB], "day").fit([0, 1, 2, 3])
    gram = (model.X.T * model.weight) @ model.X
    direction = np.linalg.solve(gram, np.eye(4)[-1])
    residual = model.y[model.g] - model.X @ other
    terms = (model.X @ direction) * residual * model.weight
    contrib = np.bincount(model.g[take], terms[take], minlength=len(dev))
    np.testing.assert_allclose(contrib.sum(), full[-1] - other[-1], atol=1e-10)
    print(f"  D beta without {other[-1]:+.8f}, with {full[-1]:+.8f}, change {contrib.sum():+.8f}")
    for k in np.flatnonzero(hit):
        c = dev[k]
        print(f"  target-index {c.key[1]} m {c.key[2]} mean C {c.c.mean():+.2f} m",
              f"target mean {c.y:+.2f} m residual {residual[model.g == k].mean():+.2f} m",
              f"beta contribution {contrib[k]:+.8f}")


def support(t):
    group = [c for c in t.cases if c.day == FEB]
    assert len(group) == 4
    print("Feb forecasts, recordings, targets, C sets, E sets", len(group), len({x.rec for x in group}),
          len({x.key[1] for x in group}), *(len({x.sources[j] for x in group}) for j in (0, 1)))
    for f in ("past", "outcome", "concurrent"):
        uses = Counter()
        for c in group:
            _, i, m = c.key
            tracks = c.sources[0] if f == "concurrent" else (i,)
            times = (m+1, m+2) if f == "outcome" else (m-2, m-1)
            uses.update((j, k) for j in tracks for k in times
                        if 0 <= k < 30 and np.isfinite(t.v[j, k]))
        print(f, "track-minute uses", sum(uses.values()), "distinct", len(uses),
              "used more than once", sum(v > 1 for v in uses.values()),
              "depth min/max", *(f"{v:.2f}" for v in (min(t.v[k] for k in uses), max(t.v[k] for k in uses))))
    raw = np.isfinite(t.v).any(1)
    old = (t.prior @ raw).astype(int)
    new = (t.prior @ (raw & (t.days != JUN))).astype(int)
    keep = (new >= 5) & (t.days != JUN)
    lost, why = [], Counter()
    for c in t.cases:
        i = c.key[1]
        pools = [[i], list(c.sources[0]), list(c.sources[1])]
        if any(not keep[q].any() for q in pools):
            lost.append(c)
            for name, q in zip(("target", "concurrent", "earlier"), pools):
                if not keep[q].any():
                    for j in q:
                        cause = "removed" if t.days[j] == JUN else "reference"
                        why[(name, cause, int(old[j]), int(new[j]))] += 1
    assert len(lost) == 4
    print("After June removal: lost target dates and counts", sorted(Counter(str(c.day) for c in lost).items()))
    print("Shared February and June lost keys", len({c.key for c in group} & {c.key for c in lost}))
    for (name, cause, n0, n1), k in sorted(why.items()):
        print("  lost pool", name, cause, "prior tracks", n0, "to", n1, "source uses", k)
    for c in lost:
        print("  lost", c.day, "target-index", c.key[1], "minute", c.key[2])


if __name__ == "__main__":
    support(Table(DEV))
    for kind in ("A", "B"):
        dev, test = [cases.roster(split, kind) for split in ("development", "test")]
        swap(dev, test, kind)
        influence(dev)
    print("All reweighted refits and both coefficient sum identities verified.")
