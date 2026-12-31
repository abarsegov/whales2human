"""Check joint gates on the *same* outcome-selected clock panels."""
from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aim
from clocks import offsets, graded, gains, fmt

EPS = 1e-9


def summary(tr, data):
    diff = []
    discordant, no_b, pairs = [], [], {}
    for (a, b, i), (recent, direction, j, events) in data.items():
        A, B = tr[a], tr[b]
        p, q, y = A.p[j]/aim.DEG, B.p[i]/aim.DEG, B.p[i+1]/aim.DEG
        distance = 5*direction
        adjust = distance*recent
        def approach(to):
            return max(-5, min(to-q, 5))*recent
        err = y-q
        steps = [0, adjust, distance-adjust, distance, -adjust, approach(0), approach(p)]
        losses = [abs(err-v) for v in steps]
        diff.append([losses[k]-losses[1] for k in (0, 2, 3, 4, 5, 6)])
        if recent and q*direction > 0 and direction*(p-q) < 0:
            discordant.append(diff[-1][0])
        age = B.end[i]-B.buzz[:, 1]
        if not np.any((age >= 0) & (age < aim.MIN)):
            no_b.append(diff[-1][0])
        key = a, b, events
        entry = pairs.setdefault(key, {})
        assert recent not in entry
        entry[recent] = losses[0]-losses[3]
    shared = [r for r in pairs.values() if len(r) == 2]
    def avg(s):
        return sum(s)/len(s) if len(s) else np.nan
    return np.array([*np.mean(diff, axis=0), len(discordant), avg(discordant),
                     len(shared), avg([r[True] for r in shared]),
                     avg([r[False] for r in shared]), avg(no_b)])


def build(f, tr):
    storage, group_values, common_results = [], [], []
    total = 0
    for group in f.MAIN:
        keys = group.split()
        panels = {}
        for shift in offsets(tr, group):
            total += 1
            alt = {k:tr[k].shifted(s) for k, s in zip(keys, shift)}
            data = graded(alt, group)
            panels.setdefault(tuple(sorted(data.items())), (shift, data))
        storage.append(list(panels.values()))
        tables = [r[1] for r in storage[-1]]
        group_values.append(np.stack([summary(tr, p) for p in tables]))
        same = set.intersection(*(set(p) for p in tables))
        stable = {k for k in same if len({p[k][0] for p in tables}) == 1}
        recent = {k for k in stable if tables[0][k][0]}
        flip = {k for k in recent if len({p[k][1] for p in tables}) > 1}
        print(group[:3], "panels common stable recent flips", len(tables),
              len(same), len(stable), len(recent), len(flip))
        common = []
        for p in tables:
            values = gains(tr, p)
            common.append([sum(values[k] for k in s)/len(s) if len(s) else np.nan
                           for s in (same, stable, recent)])
        common_results.append(np.array(common))
    assert total == 806 and list(map(len, storage)) == [2, 2, 9, 4, 5, 18]
    for j, label in enumerate(("common B", "stable class", "always recent")):
        a = [v[:, j] for v in common_results if np.isfinite(v[:, j]).all()]
        print(label, "groups and gain bounds", len(a),
              fmt(np.mean([min(v) for v in a]), np.mean([max(v) for v in a])))
    return storage, group_values


def checkfit(f, tr, storage, picks):
    rows = []
    for g, options, pick in zip(f.MAIN, storage, picks):
        shift, data = options[pick]
        alt = {k:tr[k].shifted(s) for k, s in zip(g.split(), shift)}
        for c, status, _, y in f.collect(alt, (g,)):
            if status != "graded" or not np.isfinite(y):
                continue
            B, A = alt[c.b], alt[c.a]
            i = int(B.end.searchsorted(c.t))
            flag, direction, j, ids = data[c.a, c.b, i]
            assert flag == c.recent and ids == tuple(sorted(c.events))
            features = (*c.context, A.p[j-1], B.p[i-1], direction, int(flag))
            rows.append(aim.Row(c.group, (c.a, c.b, ids), flag, int(c.own[-2]),
                               A.p[j]/aim.DEG, B.p[i]/aim.DEG, direction, features,
                               0, y/aim.DEG))
    m = aim.ridge(rows)
    alt = np.clip(m+np.array([5*r.direction*r.recent for r in rows]), -90, 90)
    y = np.array([r.target for r in rows])
    print("one feasible representative context gain",
          fmt(aim.macro(np.array([r.group for r in rows]), abs(m-y)-abs(alt-y))))


