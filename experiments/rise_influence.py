"""Local view inventory and paired forecast influence. See rise-influence-plan.md."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paired_rise as p
import paired_rise_score as s


def ledger(path, pressure, dest):
    p.checked(path, p.CLICKS)
    want = {('"'+k+'"').encode(): k for k in p.MAT}
    views = defaultdict(list)
    with path.open("rb") as f:
        assert next(f).split() == [b'"sss"', b'"tag"', b'"z"']
        for row in f:
            _, t, label, z = row.split()
            if label in want:
                views[want[label]].append((round(Decimal(t.decode())*p.S), float(z) if z != b"NA" else np.nan))
    assert set(views) == set(p.MAT)
    with dest.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow("source version sha256 view date_group lo_s hi_s count offset_s cuts use split".split())
        for tag in sorted(views):
            marks = views[tag]
            day = datetime.strptime(tag[2:8], "%y_%j").date()
            offset = p.DATES[tag[:-1]][tag[-1]]/100
            release = p.RELEASE.get(tag[-4:])
            cut = "no documented release cut" if release is None else f"stop before {release-30}s"
            if tag.endswith("091a"):
                cut += ", omit skip and subtract 11.23s for later pressure"
            if tag.endswith("078c"):
                cut += ", before 16346.25s only"
            prior = "paired-rise, overlaps #429; family #472/#784"
            split = "spent; all views of this date held together"
            w.writerow(["S429C", "f35af43", p.CLICKS, tag, day, min(t for t, _ in marks)/p.S,
                        max(t for t, _ in marks)/p.S, len(marks), offset, cut, prior, split])
            w.writerow(["S06", "v2", p.MAT[tag], tag, day, 0, (len(pressure[tag])-1)/10,
                        len(pressure[tag]), offset, cut, prior, split])
    print("local inventory", 2*len(views), "views", len(p.DATES), "dates")
    return views


def inputs(path, *roots):
    x, tracks = p.read(path, roots)
    views = ledger(path, tracks, Path("rise-views.private.csv"))
    for k in views:
        np.testing.assert_array_equal(x[k], np.unique([t for t, z in views[k]]))
    return x, tracks, views


def depth_consistency(rows, views, tracks):
    # Each mark in any issued 120 s history is checked once per tag.
    stamps = defaultdict(dict)
    for r in rows:
        for tag, stamp in ((r.a, r.at), (r.b, r.bt)):
            tick = r.clock-p.DATES[r.day][tag[-1]]*p.CS
            stamps[tag][tick] = stamp-tick
    for tag in sorted(stamps):
        indices = np.array(sorted(stamps[tag]))
        offsets = np.array([stamps[tag][t] for t in indices])
        t = np.array([a for a, _ in views[tag]])
        z = np.array([v for _, v in views[tag]])
        pos = indices.searchsorted(t)
        pos = np.minimum(pos, len(indices)-1)
        use = (indices[pos] >= t) & (t > indices[pos]-120*p.S)
        assert use.any()
        valid = use & np.isfinite(z)
        shifted = t[valid]+offsets[pos[valid]]
        ptrack = tracks[tag]
        counts = []
        for u in (shifted, shifted-1123*p.CS, shifted+1123*p.CS, t[valid]):
            j = np.rint(u/(p.S/10)).astype(int)
            known = (j >= 0) & (j < len(ptrack))
            vals = ptrack[j[known]]
            counts.append((int(np.sum(abs(vals-z[valid][known]) <= 2)), int(np.isfinite(vals).sum())))
        print("depth", tag, "rows/finite", use.sum(), valid.sum(),
              "aligned, earlier, later, uncorrected", counts)


def metrics(rows, out, verify=False):
    days, w, y, inp = s.arrays(rows, out)
    old = np.empty(len(rows))
    new = np.empty(len(rows))
    group = sorted(set(days))
    count = Counter((r.b, r.t) for r in rows)
    per_day = Counter(b[:-1] for b, t in count)
    for i, r in enumerate(rows):
        assert w[i] == 1/(count[r.b, r.t]*per_day[r.day])
    for day in group:
        test = days == day
        for pred, x in zip((old, new), inp):
            pred[test] = s.fit(x, y, w, ~test)[0][test]
    weights = w/len(group)
    actual = (new-y)**2-(old-y)**2
    np.testing.assert_allclose(actual, (new-old)*(2*(old-y)+new-old), atol=1e-9, rtol=0)
    errors = np.array([weights @ (pred-y)**2 for pred in (old, new)])
    if verify:
        np.testing.assert_allclose(errors, [792.841079, 795.997315], atol=5.1e-7, rtol=0)
        expected = [[738.59285246, 738.29423698], [943.96571342, 957.96375103],
                    [729.25486128, 730.54320020], [819.75595950, 821.14991206],
                    [732.63600673, 732.03547524]]
        for day, pair in zip(group, expected, strict=True):
            test = days == day
            np.testing.assert_allclose([w[test] @ (v[test]-y[test])**2 for v in (old, new)],
                                       pair, atol=1e-7, rtol=0)
    return errors, weights*actual, weights, old, new


def history_test(x, tracks, original, out, pred):
    # Recalculate the candidate pool with every later mark replaced on
    # each local clock. Include a mark one nanosecond after the boundary.
    history = p.history

    def burst(series, t):
        k = series.searchsorted(t, side="right")
        altered = np.concatenate((series[:k], t+np.array([1, 500000, 10**8, 2*10**8])))
        return history(altered, t)

    try:
        p.history = burst
        changed = p.enroll(x, tracks)
    finally:
        p.history = history
    assert changed == original
    rows = [r for r in changed if not r.collision]
    _, _, _, a, b = metrics(rows, out)
    np.testing.assert_array_equal(np.stack([a, b]), np.stack(pred))
    print("future marks replaced, enrollment and predictions identical", len(changed), len(rows))


def influence(rows, tracks, out):
    errors, cost, weights, old, new = metrics(rows, out, True)
    delta = errors[1]-errors[0]
    print("MSE", errors, "net", round(delta, 7))
    for key in sorted({(r.a, r.b) for r in rows}):
        portion = [(i, r) for i, r in enumerate(rows) if (r.a, r.b) == key]
        total = sum(cost[i] for i, r in portion)
        pause = [cost[i] for i, r in portion if r.paused]
        print("direction", *key, len(portion), len(pause),
              "total, paused, active", np.round([total, sum(pause), total-sum(pause)], 6))
        if key[0].startswith("sw15_061"):
            retain = [r for r in rows if (r.a, r.b) != key]
            refit, *_ = metrics(retain, out)
            print("remove", key[0], "as A", refit, "saving %", round(100*(1-refit[1]/refit[0]), 6))
    paused = np.array([r.paused for r in rows])
    j = np.argmax(abs(cost)*paused)
    print("single max paused", rows[j].a, rows[j].b, round(cost[j], 7))
    for status in (True, False):
        ix = paused == status
        print("class", status, "n", ix.sum(), "mass", weights[ix].sum(),
              "contribution", round(cost[ix].sum(), 7))
        earlier, later, close = [], [], []
        for i in np.flatnonzero(ix):
            r = rows[i]
            f = tracks[r.b]
            before, at, after = [p.depth(f, r.bt-k*p.S) for k in (30, 15, 0)]
            earlier.append(before-at)
            later.append(at-after)
            close.append(r.features[8] <= 10)
        print("B earlier, recent", np.round([np.average(a, weights=weights[ix])
                                              for a in (earlier, later)], 5),
              "close depth", sum(close))
    return old, new


def roster(label, base, new):
    def keys(seq, day):
        return {(r.a, r.b, r.t): r.paused for r in seq if r.day == day}
    for day in p.DATES:
        a, b = keys(base, day), keys(new, day)
        flip = sum(a[k] != b[k] for k in a.keys() & b.keys())
        n = len(a.keys()-b.keys()), len(b.keys()-a.keys()), flip
        first = lambda q: min(t+p.DATES[day][tag[-1]]*p.CS for _, tag, t in q)
        print("roster", label, day, "lost gained flipped", *n, "first differs", first(a) != first(b))


def main(*paths):
    x, tracks, views = inputs(*paths)
    pool = p.enroll(x, tracks)
    rows = [r for r in pool if not r.collision]
    assert len(rows) == 1161
    depth_consistency(rows, views, tracks)
    out = s.responses(rows, tracks)
    print("later missing by pause", Counter(r.paused for r in rows if (r.b, r.t) not in out))
    assert len(out) == 1139
    pred = influence(rows, tracks, out)
    history_test(x, tracks, pool, out, pred)
    roster("unfiltered", rows, pool)
    for offset in (-2, 2):
        roster(offset, rows, [r for r in p.enroll(x, tracks, offset=offset) if not r.collision])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
