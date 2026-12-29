"""FL65. One frozen real forecast and conditional synthetic challenges."""
import sys
from collections import Counter
import numpy as np

from model import errors, evaluate, forecast, gain, scenarios, shifted
from roster import build, support


def summary(vals):
    n = len(vals)
    count = Counter(vals)
    line = []
    for status in ["pass", "fail", "inconclusive"]:
        k = count[status]
        # Wilson intervals quantify simulation noise only.
        p = k / n
        c = 1.959963984540054
        d = 1 + c*c/n
        mid = (p + c*c/(2*n)) / d
        half = c*np.sqrt(p*(1-p)/n + c*c/(4*n*n)) / d
        line.append(f"{status} {k}/{n} [{max(0,mid-half):.3f},{min(1,mid+half):.3f}]")
    return " ".join(line)


def main(args):
    rows = build(args, outcomes=True)
    days, groups, tags, clean, z, x, response = [
        np.asarray([getattr(r, name) for r in rows])
        for name in ("date", "block", "tag", "clean", "other", "x", "y")]
    if len(set(groups)) < 2:
        print("inconclusive, fewer than two blocks. All draws inconclusive.")
        return
    panel = scenarios(x, z, tags, days)
    y = np.column_stack((response, panel))
    assert np.isfinite(x).all() and np.isfinite(y).all()
    assert x.shape == (len(rows), 15)
    zero = errors(y, np.zeros_like(y), days)
    base = errors(y, forecast(x, y, days, groups, True), days)
    full = errors(y, forecast(np.column_stack((x, z)), y, days, groups, True), days)
    primary = gain(base.mean(0), full.mean(0))
    print("date n | zero base full MAE in m")
    for d, v0, va, vb in zip(sorted(set(days)), zero, base, full):
        print(d, np.sum(days == d), "|", f"{v0[0]:.6f} {va[0]:.6f} {vb[0]:.6f}")
    print("equal-date", len(rows), "|", *(f"{v[:,0].mean():.6f}" for v in (zero, base, full)))
    print(f"gain {primary[0]:.8f}")
    drop = []
    for g in sorted(set(groups)):
        keep = groups != g
        v = evaluate(x, z, y, days, groups, keep)
        print("omit block", g, "n left", sum(keep), "gain", f"{v[0]:.8f}")
        drop.append(v)
    strict = evaluate(x, z, y, days, groups, clean)
    print("clean histories", sum(clean), "gain", f"{strict[0]:.8f}")
    decoys = []
    for zz in shifted(z, tags):
        fitted = forecast(np.column_stack((x, zz)), y, days, groups)
        decoys.append(gain(base.mean(0), errors(y, fitted, days).mean(0)))
    decoys = np.stack(decoys)
    rank = (1 + (decoys >= primary).sum(axis=0)) / 200
    print("rotation median, maximum, rank fraction",
          *(f"{v:.6f}" for v in (np.median(decoys[:, 0]), decoys[:, 0].max(), rank[0])))
    valid = support(rows) & (base.mean(0) > 0)
    passed = (valid & (primary >= .05) & (full.mean(0) < zero.mean(0))
              & (np.min(drop, axis=0) > 0) & (strict > 0) & (rank <= .05))
    verdict = np.where(passed, "pass", np.where(valid & (primary <= 0), "fail", "inconclusive"))
    print("out-of-component predictions matched augmented least squares")
    print("observed", verdict[0])
    print("simulations conditional on observations. Wilson 95% Monte Carlo intervals")
    print("null", summary(verdict[1:101]))
    print("added 3 m", summary(verdict[101:]))
    print("gain >= .05 before other gates, out of 100", int(sum(primary[1:101] >= .05)),
          int(sum(primary[101:] >= .05)))


if __name__ == "__main__":
    main(sys.argv[1:])
