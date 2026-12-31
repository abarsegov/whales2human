"""FL265. Signed elevation rather than reproducing a neighbor's steepness."""
from collections import Counter
from contextlib import redirect_stdout
from dataclasses import dataclass
from hashlib import sha1
from itertools import product
import io
from pathlib import Path
import subprocess
import sys
from types import ModuleType

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from buzz_windows import reconstruct

MIN = 60000
DEG = np.pi/180
GROUPS = ("182", "186", "199", "244", "255", "259")


def source(key):
    data = subprocess.check_output(["git", "cat-file", "blob", key])
    assert sha1(b"blob %d\0" % len(data)+data).hexdigest() == key
    return data.decode()


def inputs(path):
    read = source("839ae0c7747c0e40e41d602940d90912d41f95dc")
    fore = source("f09352d2e47d2af46b11263d633d14ca570e85d4")
    def load(name, src):
        m = ModuleType(name)
        sys.modules[name] = m
        exec(compile(src, name+".py", "exec"), vars(m))
        return m
    reader = load("read_tags", read.split("def traces(")[0].replace("import pymupdf", ""))
    parent = load("forecast", fore)
    assert tuple(k[:3] for k in reader.MAIN) == GROUPS
    with redirect_stdout(io.StringIO()):
        native, _, _ = reader.archive(path)
    return parent, {k:native[k] for g in reader.MAIN for k in g.split()}


@dataclass
class Row:
    group: str
    event: tuple
    recent: bool
    own_end: int
    a: float
    b: float
    direction: int
    history: tuple
    check: int
    target: float


def rows(parent, tr, shift=0):
    issued = parent.collect(tr, shift=shift)
    reference = reconstruct(tr, shift)
    out, seen = [], set()
    labels = Counter()
    for case, status, _, y in issued:
        a, b, t = case.a, case.b, case.t
        key = (a, b, int(t))
        assert key not in seen
        seen.add(key)
        A, B = tr[a], tr[b]
        i = int(np.searchsorted(B.end, t))
        j = int(np.searchsorted(A.end+shift, t-15000, side="right"))-1
        u = int(A.end[j]+shift)
        assert B.end[i] == t and 15000 <= t-u < 75000
        idx = tuple(sorted(int(k) for k in case.events))
        d = int(np.sign(B.z[i]-A.z[j]))
        own = int(case.own[-2])
        scored = status == "graded" and np.isfinite(y)
        assert reference[key] == (case.recent, idx, u, status, float(y) if scored else None,
                                  own, d)
        labels[status if status != "graded" or scored else "missing pitch"] += 1
        if not scored:
            continue
        a1, b1 = A.p[j]/DEG, B.p[i]/DEG
        assert np.max(abs(np.array([a1, b1]))) <= 60+1e-10
        features = (*case.context, A.p[j-1], B.p[i-1], d, int(case.recent))
        check = int(np.sign((B.z[i-1]-B.z[i])*b1))
        out.append(Row(case.group, (a, b, idx), case.recent, own,
                       a1, b1, d, features, check, y/DEG))
    assert seen == set(reference)
    counts = (len(issued), len(out), sum(r.recent for r in out))
    if not shift:
        assert counts == (205, 204, 116)
    print("shift ms issued graded recent", shift, *counts, sorted(labels.items()))
    return out


def orientation(panel):
    z = np.array([r.check for r in panel])
    g = np.array([r.group for r in panel])
    agree, total = np.sum(z > 0), np.sum(z != 0)
    groups = sum(z[g == k].sum() > 0 for k in GROUPS)
    print("historical pitch/depth agreement, nonzero, positive groups", agree, total, groups)
    assert len(set(g)) == 6 and 2*agree > total and groups >= 4


def macro(g, values, ix=None):
    if ix is None:
        ix = np.ones(len(g), bool)
    if not ix.any():
        return float("nan")
    return float(np.mean([np.mean(values[ix & (g == k)]) for k in sorted(set(g[ix]))]))


def ridge(panel):
    g = np.array([r.group for r in panel])
    b = np.array([r.b for r in panel])
    change = np.array([r.target for r in panel])-b
    x = np.array([r.history for r in panel], float)
    assert np.isfinite(x).all()
    pred = np.full(len(panel), np.nan)
    for k in sorted(set(g)):
        fit = g != k
        center, sd = x[fit].mean(0), x[fit].std(0)
        sd[np.ptp(x[fit], axis=0) == 0] = 1
        z = (x-center)/sd
        a, y = z[fit], change[fit]
        penalty = np.eye(a.shape[1])*10
        beta = np.linalg.solve(a.T @ a+penalty, a.T @ (y-y.mean()))
        pred[~fit] = y.mean()+z[~fit] @ beta
        design = np.column_stack((np.ones(len(z)), z))
        shrink = np.column_stack((np.zeros(a.shape[1]), np.eye(a.shape[1])*np.sqrt(10)))
        alt = np.linalg.lstsq(np.vstack((design[fit], shrink)),
                              np.r_[y, np.zeros(a.shape[1])], rcond=None)[0]
        assert np.max(abs(pred[~fit]-design[~fit] @ alt)) < 1e-7
    return np.clip(b+pred, -90, 90)


def fmt(*v):
    return " ".join("%.8f" % n for n in v)


