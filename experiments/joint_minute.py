"""Joint buzz and closer depth, plan 519493ff. Python 3.12, rdata 1.1, numpy, pandas."""
import argparse
import hashlib
import sys
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import rdata


M = 60000
ON = dict(zip("241a 241b 244a 245a 255b 255c 259a 259b".split(),
              "0832 0943 1920 1922 0711 0803 0925 1028".split()))
GROUPS = (1, 3, 8, 9)
SELECTOR = "69e98c85afcef82b855228a59428d3ee1a11dfd2bf724deae496b43588b7df6a"


def read(source, path):
    if hashlib.sha256((source / "norway_overlap.py").read_bytes()).hexdigest() != SELECTOR:
        raise ValueError("expected #1091 at 99a5e358")
    sys.path.insert(0, str(source.resolve()))
    import norway_overlap as parent

    series = parent.load(path)  # verifies release digest, clocks and masks
    raw = rdata.read_rda(path)
    m = raw["mtab"]
    curves = {}
    print("versions", sys.version.split()[0], np.__version__, pd.__version__, rdata.__version__)
    for name, t0 in ON.items():
        data = m[m.ind == "sw19_" + name]
        on = datetime.strptime("2019" + name[:3] + t0, "%Y%j%H%M").replace(tzinfo=UTC)
        delay = data.datetime.iloc[0] - on.timestamp()
        assert 0 <= delay < 120
        curves[name] = {t: (b.depth, b.buzz, float(m.fluken.iloc[b.position-1]))
                        for t, b in series[name].items()}
        assert all(np.isfinite(v).all() for v in curves[name].values())
        print("view", name, "rows", len(data), "baseline", len(curves[name]),
              "first UTC minus tag-on minute (s)", round(delay, 2))
    return parent, series, curves


def history(w, t):
    previous = np.asarray([w[t-k*M] for k in range(5, 0, -1)])
    changes = np.diff(np.r_[previous[:, 0], w[t][0]])
    return np.r_[w[t][0], changes, abs(changes[-1]), changes[-3:].sum(),
                 previous[-1, 1:], previous[:, 1:].mean(0)]


