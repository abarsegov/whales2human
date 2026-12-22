"""858ba036. python -I hawaii_calibration.py beat_pace.py DATA_DIR"""
from collections import defaultdict
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hawaii_overdue as primary


def quantify(pred, outcomes, ok):
    keys = sorted(pred)
    file = np.array([pred[i][0] for i in keys])
    cls = np.array([pred[i][1] for i in keys])
    y = np.array([outcomes[i] for i in keys], dtype=float)
    main = np.array([pred[i][2] for i in keys])
    early = np.array([pred[i][3] for i in keys])
    near = np.array([pred[i][4] for i in keys])
    use = file > np.flatnonzero(ok)[3]
    p = np.zeros(len(keys))
    # Alternate implementation: mask to all earlier files separately for each date and class.
    for f in np.unique(file[use]):
        past = file < f
        prior = (1+y[past].sum())/(2+past.sum())
        for calm in (False, True):
            history = past & (cls == calm)
            p[(file == f) & (cls == calm)] = (y[history].sum()+5*prior)/(history.sum()+5)
    p, y, main, early, near, file, cls = (x[use] for x in (p, y, main, early, near, file, cls))
    inc = 3*p/(2+p)-p
    d = np.array([inc*(main == "far"), inc*(early == "far"), inc*(main == "far")*(~near)])
    assert np.all(d >= 0) and np.all(p+d < 1)
    errors = (p-y)**2
    gain = errors-(p+d-y)**2
    assert np.allclose(gain, 2*d*(y-p)-d*d, rtol=0, atol=1e-14)
    raw = np.r_[errors.mean(), gain.mean(1)]
    print("history probability, updated, observed")
    for group in ("all", "wider", "regular"):
        take = np.ones(len(y), dtype=bool) if group == "all" else (cls == (group == "regular"))
        for label, rows in (("all", take), ("separated", take & (main == "far"))):
            print(group, label, int(rows.sum()),
                  *np.round([p[rows].mean(), (p+d[0])[rows].mean(), y[rows].mean()], 7))
    print("reference alone, including ambiguous", sum(main == "ref"), sum(main != "far"))
    return raw, p, y, d, file, cls, main


def within(y, d, file, cls, keep):
    cells = defaultdict(list)
    for i in np.nonzero(keep)[0]:
        cells[(file[i], cls[i])].append(i)
    active = n = 0
    total = 0.
    for indices in cells.values():
        step = d[indices]
        if step.min() == 0 and step.max() > 0:
            active += 1
            n += len(indices)
            total += 2*np.dot(step, y[indices]-y[indices].mean())
    return active, n, total/sum(keep)


def optimum(slope, cost):
    return float(np.clip(slope/(2*cost), 0, 1)) if cost else 0.


def analyze(p, y, d, file, cls, main):
    statistics = []
    for k, name in enumerate(("main", "early")):
        slope = (2*d[k]*(y-p)).mean()
        cost = (d[k]**2).mean()
        best = optimum(slope, cost)
        cutoff = max(0., slope/cost) if cost else 0.
        print(name, "L Q best bound break-even (0 if no gain)",
              *np.round([slope, cost, best, best*slope-best**2*cost, cutoff], 9))
        cells, n, local = within(y, d[k], file, cls, np.ones(len(y), dtype=bool))
        print("cells n within remainder", cells, n, *np.round([local, slope-local], 9))
        if k == 0:
            a, b, clear = within(y, d[k], file, cls, main != "split")
            print("drop ambiguous cells n within", a, b, round(clear, 9))
        statistics.append((slope, cost, local))
    return statistics


def run(reader, data):
    bp = primary.source(reader)
    lines = (HERE/"hawaii-overdue-output.txt").read_text().splitlines()
    check = np.array([[float(v) for v in line.split()[-4:]] for line in lines if line.startswith("history Brier")])
    assert check.shape == (3, 4)
    stats = []
    games = []
    for i, date in enumerate(bp.HELD_OUT):
        print(date, flush=True)
        with redirect_stdout(StringIO()):
            x, starts, ok, files = primary.load(reader, data, date)
            pred, labels = primary.decisions(bp, x, starts, ok, files)
        raw, p, y, d, f, calm, main = quantify(pred, labels, ok)
        assert np.max(abs(raw-check[i])) < 5.01e-10
        print("reconciled history and all gains", *np.round(raw, 9))
        stats.append(analyze(p, y, d, f, calm, main))
        games.append((p, y, d))
    assert sum(len(y) for p, y, _ in games) == 4809
    a = np.array(stats)
    savings = []
    for i, (p, y, d) in enumerate(games):
        avg = np.delete(a, i, axis=0).mean(axis=0)
        weights = np.array([optimum(u, v) for u, v, _ in avg])
        actual = ((p-y)**2-(p+weights[:, None]*d[:2]-y)**2).mean(axis=1)
        assert np.allclose(actual, weights*(a[i, :, 0]-weights*a[i, :, 1]), atol=1e-14, rtol=0)
        savings.append(actual)
        print("held date, fraction main earlier, gains main earlier", bp.HELD_OUT[i], *np.round(np.r_[weights, actual], 9))
    savings = np.array(savings)
    u, v = savings.mean(0)
    print("held mean", *np.round([u, v], 9))
    passed = [np.all(a[:, 0, 0] > 0), np.all(a[:, 0, 2] > 0), sum(a[:, 0, 2] > a[:, 1, 2]) >= 2,
              np.all(savings[:, 0] > 0), u >= .001, u > v, sum(savings[:, 0] > savings[:, 1]) >= 2]
    print("direction local earlier held mean timing timing-dates", *passed, "pass", all(passed))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