def timing(panel, gain, g):
    by = {}
    for i, r in enumerate(panel):
        key = r.event, r.recent
        assert key not in by
        by[key] = i
    pairs = [(i, by[k, False]) for (k, recent), i in by.items()
             if recent and (k, False) in by]
    if not pairs:
        print("shared events", 0)
        return False
    a, b = np.array(pairs).T
    assert np.all(g[a] == g[b])
    early, old = [macro(g[ix], gain[ix]) for ix in (a, b)]
    print("same events n groups recent old difference", len(a), len(set(g[a])),
          fmt(early, old, early-old))
    return len(a) >= 10 and len(set(g[a])) >= 3 and early > max(0, old)


def test(panel):
    g = np.array([r.group for r in panel])
    recent = np.array([r.recent for r in panel])
    a, b, d, y = (np.array([getattr(r, k) for r in panel])
                  for k in ("a", "b", "direction", "target"))
    m = ridge(panel)
    forecasts = dict(hold=b, toward=b+5*d*recent, old=b+5*d*~recent,
                     always=b+5*d, reverse=b-5*d*recent,
                     level=b+np.clip(-b, -5, 5)*recent,
                     imitate=b+np.clip(a-b, -5, 5)*recent,
                     context=m, plus=np.clip(m+5*d*recent, -90, 90))
    loss = {k:abs(y-v) for k, v in forecasts.items()}
    avg = {k:macro(g, v) for k, v in loss.items()}
    # Independent scalar implementation of all movement updates.
    by = {k:[] for k in GROUPS}
    for i, r in enumerate(panel):
        def toward(target):
            return min(r.b+5, max(r.b-5, target)) if r.recent else r.b
        h = 5*r.direction
        k = h if r.recent else 0
        values = [r.b, r.b+k, r.b+h-k, r.b+h, r.b-k, toward(0), toward(r.a), m[i],
                  min(90, max(-90, m[i]+k))]
        by[r.group].append([abs(z-r.target) for z in values])
    reference = np.mean([np.mean(v, axis=0) for v in by.values()], axis=0)
    assert np.max(abs(reference-list(avg.values()))) < 1e-10
    print("MAE", *avg)
    print(fmt(*avg.values()))
    change = loss["hold"]-loss["toward"]
    gain = macro(g, change)
    per, delete = [], []
    for k in GROUPS:
        mask = g == k
        per.append(change[mask].mean())
        delete.append(macro(g, change, ~mask))
        print(k, "n recent gain", mask.sum(), sum(recent & mask), fmt(per[-1]))
    p = np.array([sum(sample)/6 for sample in product(per, repeat=6)])
    print("gain, boot 2.5 and 97.5, omission min max",
          fmt(gain, *np.quantile(p, [.025, .975]), min(delete), max(delete)))
    print("recent count toward shallower deeper tied",
          *(int(sum((d == k) & recent)) for k in (1, -1, 0)))
    opp = recent & (d*b > 0) & (d*(a-b) < 0)
    q = macro(g, change, opp)
    print("both rivals disagree, n groups gain", opp.sum(), len(set(g[opp])), fmt(q))
    ctx = avg["context"]-avg["plus"]
    print("increment over context", fmt(ctx))

    def benefit(size):
        return macro(g, abs(y-b)-abs(y-b-size*d*recent))
    pts = [0., 20., *[v for v in ((y-b)*d)[recent] if 0 < v < 20]]
    ceiling, neg = max((benefit(v), -v) for v in pts)
    grid = max(benefit(k/100) for k in range(2001))
    # The loss is piecewise linear and 1-Lipschitz in the step.
    assert -1e-10 < ceiling-grid <= .0050000001
    first_slope = macro(g, np.where(recent & (d != 0),
                                   np.where((y-b)*d > 0, 1., -1.), 0.))
    print("right slope, best step, ceiling, grid", fmt(first_slope, -neg, ceiling, grid))
    print("step gain on graded recent and old",
          fmt(macro(g, loss["hold"]-loss["always"], recent),
              macro(g, loss["hold"]-loss["always"], ~recent)))
    matched = timing(panel, loss["hold"]-loss["always"], g)
    main = (gain >= .25 and sum(v > 0 for v in per) >= 4 and min(delete) > 0
            and all(avg["toward"] < avg[k] for k in ("old","always","reverse","level","imitate")))
    discordant = opp.sum() >= 10 and len(set(g[opp])) >= 3 and q > 0
    print("primary, discordance, context, same-event gates",
          main, discordant, ctx > 0, matched)
    return main and discordant and ctx > 0 and matched


def sensitivity(panel, label):
    g = np.array([r.group for r in panel])
    gains = [abs(r.target-r.b)-abs(r.target-r.b-5*r.direction*r.recent) for r in panel]
    score = macro(g, np.array(gains))
    print(label, "n recent groups gain", len(panel), sum(r.recent for r in panel),
          len(set(g)), fmt(score))
    return score > 0


def main(path):
    assert __debug__
    model, tr = inputs(path)
    panel = rows(model, tr)
    orientation(panel)
    primary = test(panel)
    checks = [sensitivity([r for r in panel if not r.own_end], "no-B"),
              sensitivity([r for r in panel if r.group != "199"], "no-199")]
    for shift in (-15000, 15000):
        checks.append(sensitivity(rows(model, tr, shift), "shift"))
    print("all gates", primary and all(checks))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