def features(a, b, u, t):
    # No buzz/strokes from B(t), no A mark at or beyond its cue end.
    layer = (a[u][0] + a[u+M][0]) / 2
    delta = layer - b[t][0]
    own = np.r_[history(b, t), delta, abs(delta), np.sign(delta),
                np.sign(delta) * (b[t][0] - b[t-M][0])]
    x = np.r_[own, history(a, u), a[u+M][0] - a[u][0], a[u][2]]
    earlier = t - ((t-u + M-1)//M) * M  # last B boundary no later than cue onset
    assert earlier <= u < earlier+M
    return np.r_[x, a[u][1], a[u-3*M][1], abs(delta) < abs(layer-b[t-M][0]),
                 abs(b[earlier][0]-layer) < abs(b[earlier-M][0]-layer)]


def select(parent, series, curves, only_inventory):
    out, gaps, stable = [], [], 0
    for g, tags in parent.PAIRS.items():
        for dest, other in (tags, tags[::-1]):
            delay, layer = parent.select(series[other], series[dest])
            common = sorted(delay.keys() & layer.keys(), key=lambda v: v.ms)
            a, b = curves[other], curves[dest]
            print("samples", g, dest, "baseline/delayed/layer/both",
                  len(b), len(delay), len(layer), len(common))
            phase = min(a) % M
            for mark in common:
                t = mark.ms
                u = layer[mark][0].ms
                gaps.append((t-u-M)/1000)
                # Shift all A timestamps but ask for the index on the original clock.
                choices = [t-s-((t-s-phase) % M)-2*M for s in (-5000, 0, 5000)]
                assert choices[1] == u
                stable += int(len(set(choices)) == 1)
                if only_inventory:
                    continue
                f = features(a, b, u, t)
                # Replace the held-out suffix with missing keys and poison boundary outcomes.
                aa = {k: a[k] for k in range(u-5*M, u+M, M)}
                bb = {k: b[k] for k in range(t-5*M, t, M)}
                aa[u+M] = a[u+M][0], np.nan, np.nan
                bb[t] = b[t][0], np.nan, np.nan
                assert np.array_equal(f, features(aa, bb, u, t))
                target = (a[u][0] + a[u+M][0]) / 2
                closer = abs(b[t+M][0]-target) < abs(b[t][0]-target)
                out.append((g, dest, t, f, b[t][1], int(closer)))
    print("cue end lead s", min(gaps), max(gaps), "unchanged +/-5s", stable)
    assert stable == len(gaps) == 1606
    if only_inventory:
        return
    return out

def logistic(x, y):
    mu, sd = x.mean(0), x.std(0)
    sd[sd < 1e-10] = 1

    def design(v):
        return np.c_[np.ones(len(v)), (v - mu)/sd]

    z = design(x)
    coef = np.zeros(z.shape[1])
    penalty = np.diag(np.r_[0., np.full(len(coef)-1, 30.)])
    for _ in range(60):
        prob = 1/(1+np.exp(-z @ coef))
        g = z.T @ (prob-y) + penalty @ coef
        h = (z.T * (prob*(1-prob))) @ z + penalty
        change = np.linalg.solve(h, g)
        coef -= change
        if max(abs(change)) < 1e-10:
            break
    else:
        raise ValueError("logistic fit did not converge")
    return lambda v: np.clip(1/(1+np.exp(-design(v) @ coef)), .001, .999)


def joint(p, r, log_or):
    # Stable smaller root for P(11) given two margins and the cross-product ratio.
    theta = np.exp(log_or)
    b = 1 + (theta-1)*(p+r)
    return 2*theta*p*r/(b + np.sqrt(b*b - 4*theta*(theta-1)*p*r))


def table(p, r, log_or):
    x = joint(p, r, log_or)
    a = np.stack([1-p-r+x, r-x, p-x, x], axis=-1)
    assert np.min(a) > 0 and np.allclose(a.sum(-1), 1, atol=1e-12, rtol=0)
    assert np.max(np.abs(a[..., 2]+x-p)) < 1e-12 and np.max(np.abs(a[..., 1]+x-r)) < 1e-12
    assert np.max(np.abs(np.log(a[..., 0]*x/(a[..., 1]*a[..., 2]))-log_or)) < 1e-6
    return a


def constant(p, r, observed):
    lo, hi = -4., 4.
    for _ in range(56):
        mid = (lo+hi)/2
        if joint(p, r, mid).sum() < observed:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


def estimate(x, y, z, train, test):
    fun = [logistic(x[train], target[train]) for target in (y, z)]
    base = constant(*(f(x[train]) for f in fun), (y[train]*z[train]).sum())
    return *(f(x[test]) for f in fun), base


def validate():
    # Independent .5 margins, matching actions more often after a positive flag.
    side = np.repeat([0, 1], 20)
    cells = np.r_[np.repeat(np.arange(4), [3, 7, 7, 3]), np.repeat(np.arange(4), [7, 3, 3, 7])]
    p = np.full(len(side), .5)
    base = constant(p, p, sum(cells == 3))
    assert abs(base) < 1e-10
    a = table(p, p, base+np.log(2)*(side-.5))
    assert np.log(a[np.arange(len(side)), cells]/.25).mean() > 0


def weights(tags, mask):
    ids, inverse, sizes = np.unique(tags[mask], return_inverse=True, return_counts=True)
    w = np.zeros(len(mask))
    w[mask] = 1/(len(ids)*sizes[inverse])
    return w


def score(rows):
    g, tag, t, inputs, y, z = [np.array(v) for v in zip(*rows)]
    x, flag, sham, prev, before = inputs[:, :-4], *inputs[:, -4:].T
    assert x.shape[1] == 30
    cell = 2*y + z
    print("cells 00 01 10 11, A positive, B toward before t and before A cue")
    for target in GROUPS:
        m = g == target
        print(target, np.bincount(cell[m], minlength=4), int(flag[m].sum()), int(prev[m].sum()), int(before[m].sum()))
        assert set(flag[m]) == {0, 1} and len(set(tag[m])) == 2
    print("cells overall", np.bincount(cell, minlength=4))
    p, r, base, residual, earlier = np.zeros((5, len(rows)))
    models = {k: np.zeros((len(rows), 4)) for k in
              ("own", "no_flag", "constant", "cue", "reverse", "half", "sham")}
    for target in GROUPS:
        tr, te = g != target, g == target
        q = logistic(x[tr], flag[tr])(x[te])
        residual[te], earlier[te] = flag[te]-q, sham[te]-q
        for key, design in [("own", x[:, :16]), ("no_flag", x), ("constant", np.c_[x, flag])]:
            a, b, k = estimate(design, y, z, tr, te)
            models[key][te] = table(a, b, k)
        p[te], r[te], base[te] = a, b, k
        print("hold", target, "trained logOR %.5f residual SD %.5f" % (k, residual[te].std()))
    for name, delta in [("cue", residual), ("reverse", -residual), ("half", .5), ("sham", earlier)]:
        models[name] = table(p, r, base+np.log(2)*delta)
    both = (cell == 3).astype(float)
    loss = {k: -np.log(v[np.arange(len(cell)), cell]) for k, v in models.items()}
    bs = {k: (v[:, 3]-both)**2 for k, v in models.items()}
    gain = loss["constant"] - loss["cue"]
    event = bs["constant"] - bs["cue"]
    full = np.ones(len(rows), bool)
    w = weights(tag, full)
    for name in models:
        print("%s log %.7f event Brier %.7f saving vs this model %+.7f" %
              (name, w @ loss[name], w @ bs[name], w @ (loss[name]-loss["cue"])))

    def show(label, m):
        a = weights(tag, m)
        print("%s n %d directions %d gain %+.7f event %+.7f contribution %+.7f" %
              (label, m.sum(), len(set(tag[m])), a @ gain, a @ event, w @ (gain*m)))

    show("all", full)
    for k in GROUPS:
        show("pair-%d" % k, g == k)
        show("omit-%d" % k, g != k)
    for k in sorted(set(tag)):
        show(k, tag == k)
    for k in (0, 1):
        show("A=%d" % k, flag == k)
        show("closing-prior=%d" % k, prev == k)
        show("closing-before-cue=%d" % k, before == k)
    for k in range(4):
        show("cell-%d%d" % divmod(k, 2), cell == k)

    # Negative control only. The chosen time series remains unchanged throughout the fits.
    rng = np.random.default_rng(519493)
    offsets = np.split(np.arange(len(rows)), np.where((tag[1:] != tag[:-1]) | (np.diff(t) != M))[0]+1)
    rotated = np.zeros((999, len(rows)))
    for idx in offsets:
        shift = rng.integers(len(idx), size=(len(rotated), 1))
        rotated[:, idx] = residual[idx[(np.arange(len(idx))-shift) % len(idx)]]
    print("runs", len(offsets), "movable decisions", sum(len(i) for i in offsets if len(i)>1))
    # For each row the realized cell is an affine function of P(11).
    x11 = joint(p, r, base+np.log(2)*rotated)
    observed = np.exp(-loss["constant"])
    alternative = observed + np.where(y == z, 1., -1.)*(x11-models["constant"][:, 3])
    assert (alternative > 0).all()
    null = np.log(alternative/observed) @ w
    print("rotation mean %.7f q95 %.7f upper %.3f" %
          (null.mean(), np.quantile(null, .95), (1+np.sum(null >= w @ gain))/1000))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("selector_dir", type=Path)
    parser.add_argument("supplement", type=Path)
    parser.add_argument("--inventory", action="store_true")
    args = parser.parse_args()
    validate()
    rows = select(*read(args.selector_dir, args.supplement), args.inventory)
    if not args.inventory:
        score(rows)
