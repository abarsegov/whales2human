"""#3352 measurement audit. Raw inputs, pages, and the intermediate CSV stay private."""
import argparse
import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "buzz-marks")]


def prepare(args):
    from third_clock import pressure
    from third_depth import read, windows
    import plots
    tab = plots.tables(args.root / "S160W/Supplementary_data.Rdata", args.old)
    panels = plots.Plots(args.pages, tab)
    pages = np.load(args.pages)
    key = "sw19_255c"
    tm, dm = tab[key][:2]
    lines = []
    # Replicate the winning page's depth registration, not the buzz annotation clock.
    for p in panels.of(key):
        n = p["n"]
        x, y = pages[f"{n}_line"].T
        fits = []
        for day in np.unique(tm // plots.DAY):
            q = x + day * plots.DAY
            take = (tm > q[0]) & (tm < q[-1]) & np.isfinite(dm)
            if take.sum() < 25 or np.ptp(dm[take]) <= 100:
                continue
            fit = plots.set_clock(q, y, tm[take], dm[take])
            fits.append((fit[-1], day, fit))
        err, day, (s, k, m, _) = min(fits)
        assert abs(err - p["error"]) < 1e-7 and err < 1
        lines.append((x + day * plots.DAY, y, s, k, m))
        print("page shift drift_ppm median_error", n, f"{s:.4f} {k*1e6:.3f} {err:.4f}")
    print("eligible pages", len(lines))

    def plotted(t):
        for x, y, s, k, m in lines:
            q = t + s + k*(t-m)
            j = np.searchsorted(x, q)
            if j < len(x) and x[j] == q:
                return y[j]
            if 0 < j < len(x) and x[j] - x[j-1] <= 3:
                return y[j-1] + (y[j]-y[j-1])*(q-x[j-1])/(x[j]-x[j-1])
        return np.nan

    tracks = read(args.root, 1)
    b, c = tracks["255b"], tracks["255c"]
    at = pressure(args.clicks)
    cases = list(windows(tracks, "255d", False))
    rows = []
    for r in cases:
        row = dict(t=r.t, flag=int(r.x[-1]), projected=r.projected,
                   already=int(r.x[2]-r.x[3] >= 10), original=r.y)
        for ix, t in enumerate((r.t, r.t+1200)):
            i = b.time.searchsorted(t)
            j = c.time.searchsorted(t)-1
            assert b.time[i] == t and t-c.time[j] == 432
            row["b"+str(ix)] = b.depth[i]
            row["c"+str(ix)] = at(t, 0)
            for label, dt in (("line", 0), ("minus", -2), ("plus", 2)):
                row[label+str(ix)] = plotted(t/10 + dt)
            row["prev"+str(ix)] = c.depth[j]
            right = j+1
            row["next"+str(ix)] = (c.depth[right] if right < len(c.depth)
                                  and c.time[right]-t == 168 else np.nan)
        rows.append(row)
    assert len(rows) == 232 and len({r["t"] for r in rows}) == 232
    with args.csv.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        for r in rows:
            writer.writerow({n: v if np.isfinite(v) else "" for n, v in r.items()})


def get_data(path):
    with path.open(newline="") as f:
        raw = list(csv.DictReader(f))
    def vec(key):
        return np.array([float(x[key] or "nan") for x in raw])
    def pair(key):
        return np.stack([vec(key+"0"), vec(key+"1")], axis=1)
    return vec, pair


def labels(b, c):
    g = abs(b-c)
    return np.where(np.isfinite(c).all(1), (g[:, 0]-g[:, 1] >= 10).astype(int), np.nan)


def validate(vec, pair):
    b, c, z = pair("b"), pair("c"), pair("line")
    t = vec("t")
    _, first = np.unique(np.column_stack([t, t+1200]).ravel(), return_index=True)
    dep = lambda v: v.ravel()[first]
    truth, proxy = labels(b, c), labels(b, z)
    aligned = np.isfinite(truth)
    assert aligned.sum() == 108 and (truth[aligned] != vec("original")[aligned]).sum() == 5
    print("unique endpoints, measured, drawn, both", len(first), np.isfinite(dep(c)).sum(),
          np.isfinite(dep(z)).sum(), np.isfinite(dep(c)+dep(z)).sum())
    err = abs(dep(c)-dep(z))
    err = err[np.isfinite(err)]
    common = np.isfinite(truth+proxy)
    n = common.sum()
    hits = (truth[common] == proxy[common]).sum()
    q = np.quantile(err, [.5, .95, 1]) if len(err) else np.full(3, np.inf)
    print("median/p95/max abs error, outside 2 m", *np.round(q, 6), (err > 2).sum())
    print("covered outcomes rechecked, agreeing, new testable, gates",
          n, hits, (np.isfinite(proxy) & ~aligned).sum(),
          bool(n >= 90 and hits >= .95*n and q[1] <= 2))
    return max(2, math.ceil(q[2])) if len(err) else 2

def outcome_bounds(b, low, high):
    # A missing depth can give any nonnegative absolute gap.
    missing = ~np.isfinite(low+high)
    lo = np.where(missing, 0., np.maximum(0., np.maximum(low-b, b-high)))
    hi = np.where(missing, np.inf, np.maximum(abs(low-b), abs(high-b)))
    return (lo[:, 0]-hi[:, 1] >= 10).astype(int), (hi[:, 0]-lo[:, 1] >= 10).astype(int)


def evaluate(mode, vec, pair, radius):
    b, c, z = pair("b"), pair("c"), pair("line")
    t, flag, old = vec("t"), vec("flag"), vec("original")
    already = vec("already") > 0
    base = .25 + .5*vec("projected")
    block = t // 6000
    # Uniform including identity, expected loss rather than loss at the mean prediction.
    local = np.array([flag[block == k].mean() for k in block])
    _, first = np.unique(np.column_stack([t, t+1200]).ravel(), return_index=True)
    def unique_count(value):
        return value.ravel()[first].sum()
    all_rows = np.ones(len(t), bool)
    split = {"all": all_rows, "already": already, "other": ~already}

    def score(name, low, high, groups=split, omit=False):
        y0, y1 = outcome_bounds(b, low, high)
        definite = y0 == y1
        def interval(weight):
            gain = lambda y: weight*(.1*(y-base)-.0025)
            a, d = gain(y0), gain(y1)
            return np.minimum(a, d), np.maximum(a, d)
        motion, control = interval(flag), interval(flag-local)
        def mean_bounds(bounds, keep):
            return [x[keep].mean() for x in bounds]
        for label, mask in groups.items():
            n = mask.sum()
            known = mask & definite
            changed = (known & (old != y0)).sum()
            un = n-known.sum()
            print(name, label, n, un, y0[mask].sum(), y1[mask].sum(), changed, changed+un,
                  *[f"{q:.8f}" for v in (motion, control) for q in mean_bounds(v, mask)])
            if un == 0 and label == "all" and name == "point":
                sq = (base-y0)**2
                delta = (base+.05-y0)**2-sq
                print("point losses motion/cue/local", *(f"{x.mean():.8f}"
                      for x in (sq, sq+flag*delta, sq+local*delta)))
                for arm in (0, 1):
                    for seen in (False, True):
                        keep = (flag == arm) & (np.isfinite(c).all(1) == seen)
                        print("cue, both measured, n, closed, changed", arm, seen, keep.sum(),
                              y0[keep].sum(), (old[keep] != y0[keep]).sum())
        if omit:
            group = (t-t.min()) // 18000
            for label, v in zip(("motion", "local"), (motion, control)):
                values = np.array([mean_bounds(v, group != g) for g in np.unique(group)])
                print(name, "leave-block-out", label, len(values), "min/max lower then min/max upper",
                      *[f"{x:.8f}" for col in values.T for x in (min(col), max(col))])

    def mixed(line, r):
        known = np.isfinite(c)
        return np.where(known, c, line-r), np.where(known, c, line+r)
    print("sample group n unknown closures_lo hi changes_lo hi motion_gain_lo hi local_gain_lo hi")
    if mode == "score":
        score("pressure", c, c)
        score("point", *mixed(z, 0))
        for r in sorted({2, radius}):
            score(f"plusminus{r}m", *mixed(z, r))
        return
    score("combined", *mixed(z, radius), omit=True)
    for name in ("minus", "plus"):
        score(name+"2s", *mixed(pair(name), radius))
    score("plot_point", z, z)
    score("plot_only", z-radius, z+radius)
    for v in (2, 3, 4):
        left, right = pair("prev"), pair("next")
        low = np.maximum(left-v*43.2, right-v*16.8)
        high = np.minimum(left+v*43.2, right+v*16.8)
        empty = low > high
        print("speed, testable, violations incl empty, empty, missing anchor", v,
              unique_count(np.isfinite(low+high+c)),
              unique_count((c < low) | (c > high)), unique_count(empty),
              unique_count(~np.isfinite(left+right)))
        low[empty], high[empty] = np.nan, np.nan
        score(f"speed{v}", np.where(np.isfinite(c), c, low), np.where(np.isfinite(c), c, high))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["prepare", "validate", "score", "stress"])
    parser.add_argument("csv", type=Path)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--old", type=Path)
    parser.add_argument("--pages", type=Path)
    parser.add_argument("--clicks", type=Path)
    args = parser.parse_args()
    if args.mode == "prepare":
        prepare(args)
    else:
        vec, pair = get_data(args.csv)
        radius = validate(vec, pair)
        if args.mode in ("score", "stress"):
            evaluate(args.mode, vec, pair, radius)
