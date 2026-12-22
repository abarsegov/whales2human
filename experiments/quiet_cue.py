"""Out-of-date-fold estimates for within-coda continuation at quiet marks."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import end_availability as ea

UNIT = 10**6
NAMES = ("timer", "three", "global", "elapsed", "count", "gap")


def keys(history, t):
    age = min(8, (t-history[0])//200000)
    n = len(history)
    gap = -1 if n == 1 else min(6, (history[-1]-history[-2])//100000)
    return age, min(n, 9), gap


def decisions(marks, dates, pause):
    records = []
    check = 0
    for i, row in enumerate(marks):
        z = [round(x*UNIT) for x in row]
        assert all(y >= x for x, y in zip(z, z[1:]))
        check += sum(b-a > pause for a, b in zip(z, z[1:]))
        for j, mark in enumerate(z):
            t = mark+pause
            observed = [x for x in z if x <= t]
            if len(observed) != j+1:
                continue
            assert observed == z[:j+1]
            k = keys(observed, t)
            # Replace the whole unobserved suffix by a new later mark.
            modified = z[:j+1]+[t+1]
            held = [x for x in modified if x <= t]
            assert held[-1] == mark and keys(held, t) == k
            records.append((dates[i], i, j, k, int(j+1 < len(z))))
    assert len(records) == check+len(marks) and sum(r[-1] for r in records) == check
    return records


def fit(rows):
    n, y = Counter(), Counter()
    for *_, k, hit in rows:
        for size in range(4):
            n[k[:size]] += 1
            y[k[:size]] += hit
    global_p = (y[()]+1)/(n[()]+2)
    def predict(k):
        probs = [0., float(k[1] < 3), global_p]
        for i in range(1, 4):
            key = k[:i]
            probs.append((y[key]+10*probs[-1])/(n[key]+10))
        return probs
    return predict


def score(rows, splits):
    models = {}
    for key, tagset in splits.items():
        training = [r for r in rows if r[0] not in tagset]
        assert training and key in tagset
        models[key] = fit(training)
    result = {}
    for date, i, j, k, y in rows:
        if date in models:
            result[i, j] = (date, models[date](k), y)
    return result


def values(x):
    return " ".join("%.7f" % v for v in x)


def report(pred, title, after=False):
    v = [z for (_, j), z in pred.items() if not after or j >= 2]
    data = np.array([pr for _, pr, _ in v])
    hit = np.array([y for _, _, y in v])
    day = np.array([d for d, _, _ in v])
    losses = (data-hit[:, None])**2
    daily = np.array([losses[day == t].mean(axis=0) for t in sorted(set(day))])
    print(title, "n dates positives", len(hit), len(daily), hit.sum())
    print("pooled", values(losses.mean(axis=0)))
    print("date", values(daily.mean(axis=0)))
    print("false ends", ((data < .5) & (hit[:, None] == 1)).sum(axis=0))
    print("false continues", ((data >= .5) & (hit[:, None] == 0)).sum(axis=0))
    for k in [4, 5]:
        delta = daily[:, k-1]-daily[:, k]
        omit = (sum(delta)-delta)/(len(delta)-1)
        print(NAMES[k], "gain wins min-delete", round(delta.mean(), 7),
              int(sum(delta > 0)), round(min(omit), 7))


def transport(m, d, risk, labels, marks, pred):
    early = m.within(risk["lag"], .2, 1.6)
    full, _ = m.end_terms(risk, d.dur, .3)
    groups = defaultdict(list)
    rounded_out = 0
    for index in np.flatnonzero(early):
        i = risk["cue"][index]
        t = risk["lag"][index]
        times = np.array(marks[i])-d.start[i]
        j = int(times.searchsorted(t, side="right"))-1
        assert j >= 0
        since = t-times[j]
        if since <= .300:
            prob = np.ones(6)
        elif since < .301:
            prob = np.zeros(6)
        elif (i, j) in pred:
            prob = np.array(pred[i, j][1])
        else:
            # A gap within a microsecond of the boundary could be rounded down.
            assert times[j+1]-times[j] <= .301001
            rounded_out += 1
            prob = np.zeros(6)
        err = (prob >= .5) != bool(full[index])
        for g in ("all", labels[i], "three+" if j >= 2 else "early"):
            groups[g].append((err, bool(full[index])))
    assert len(groups["all"]) == 27393
    print("rounded out", rounded_out)
    for k, v in groups.items():
        errors = np.array([z[0] for z in v])
        active = np.array([z[1] for z in v])
        if k == "all":
            assert errors[:, 0].sum() == 3178
        print(k, len(v), "errors", errors.sum(axis=0), "false ends", errors[active].sum(axis=0))


def main(script, root):
    m, d, risk, labels, marks = ea.prepare(script, root)
    dates = [v["date"] for v in d.views for _ in v["cues"]]
    assert len(dates) == len(marks) and len(set(dates)) == 16
    may = {v["date"] for v in d.views if v["cohort"] == "S04 wearer"}
    assert len(may) == 2 and not any(z in may and label.startswith("S19A")
                                      for z, label in zip(dates, labels))
    print("models", *NAMES)
    for pause in [301000, 151000, 401000]:
        rows = decisions(marks, dates, pause)
        pred = score(rows, {t: {t} for t in set(dates)})
        assert len(pred) == len(rows)
        print("pause us", pause)
        report(pred, "all")
        report(pred, "3+", True)
        transfer = score(rows, {t: may for t in may})
        report(transfer, "may")
        if pause == 301000:
            transport(m, d, risk, labels, marks, pred)
            clean = {i for i, z in enumerate(marks) if np.min(np.diff(z)) > .001}
            retained = [r for r in rows if r[1] in clean]
            print("removed for short gaps", len(marks)-len(clean), len(rows)-len(retained))
            report(score(retained, {t: {t} for t in set(dates)}), "longer gaps")


if __name__ == "__main__":
    script, *paths = map(Path, sys.argv[1:])
    main(script, paths[0] if len(paths) == 1 else ea.Source(*paths))
