"""DTS-01. Exact hindsight offsets for a fixed nonnegative history prediction."""
import os
import sys
from pathlib import Path
from typing import NamedTuple

os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

import dts_verify


class Panel(NamedTuple):
    p: np.ndarray
    y: np.ndarray
    b: np.ndarray
    day: np.ndarray
    tag: np.ndarray
    group: np.ndarray
    w: np.ndarray


def panel(base, folder):
    sys.path.insert(0, str(Path(base)/"experiments"))
    import dpl_forecast as dpl
    rows, _ = dpl.load(base, folder)
    rows.sort(key=lambda r: (r.tag, r.issue, r.line))
    assert len(rows) == 888
    bit = np.array([r.bit for r in rows])
    x = np.array([r.features for r in rows])
    y = np.array([r.targets[0] for r in rows])
    tags = np.array([r.tag for r in rows])
    assert np.isfinite(y).all() and min(y) >= 0
    day, group, loss, coef = dpl.score(rows, bit)
    p = np.full(len(rows), np.nan)
    for date in coef:
        test = day == date
        train = (day < date) & (group != group[test][0])
        w = dpl.weights(day[train], group[train])
        p[test], _ = dpl.predict(x[train], y[train], w, x[test])
    ok = np.isfinite(p)
    assert (ok.sum(), len(coef), len(set(group[ok])), bit[ok].sum()) == (819, 10, 5, 540)
    assert np.max(abs((p[ok]-y[ok])**2-loss[ok, 1])) < 1e-9
    w = dpl.weights(day[ok], group[ok])
    assert abs(w@loss[ok, 1]-.619530223) < 1e-8
    for a, b in zip(rows, rows[1:]):
        if a.tag == b.tag:
            # A completed target is available on this clock before the next issue.
            assert a.issue-2*a.gap+4 < b.issue
    return Panel(p[ok], y[ok], bit[ok], day[ok], tags[ok], group[ok], w)


def minimum(p, y, w, check):
    # Descending p. On segment k only the leading k predictions can be positive.
    i = np.argsort(-p, kind="stable")
    p, y, w = p[i], y[i], w[i]
    a = np.cumsum(w)
    b = np.cumsum(w*(y-p))
    c = np.clip(b/a, -p, np.r_[-p[1:], np.inf])
    inactive = np.r_[np.cumsum((w*y**2)[::-1])[::-1][1:], 0.]
    loss = np.cumsum(w*(p-y)**2)+inactive-2*b*c+a*c**2
    # At the first left endpoint all predictions vanish.
    k = np.argmin(loss)
    offset = c[k]
    score = w@((np.maximum(0, p+offset)-y)**2)
    assert abs(score-loss[k]) < 1e-9 and score <= w@(y*y)+1e-9
    if check:
        assert abs(score-dts_verify.minimum(p, y, w)) < 1e-9
    return score, offset


def strata(d):
    return {"pooled": np.zeros_like(d.day), "date": d.day, "tag": d.tag}


def split(d, key, *, check=False, show=False):
    total = np.zeros(2)
    support = 0
    for name in np.unique(key):
        ix = key == name
        full, _ = minimum(d.p[ix], d.y[ix], d.w[ix], check)
        value = 0.
        offsets, counts = [], []
        for v in (0, 1):
            sel = ix & (d.b == v)
            counts.append(int(sel.sum()))
            if counts[-1]:
                sub, shift = minimum(d.p[sel], d.y[sel], d.w[sel], check)
                value += sub
                offsets.append(shift)
        assert value <= full+1e-10
        total += (full, value)
        support += len(offsets) == 2
        if show:
            difference = f"{offsets[1]-offsets[0]:+.6f}" if len(offsets) == 2 else "NA"
            print(name, *counts, difference, f"{full-value:.9f}")
    return total[0], total[1], 100*(1-total[1]/total[0]), support


def remove(d, group):
    out = Panel(*(a[d.group != group] for a in d))
    return out._replace(w=out.w/out.w.sum())


def report(d):
    print("held tags original_mse", len(d.p), len(set(d.tag)), f"{d.w@((d.y-d.p)**2):.9f}")
    print("cell n_late n_by_deadline offset_on_time_minus_late weighted_reduction")
    for label, key in strata(d).items():
        full, both, pct, n = split(d, key, check=True, show=True)
        print("optimum", label, "mixed_cells", n, "no_bit bit gain_pct",
              f"{full:.9f} {both:.9f} {pct:+.6f}")
    print("omit pooled_pct date_pct tag_pct")
    for group in np.unique(d.group):
        sub = remove(d, group)
        print(group, *(f"{split(sub, key, check=True)[2]:.6f}" for key in strata(sub).values()))
    print("PASS independent clipped minima within 1e-9, chronology and DPL loss")


if __name__ == "__main__":
    assert __debug__
    report(panel(*sys.argv[1:]))