def main(path):
    assert __debug__
    f, tr = aim.inputs(path)
    assert tuple(g[:3] for g in f.MAIN) == aim.GROUPS
    stored, matrices = build(f, tr)
    ids = np.array(list(product(*(range(len(a)) for a in matrices))))
    x = np.stack([a[ids[:, j]] for j, a in enumerate(matrices)], axis=1)
    gain = x[:, :, 0]
    d = gain.mean(1)
    assert len(d) == 12960
    assert abs(d.max()-.29809871) < 6e-9 and abs(d.min()+.48898623) < 6e-9
    assert abs(d.max()-np.mean([a[:, 0].max() for a in matrices])) < 1e-12
    assert abs(d.min()-np.mean([a[:, 0].min() for a in matrices])) < 1e-12
    print("all choices gain bounds", len(d), fmt(min(d), max(d)))
    enough = d >= .25
    positive = (gain > EPS).sum(1) >= 4
    deletion = (gain.sum(1)-gain.max(1))/5 > EPS
    rivals = (x[:, :, 1:6].mean(1) > EPS).all(1)
    discord = np.nanmean(x[:, :, 7], axis=1)
    early = np.nanmean(x[:, :, 9], axis=1)
    old = np.nanmean(x[:, :, 10], axis=1)
    no_b = np.nanmean(x[:, :, 11], axis=1)
    no_199 = gain[:, [0, 1, 3, 4, 5]].mean(1)
    def support(col):
        return (x[:, :, col].sum(1) >= 10) & ((x[:, :, col] > 0).sum(1) >= 3)
    flags = [enough, positive, deletion, rivals, support(6) & (discord > EPS),
             support(8) & (early > EPS) & (early-old > EPS), no_b > EPS, no_199 > EPS]
    print("size groups deletions rivals discord same-event no-B no-199")
    print("count at size", *(int((enough & v).sum()) for v in flags))
    print("cumulative", *(int(v.sum()) for v in np.logical_and.accumulate(flags)))
    print("max signs within 1e-9 checked as ties")
    for label, mask in (("all", np.ones(len(d), bool)), ("size", enough)):
        for j in (6, 8):
            totals = x[mask, :, j].sum(1)
            print(label, "n min max", j, int(min(totals)), int(max(totals)),
                  "min groups", int((x[mask, :, j] > 0).sum(1).min()))
        for name, vec in (("discord", discord), ("recent", early), ("old", old),
                          ("recent-old", early-old), ("no-B", no_b), ("no-199", no_199)):
            print(label, name, fmt(np.nanmin(vec[mask]), np.nanmax(vec[mask])))
    # Recompute the bounds and joint pass count in scalar form.
    def mean(v):
        w = [q for q in v if np.isfinite(q)]
        return sum(w)/len(w) if w else float("nan")
    good, selected, extrema = 0, 0, []
    for m in product(*matrices):
        a = [r[0] for r in m]
        if sum(a)/6 < .25:
            continue
        selected += 1
        alt = [mean(r[j] for r in m) for j in range(12)]
        extrema.append((alt[0], alt[7], alt[9], alt[9]-alt[10]))
        if sum(t > EPS for t in a) < 4 or min(sum(a)-t for t in a) <= 5*EPS:
            continue
        if min(alt[1:6]) <= EPS or not (alt[7] > EPS and alt[9] > max(EPS, alt[10]+EPS)):
            continue
        if any(sum(r[j] for r in m) < 10 or sum(r[j] > 0 for r in m) < 3 for j in (6, 8)):
            continue
        good += int(alt[11] > EPS and (sum(a)-a[2])/5 > EPS)
    assert selected == enough.sum()
    assert np.allclose(np.max(extrema, axis=0), [v[enough].max() for v in
                       (d, discord, early, early-old)], rtol=0, atol=1e-10)
    feasible = np.all(flags, axis=0)
    assert feasible.sum() == good
    print("joint necessary pass", good)
    if good:
        checkfit(f, tr, stored, ids[feasible][0])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
