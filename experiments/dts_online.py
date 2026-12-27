"""DTS-02. Predict from completed outcomes earlier on this recording only."""
import sys

import deadline_transfer as base
import numpy as np


def prior(x):
    return np.r_[0., np.cumsum(x)[:-1]]


def local(p, y, b):
    n = np.arange(len(p))
    ones = prior(b)
    m = ones/np.maximum(1, n)
    residual = prior(y-p)
    drift = residual/(n+10)
    beta = (prior((y-p)*b)-m*residual)/(2.5+ones*(1-m))
    by_bit = drift+(b-m)*beta
    return np.maximum(0, p[:, None]+np.column_stack([drift, by_bit])), (ones >= 2) & (n-ones >= 2)


def verify(p, y, b, pred):
    # Fit the centered slope directly on each prefix.
    for n, x in enumerate(p):
        r = y[:n]-p[:n]
        m = np.mean(b[:n]) if n else 0.
        u = b[:n]-m
        intercept = x+r.sum()/(10+n)
        cue = intercept+(b[n]-m)*((u@r)/(2.5+u@u))
        assert max(abs(pred[n]-np.maximum(0, [intercept, cue]))) < 1e-9
    for k in sorted({0, len(p)//2, len(p)-1}):
        new_y, new_p, new_b = y.copy(), p.copy(), b.copy()
        new_y[k:] += 50
        new_p[k+1:] = 0.
        new_b[k+1:] = 1-new_b[k+1:]
        changed, _ = local(new_p, new_y, new_b)
        assert np.array_equal(pred[:k+1], changed[:k+1])


def replay(d, check=False):
    predictions = np.empty((len(d.b), 2))
    support = np.zeros(len(d.b), dtype=bool)
    for tag in np.unique(d.tag):
        ix = d.tag == tag
        args = d.p[ix], d.y[ix], d.b[ix]
        predictions[ix], support[ix] = local(*args)
        if check:
            verify(*args, predictions[ix])
    all_p = np.column_stack([d.p, predictions])
    return (all_p-d.y[:, None])**2, support


def gain(loss):
    return 100*(1-loss[2]/loss[1])


def gates(d, losses):
    main = d.w@losses
    groups = np.unique(d.group)
    assert len(groups) == 5
    wins = omit = 0
    for group in groups:
        here = d.group == group
        wins += int(d.w[here]@(losses[here, 1]-losses[here, 2]) > 0)
        omit += int(d.w[~here]@(losses[~here, 1]-losses[~here, 2]) > 0)
    return bool(gain(main) >= 1 and main[2] < main[0] and wins >= 4 and omit == 5), wins, omit


def report(d):
    loss, mature = replay(d, check=True)
    assert abs(d.w@loss[:, 0]-.619530223) < 1e-8
    print("part n both_twice history drift drift_cue saving_pct")

    def line(label, ix, w):
        current = (w[ix]/w[ix].sum())@loss[ix]
        print(label, ix.sum(), mature[ix].sum(), *(f"{v:.9f}" for v in current),
              f"{gain(current):+.6f}")

    all_rows = np.ones(len(mature), dtype=bool)
    line("primary", all_rows, d.w)
    line("row", all_rows, np.ones_like(d.w))
    for name in np.unique(d.day):
        line(name, d.day == name, d.w)
    for group in np.unique(d.group):
        line("group_"+str(group), d.group == group, d.w)
        line("omit_"+str(group), d.group != group, d.w)
    print("joint_DTS02 group_wins omission_wins", *gates(d, loss))
    print("PASS direct prefixes and future changes, same support and weights")


if __name__ == "__main__":
    assert __debug__
    report(base.panel(*sys.argv[1:]))
