"""Audit of the clock selection in #1338. Pass click_maker.py and clall.txt."""
import hashlib
import importlib.util
from pathlib import Path
import sys

import numpy as np

SOURCE = "1ff333b88ec549818d28f7851844977b204e38efd28d469a57858a02b2a2760c"


def read(src, path):
    assert hashlib.sha256(Path(src).read_bytes()).hexdigest() == SOURCE
    spec = importlib.util.spec_from_file_location("original", src)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    y, keep, t, d = mod.usable(mod.read(path))
    assert (len(keep), keep.sum()) == (50, 45)
    y, t, d = y[keep], t[keep], d[keep]
    assert (np.diff(t) >= 0).all()
    order = mod.signs(t, d)
    assert (order @ y).max() == 45 and round(100 * (np.sign(d) == y).mean()) == 67
    b = np.r_[0, np.cumsum(np.diff(t) > 600)]
    return y, t, d, order, b


def preference(k):
    i, j = divmod(int(k), 21)
    x, z = i - 50, j - 10
    return x*x + 25*z*z, abs(z), abs(x), z, x


def select(order, train_labels, constant=False):
    score = order[:, :len(train_labels)] @ train_labels
    if constant:
        score[np.arange(len(score)) % 21 != 10] = -np.inf
    best = np.flatnonzero(score == score.max())
    return best, min(best, key=preference)


def summarize(label, value, y, blocks):
    blocks_av = np.mean([value[blocks == b].mean() for b in np.unique(blocks)])
    print(f"{label}: total {value.sum():g}/{len(y)}, mean block {blocks_av:.6f}",
          *(f"{s} {value[y==v].sum():g}/{sum(y==v)}" for s, v in zip("AB", [1,-1])))


def run(src, path):
    y, t, d, order, block = read(src, path)
    o = np.repeat(np.arange(-1, 1.001, .02), 21)
    p = np.tile(np.arange(-50, 51, 5) * 1e-6, 101)
    residual = d - o[:, None] - p[:, None] * (t - (t.min() + t.max()) / 2)
    assert np.array_equal(order, np.sign(residual))
    print(f"Full: 45/50 decided, {block.max()+1} blocks, {(order @ y == 45).sum()} perfect clocks",
          f"of {len(o)}, nominal {(np.sign(d) == y).sum()}/45")
    near = np.abs(residual) <= 1e-6
    print("Grid x stretch: zeros", (order == 0).sum(), "within 1 us", near.sum())
    if block.max() < 3:
        print("Insufficient blocks")
        return
    cut = (block.max() + 1) // 2
    n = sum(block < cut)
    held = y[n:]
    w = block[n:]
    best, k = select(order, y[:n])
    inverse = np.r_[y[:n], -held]
    check, alt = select(order, inverse[:n])
    assert np.array_equal(check, best) and k == alt
    print(f"Fixed: train {n} stretches in {cut} blocks, held {len(held)} in {len(np.unique(w))},",
          f"{len(best)} tied optimizers, held flip invariant")
    a = (1 + order[best, n:] * held) / 2
    bv = np.array([a[:, w == g].mean(1) for g in np.unique(w)]).mean(0)
    print(f"Fixed simultaneous: {a.sum(1).min():g}..{a.sum(1).max():g}/{len(held)},",
          f"equal-block {bv.min():.6f}..{bv.max():.6f}")
    lo, hi = a.min(0), a.max(0)
    margin = residual[best, n:] * held
    print("Fixed all correct / all wrong / vary / fixed half:",
          (lo == 1).sum(), (hi == 0).sum(), (lo != hi).sum(), ((lo == .5) & (hi == .5)).sum())
    print("Fixed all >20 ms:", (margin.min(0) > .02).sum(),
          "within 1 us (any fit):", (np.abs(margin) <= 1e-6).any(0).sum())
    print("Secured:", len(np.unique(held)) == 2 and a.mean(1).min() >= .8)
    if near.any():
        pert = order.copy()
        pert[near] = 0
        ix, _ = select(pert, y[:n])
        sc = ((1 + pert[ix, n:] * held) / 2).sum(1)
        print("Within 1 us treated as tie: held bounds", sc.min(), sc.max())
    for mode in ["fixed", "expanding"]:
        pred = {s: [] for s in ("nearest", "nominal", "majority", "offset-only")}
        minimum, maximum, safe = 0., 0., 0
        for g in (np.unique(w) if mode == "expanding" else [cut]):
            i = sum(block < g)
            j = sum(block <= g) if mode == "expanding" else len(y)
            fits, pick = select(order, y[:i])
            _, shift = select(order, y[:i], True)
            if g == cut:
                assert pick == k
            sl = slice(i, j)
            pred["nearest"].extend(order[pick, sl])
            pred["nominal"].extend(np.sign(d[sl]))
            pred["majority"].extend([1 if y[:i].sum() >= 0 else -1] * (j-i))
            pred["offset-only"].extend(order[shift, sl])
            correct = (1 + order[fits, sl] * y[sl]) / 2
            minimum += correct.sum(1).min()
            maximum += correct.sum(1).max()
            safe += ((residual[fits, sl] * y[sl]).min(0) > .02).sum()
        print(f"{mode} optimizer range {minimum:g}..{maximum:g}, all >20 ms {safe}")
        for rule, vals in pred.items():
            summarize(rule, (1 + np.array(vals) * held) / 2, held, w)


if __name__ == "__main__":
    run(*sys.argv[1:])
